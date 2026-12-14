import bpy
head=next(o for o in bpy.data.objects if o.type=='MESH' and 'male_04_reference' in o.name)
for i,m in enumerate(head.data.materials):
 if 'eyeball' not in m.name:continue
 ids={v for p in head.data.polygons if p.material_index==i for v in p.vertices};vs=[head.data.vertices[j].co for j in ids];print(m.name,len(vs),[(min(v[k] for v in vs),max(v[k] for v in vs)) for k in range(3)])
