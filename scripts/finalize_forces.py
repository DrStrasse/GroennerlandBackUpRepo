import bpy,json,sys
from pathlib import Path
K=bpy.context.scene['package'];O=Path('/home/user/forces_output')/K;r=json.loads((O/'structure.json').read_text())
if K=='cwtc':
 sys.path.insert(0,'/home/user/tools');import numpy as np
 from SourceIO.library.source1.vtf import load_texture
 from SourceIO.library.utils import FileBuffer
 from SourceIO.library.utils.pylib.image import encode_png
 p=next(Path('/home/user/forces_source/cwtc').rglob('t_imperial_deathtrooper_01_helmet_n.vtf'))
 with FileBuffer(str(p)) as f:a,h,w=load_texture(f)
 a=a.reshape(h,w,4).copy();a[:,:,1]=1-a[:,:,1];target=O/'textures/helmet_metal_normal_resolved.png';target.write_bytes(encode_png((np.clip(a,0,1)*255).astype(np.uint8).tobytes(),w,h,4));im=bpy.data.images.load(str(target));im.colorspace_settings.name='Non-Color';im.alpha_mode='CHANNEL_PACKED';im.pack()
 m=bpy.data.materials['Helmet_Metal'];ns=m.node_tree.nodes;ls=m.node_tree.links;bs=next(n for n in ns if n.type=='BSDF_PRINCIPLED');tx=ns.new('ShaderNodeTexImage');tx.image=im;nm=ns.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.65;ls.new(tx.outputs['Color'],nm.inputs[1]);ls.new(nm.outputs[0],bs.inputs['Normal'])
 r['materials']['Helmet_Metal']['normal_found']=True;r['materials']['Helmet_Metal']['normal_resolution_note']='Original VMT missing slash after helmet. In Blender linked original helmet/t_imperial_deathtrooper_01_helmet_n.vtf. Source VMT unchanged.'
 (O/'structure.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
# Embedded helper, explicitly run by user in Blender Text Editor.
config={m['id']:{'bodygroups':m['bodygroups'],'skins':m['skinfamilies']} for m in r['models']}
code='''import bpy\nCONFIG = '''+repr(config)+'''\n\ndef show_model(model_id):\n    for name in CONFIG:\n        col=bpy.data.collections.get(name)\n        if col:\n            col.hide_viewport=name!=model_id\n            col.hide_render=name!=model_id\n\ndef set_bodygroup(model_id, group, index):\n    source=CONFIG[model_id]['bodygroups'][group][index]\n    for obj in bpy.data.objects:\n        if obj.get('model_id')==model_id and obj.get('bodygroup')==group:\n            visible=obj.get('source_smd')==source\n            obj.hide_set(not visible)\n            obj.hide_render=not visible\n\ndef set_skin(model_id, index):\n    rows=CONFIG[model_id]['skins']\n    if not rows:\n        raise ValueError('No QC skinfamilies for this model')\n    mapping=dict(zip(rows[0],rows[index]))\n    for obj in bpy.data.objects:\n        if obj.get('model_id')!=model_id or obj.type!='MESH':continue\n        for i, name in enumerate(obj.get('source_materials', [])):\n            if name in mapping and bpy.data.materials.get(mapping[name]):\n                obj.material_slots[i].material=bpy.data.materials[mapping[name]]\n\nprint('Ready: show_model(model_id), set_bodygroup(model_id, group, index), set_skin(model_id, index)')\nprint('Model IDs:', list(CONFIG))\n'''
t=bpy.data.texts.get('MODEL_CONTROLS.py') or bpy.data.texts.new('MODEL_CONTROLS.py');t.clear();t.write(code)
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(O/(K+'_workbench.blend')),compress=True)
print('FINALIZED',K,flush=True)
