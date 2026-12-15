"""Actual source/texture trials in fixed neutral lighting, before/after pairs.
Import original supplied normals on BOTH baseline and trials, not only the latter.
"""
from pathlib import Path
code=Path('/home/user/scripts/preview_v35_final.py').read_text().split("\nif MODE in ['all','mount']:")[0]
code=code.replace('ps=[];fs=[];uv=[];mats=[];idx=[]','ps=[];fs=[];uv=[];mats=[];idx=[];ns=[]')
code=code.replace("for m,vs in d['triangles']:","for m,vs in d['triangles']:\n  ns.extend(tuple(map(float,v[4:7])) for v in vs)")
code=code.replace('poly.use_smooth=False','poly.use_smooth=True\n me.normals_split_custom_set(ns)')
code=code.replace("s.cycles.samples=6", "s.cycles.samples=12")
code=code.replace("s.render.image_settings.quality=90", "s.render.image_settings.quality=94")
# Add the actual authored Source bump texture to preview shader, not procedural
# render-only effects. Same VTF map is available for the eventual Source material.
code=code.replace('  me.materials.append(mat)', '''  if m.startswith('trial_') and not mat.get('normal_loaded'):
   normal=O/'normal_blender.png'
   tx=mat.node_tree.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(normal),check_existing=True);tx.image.colorspace_settings.name='Non-Color';tx.interpolation='Linear';node=mat.node_tree.nodes.new('ShaderNodeNormalMap');node.inputs['Strength'].default_value=1.;mat.node_tree.links.new(tx.outputs['Color'],node.inputs['Color']);mat.node_tree.links.new(node.outputs['Normal'],mat.node_tree.nodes.get('Principled BSDF').inputs['Normal']);mat.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.88;mat['normal_loaded']=True
  me.materials.append(mat)''')
exec(compile(code,'preview_v35_final.py','exec'))
BASE=Path('/var/tmp/gr36/final/v35');W=Path('/var/tmp/gr39/trial_overlay');O=Path('/var/tmp/gr39/previews');O.mkdir(parents=True,exist_ok=True)
# Convert the same DirectX-style normal pixels for Blender's OpenGL preview.
# Use Blender's built-in image API; no PIL dependency inside Blender.
blob=(W/'addon/materials/models/gr/v35/cloth_trial/weave_n.vtf').read_bytes();w,h=struct.unpack_from('<HH',blob,16);rgba=np.frombuffer(blob[-w*h*4:],dtype=np.uint8).reshape(h,w,4).copy();rgba[:,:,1]=255-rgba[:,:,1]
def chunk(t,a):return struct.pack('>I',len(a))+t+a+struct.pack('>I',zlib.crc32(t+a)&0xffffffff)
(O/'normal_blender.png').write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+rgba[y].tobytes() for y in range(h))))+chunk(b'IEND',b''))
vmtmap={p.stem:p for p in (BASE/'addon/materials').rglob('*.vmt')};vmtmap.update({p.stem:p for p in (W/'addon/materials').rglob('*.vmt')});STATE='baseline'
def path(rel):
 if rel.startswith('addon/') and (W/rel).exists():return W/rel
 name=Path(rel).name
 allowed=(STATE=='pants' and name.startswith('lo_')) or (STATE=='both' and (name.startswith('lo_') or name in ['body.smd','body_of.smd'])) or (STATE=='holster_after' and name=='holster.smd')
 return W/rel if allowed and (W/rel).exists() else BASE/rel
root='modelsrc/h/m04/army/svc/'
form=[(root+n+'.smd',None) for n in ['body','body_of','lo_cb_off','belt']]
for STATE in ['baseline','pants','both']:
 render('cloth_'+STATE,form,(0,0,39),(14,-75,9),56)
for STATE in ['baseline','pants']:
 files=[(root+n+'.smd',None) for n in ['body_of','lo_sh_off']]
 render('trousers_close_'+STATE,files,(1,-1,27),(14,-70,9),27)
for STATE in ['baseline','both']:
 files=[(root+n+'.smd',None) for n in ['body','body_of','belt']]
 render('tunic_close_'+STATE,files,(0,-1,52),(12,-70,9),26)
for STATE in ['holster_before','holster_after']:
 files=[(root+n+'.smd',None) for n in ['body_of','belt','holster']]
 render(STATE,files,(-6.5,0,41),(-35,-30,10),16)
print('CLOTH_HOLSTER_NINE_PREVIEWS_COMPLETE',flush=True)
