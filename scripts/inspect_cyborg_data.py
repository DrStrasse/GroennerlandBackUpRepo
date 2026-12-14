import bpy
for o in bpy.data.objects:
 if o.type=='MESH':print('MESH',o.name,o.get('source_smd'),[m.name for m in o.data.materials],o.hide_render)
 if o.type=='ARMATURE':print('BONES',o.name,[b.name for b in o.data.bones])
o=next(o for o in bpy.data.objects if o.get('source_smd')=='CWTC_SS_Body.smd')
for z in [12,20,30,40,45,50,55,60,63,65]:
 vs=[v.co for v in o.data.vertices if abs(v.co.z-z)<.6 and abs(v.co.x)<8]
 if vs:print('BODY',z,[(round(min(v[k] for v in vs),2),round(max(v[k] for v in vs),2)) for k in range(3)])
