import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
sys.path[:0]=['/home/user/tools/BlenderSourceTools','/home/user/tools'];import io_scene_valvesource;io_scene_valvesource.register()
from SourceIO.library.source1.vtf import load_texture
from SourceIO.library.utils import FileBuffer
R=Path('/home/user/compile/v15');reports=[]
for row in json.loads((R/'index.json').read_text())['variants']:
 tag=row['variant'];D=(R/row['qc']).parent
 if not row['static_inputs_pass']:continue
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False);rig=None;report={'variant':tag,'scope':'SMD export/import ONLY, not compiled MDL or Source runtime','meshes':[]}
 for name in ['mesh/body.smd']+(['mesh/rank_16.smd'] if row['rank_bodygroups'] else [])+['mesh/'+g['smd'] for g in row.get('field_gear_bodygroups',[])]:
  p=D/name;lines=p.read_text().splitlines();i=lines.index('triangles')+1;vs=[]
  while lines[i]!='end':
   for j in range(3):vs.append(tuple(map(float,lines[i+1+j].split()[1:4])))
   i+=4
  k=KDTree(len(vs))
  for i,co in enumerate(vs):k.insert(co,i)
  k.balance();before=set(bpy.data.objects);bpy.ops.object.select_all(action='DESELECT')
  if rig:rig.select_set(True);bpy.context.view_layer.objects.active=rig
  result=bpy.ops.import_scene.smd(filepath=str(p),doAnim=False,append='APPEND' if rig else 'NEW_ARMATURE',createCollections=False,boneMode='NONE');assert result=={'FINISHED'}
  new=set(bpy.data.objects)-before
  if rig is None:rig=next(o for o in new if o.type=='ARMATURE')
  worst=0;count=0;bad=0
  for o in new:
   if o.type!='MESH':continue
   for v in o.data.vertices:
    count+=1;worst=max(worst,k.find(o.matrix_world@v.co)[2]);w=[g.weight for g in v.groups if g.weight>1e-7];bad+=not w or len(w)>3 or abs(sum(w)-1)>1e-5
  report['meshes'].append({'file':name,'imported_vertices':count,'maximum_distance_to_exported_positions':worst,'bad_weights':bad})
 decoded=0
 for vt in (R/'addon/materials'/row['cdmaterials'].strip('/')).glob('*.vtf'):
  with FileBuffer(str(vt)) as f:rgba,h,w=load_texture(f)
  assert rgba is not None and h>0 and w>0,vt
  decoded+=1
 report['vtf_decoded_with_SourceIO']=decoded
 report['bone_count']=len(rig.data.bones);report['pass']=len(rig.data.bones)==row['bones'] and all(m['maximum_distance_to_exported_positions']<1e-4 and m['bad_weights']==0 for m in report['meshes']);(D/'smd_roundtrip.json').write_text(json.dumps(report,indent=2));reports.append(report);print('SMD_ROUNDTRIP',tag,report['pass'],flush=True)
(R/'ROUNDTRIP.json').write_text(json.dumps(reports,indent=2));print('V15_SMD_ROUNDTRIP_COMPLETE',flush=True)
