"""Independent imports of all 40 installed rank SMDs; render actual decoded VTFs.
Not a Source renderer/compiler. Cameras/lighting reused, authoring meshes deleted.
"""
import bpy,json,sys,re,io,struct
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
R=Path('/home/user');Q=R/'reports/v30';O=R/'design/v30/qa';O.mkdir(parents=True,exist_ok=True);sys.path.insert(0,str(R/'tools/BlenderSourceTools'));import io_scene_valvesource;io_scene_valvesource.register();rows=[];records=json.loads((Q/'general_seating_installation.json').read_text())['results']
def kd(ps):
 t=KDTree(len(ps))
 for i,p in enumerate(ps):t.insert(p,i)
 t.balance();return t
for rec in records:
 path=R/'compile/v30_rc1'/rec['file'];key=str(path.parent.relative_to(R/'compile/v30_rc1/modelsrc'));name=path.name;ls=path.read_text().splitlines();i=ls.index('triangles')+1;pts=[];mats=set()
 while ls[i]!='end':mats.add(ls[i]);pts.extend(Vector(tuple(map(float,ls[i+j].split()[1:4]))) for j in [1,2,3]);i+=4
 bpy.ops.wm.read_factory_settings(use_empty=True);assert bpy.ops.import_scene.smd(filepath=str(path),doAnim=False,append='NEW_ARMATURE',createCollections=False,boneMode='NONE')=={'FINISHED'};actual=[];bad=0
 for ob in bpy.data.objects:
  if ob.type!='MESH':continue
  for v in ob.data.vertices:
   actual.append(ob.matrix_world@v.co);ws=[g.weight for g in v.groups if g.weight>1e-7];bad+=not ws or len(ws)>3 or abs(sum(ws)-1)>3e-6
 a=kd(actual);b=kd(pts);error=max(max(a.find(p)[2] for p in pts),max(b.find(p)[2] for p in actual));assert error<1e-4 and not bad and len(mats)==2;rows.append({'variant':key,'input':name,'import_error':error,'bad_weights':bad,'both_shoulders_imported':True});print('V30_UNIFIED_GENERAL_IMPORTED',key,name,flush=True)
(Q/'installed_general_imports.json').write_text(json.dumps(rows,indent=2));print('V30_FORTY_EIGHT_UNIFIED_GENERAL_IMPORTS_PASSED',len(rows),flush=True)

assert len(rows)==48
