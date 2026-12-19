"""Render GR-07 revisions from the actual GLBs, without executing archived code.

Usage: python tools/lineup.py 1 11. Requires the ZIPs alongside the current
GR07.glb; only the last revision may use the unarchived working copy.
"""
import json
import struct
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import mitsuba as mi
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from denoise import filter_image

mi.set_variant('scalar_rgb')
root = Path(__file__).resolve().parents[1]
cache = root/'build'/'lineup'
T = mi.ScalarTransform4f


def load(number, last):
    path = root/f'GR07_R{number:02}.zip'
    if number == last and not path.exists():
        return (root/'GR07.glb').read_bytes(), json.loads((root/'checks.json').read_text())
    with ZipFile(path) as z:
        return z.read('GR07.glb'), json.loads(z.read('checks.json'))


def render(data, checks, tmp, output):
    magic, version, size, length = struct.unpack_from('<4sIII', data)
    assert (magic,version,size) == (b'glTF',2,len(data))
    doc = json.loads(data[20:20+length])
    blob = memoryview(data)[28+length:]

    def view(i):
        v = doc['bufferViews'][i]
        start = v.get('byteOffset',0)
        assert 'byteStride' not in v
        return blob[start:start+v['byteLength']]

    def read(i):
        a = doc['accessors'][i]
        fmt = {5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        return np.frombuffer(view(a['bufferView']),fmt,offset=a.get('byteOffset',0)).reshape(a['count'],-1)

    scene = {'type':'scene', 'integrator':{'type':'path','max_depth':3},
             'env':{'type':'constant','radiance':{'type':'rgb','value':[.25,.26,.27]}}}
    scene['camera'] = {'type':'orthographic', 'to_world':T.look_at(
        origin=[-174,-428,120],target=[0,0,120],up=[0,0,1])@T.scale([80,80,1]),
        'film':{'type':'hdrfilm','width':400,'height':650,'rfilter':{'type':'gaussian'}}}
    scene['ground'] = {'type':'rectangle','to_world':T.scale([1000,1000,1]),
                       'bsdf':{'type':'diffuse','reflectance':.12}}
    scene['wall'] = {'type':'rectangle','to_world':T.look_at(origin=[120,300,120],
        target=[0,0,120],up=[0,0,1])@T.scale([600,600,1]),'bsdf':{'type':'diffuse','reflectance':.084}}
    for j,(pos,power) in enumerate([([-220,-235,340],12),([220,75,300],20),([90,-185,115],4),([-225,80,220],8)]):
        scene[f'panel{j}']={'type':'rectangle','to_world':T.look_at(origin=pos,target=[0,0,125],up=[0,0,1])@T.scale([57,90,1]),
                             'emitter':{'type':'area','radiance':power}}
    # All revisions store bind-space metre positions, Y up, with UV origin at the top.
    assert len(doc['meshes']) == 1
    count = 0
    limits = []
    for j,prim in enumerate(doc['meshes'][0]['primitives']):
        attr = prim['attributes']
        pos = read(attr['POSITION'])[:,[0,2,1]]*[100,-100,100]
        normals = read(attr['NORMAL'])[:,[0,2,1]]*[1,-1,1]
        faces = read(prim['indices']).reshape(-1,3)
        count += len(faces)
        limits.extend([pos[:,2].min(),pos[:,2].max()])
        mat = doc['materials'][prim['material']]
        pbr = mat['pbrMetallicRoughness']
        uv = np.zeros((len(pos),2))
        if 'baseColorTexture' in pbr:
            uv = read(attr['TEXCOORD_0'])*[1,-1]+[0,1]
            texture = doc['textures'][pbr['baseColorTexture']['index']]
            png = tmp/f'{j}.png'
            png.write_bytes(view(doc['images'][texture['source']]['bufferView']))
            color = {'type':'bitmap','filename':str(png)}
        else:
            color = {'type':'rgb','value':pbr['baseColorFactor'][:3]}
        path = tmp/f'{j}.obj'
        with path.open('w') as f:
            for row in np.column_stack((pos,normals,uv)):
                f.write('v %f %f %f\nvn %f %f %f\nvt %f %f\n'%tuple(row))
            for tri in faces+1:
                f.write('f '+' '.join(f'{i}/{i}/{i}' for i in tri)+'\n')
        item = {'type':'obj','filename':str(path),'bsdf':{'type':'principled','base_color':color,
                'metallic':pbr.get('metallicFactor',.4),'roughness':pbr.get('roughnessFactor',.48)}}
        if mat['name']=='signal':
            item['emitter']={'type':'area','radiance':{'type':'rgb','value':[4,.68,.04]},'sampling_weight':.0002}
        scene[f'part{j}'] = item
    assert count==checks['triangles'] and abs(np.ptp(limits)-checks['height_cm'])<.015
    image = filter_image(np.array(mi.render(mi.load_dict(scene),spp=12)))*.74
    image = np.clip(image*(2.51*image+.03)/(image*(2.43*image+.59)+.14),0,1)**(1/2.2)
    Image.fromarray(np.uint8(image*255)).save(output)


def sheet(last):
    width=last*400
    image=Image.new('RGB',(width,825),'#111819')
    draw=ImageDraw.Draw(image)
    def label(x,y,text,size,color='#e4eae6'):
        draw.text((x,y),text,font=ImageFont.truetype('DejaVuSans-Bold.ttf',size),fill=color)
    label(18,12,'ГР–07    /    ЭВОЛЮЦИЯ МОДЕЛИ',29)
    label(width-775,18,'ЕДИНЫЙ МАСШТАБ    /    ИСХОДНАЯ СТОЙКА    /    WOODLAND',20,'#a5b9b5')
    for number in range(1,last+1):
        x=(number-1)*400
        _,checks=load(number,last)
        image.paste(Image.open(cache/f'R{number:02}.png'),(x,64))
        label(x+18,728,f'R{number:02}',32,'#efbd72')
        label(x+130,735,('%.2f см'%checks['height_cm']).replace('.',','),23)
        label(x+18,777,f"{checks['triangles']:,} треугольников".replace(',',' '),19,'#a5b9b5')
    image.save(root/'preview'/f'R01_R{last:02}_lineup.jpg',quality=96)


if __name__=='__main__':
    first,last=map(int,sys.argv[1:])
    cache.mkdir(exist_ok=True,parents=True)
    for number in range(first,last+1):
        with TemporaryDirectory() as tmp:
            render(*load(number,last),Path(tmp),cache/f'R{number:02}.png')
        print(f'R{number:02}',flush=True)
    if last>=11:
        sheet(last)
