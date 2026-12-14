"""Independent BST SMD/VTA import + SourceIO VTF decode. Not a compiler/game test."""
import bpy,sys,json,hashlib,shutil,os
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
sys.path[:0]=['/home/user/tools/BlenderSourceTools','/home/user/tools'];import io_scene_valvesource;io_scene_valvesource.register()
from SourceIO.library.source1.vtf import load_texture
from SourceIO.library.utils import FileBuffer
R=Path('/home/user');C=R/'compile/v16';reports=[];decoded=[];cache={}
for row in json.loads((C/'index.json').read_text())['variants']:
 if os.environ.get('V16_ONLY') and row['variant']!=os.environ['V16_ONLY']:continue
 D=(C/row['qc']).parent;rig=None;bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False);rr={'variant':row['variant'],'meshes':[]};head=None
 names=['body.smd']+(['head.smd'] if row['vta'] else [])+(['rank_16.smd'] if (D/'rank_16.smd').exists() else [])+sorted(p.name for p in D.glob('part_*.smd'))+['physics.smd']
 for name in names:
  p=D/name;ls=p.read_text().splitlines();a=ls.index('triangles')+1;pts=[]
  while ls[a]!='end':pts.extend(tuple(map(float,ls[a+j].split()[1:4])) for j in range(1,4));a+=4
  tree=KDTree(len(pts))
  for i,v in enumerate(pts):tree.insert(v,i)
  tree.balance();before=set(bpy.data.objects);bpy.ops.object.select_all(action='DESELECT')
  if rig:rig.select_set(True);bpy.context.view_layer.objects.active=rig
  assert bpy.ops.import_scene.smd(filepath=str(p),doAnim=False,append='APPEND' if rig else 'NEW_ARMATURE',createCollections=False,boneMode='NONE')=={'FINISHED'}
  new=set(bpy.data.objects)-before
  if rig is None:rig=next(o for o in new if o.type=='ARMATURE')
  worst=0;bad=0
  for ob in new:
   if ob.type!='MESH':continue
   if name=='head.smd':head=ob
   for v in ob.data.vertices:
    worst=max(worst,tree.find(ob.matrix_world@v.co)[2]);w=[g.weight for g in v.groups if g.weight>1e-7];bad+=not w or len(w)>3 or abs(sum(w)-1)>1e-5
  rr['meshes'].append({'smd':name,'max_position_distance':worst,'bad_weights':bad})
 if head:
  bpy.ops.object.select_all(action='DESELECT');head.select_set(True);bpy.context.view_layer.objects.active=head;before=set(bpy.data.objects);assert bpy.ops.import_scene.smd(filepath=str(D/'face.vta'),doAnim=False,append='VALIDATE',createCollections=False,boneMode='NONE')=={'FINISHED'};leftovers=[o.name for o in set(bpy.data.objects)-before if o.type=='MESH'];count=len(head.data.shape_keys.key_blocks) if head.data.shape_keys else 0;assert count==row['vta']['frames'],(row['variant'],'shape count mismatch',count);
  # BST's shrinkwrap/3-decimal fallback can falsely report exact coincident
  # reference vertices. Preserve that warning, then independently map *every*
  # VTA reference directly to imported mesh coordinates, without shrinkwrap.
  kd=KDTree(len(head.data.vertices))
  for vi in head.data.vertices:kd.insert(head.matrix_world@vi.co,vi.index)
  kd.balance();ls=[l.strip() for l in (D/'face.vta').read_text().splitlines()];ls=ls[ls.index('vertexanimation')+1:];frames={};f=None
  for line in ls:
   if line=='end':break
   if line.startswith('time '):f=int(line.split()[1]);frames[f]={}
   else:x=line.split();frames[f][int(x[0])]=Vector(tuple(map(float,x[1:4])))
  mapping={};worst_ref=0
  for idx,co in frames[0].items():
   distance=kd.find(co)[2];worst_ref=max(worst_ref,distance);assert distance<1e-4,('Actual unmatched VTA reference',row['variant'],idx,distance);mapping[idx]=[j for q,j,dd in kd.find_range(co,1e-4)]
  for key,f in zip(head.data.shape_keys.key_blocks,sorted(frames)):
   written={}
   for idx,co in frames[f].items():
    for vi in mapping[idx]:
     if vi in written:assert (written[vi]-co).length<1e-4,('Conflicting seam morphs',row['variant'],f,vi)
     written[vi]=co;key.data[vi].co=head.matrix_world.inverted()@co
  rr['bst_reference_warning_objects']=leftovers;rr['direct_vta_reference_match_max']=worst_ref;rr['direct_vta_reference_vertices']=len(mapping);rr['vta_import_method']='BST import plus full direct-coordinate verification and application; shrinkwrap rounding warnings retained, not ignored'
  for name in leftovers:bpy.data.objects.remove(bpy.data.objects[name],do_unlink=True)
  rr['vta_shape_keys_imported']=count
 rr['pass']=all(m['bad_weights']==0 and m['max_position_distance']<1e-4 for m in rr['meshes']);assert rr['pass'],rr;reports.append(rr);print('V16_SMD_VTA_ROUNDTRIP',rr['variant'],True,rr.get('vta_shape_keys_imported'),flush=True)
(R/'reports/v16/roundtrip.json').write_text(json.dumps(reports,indent=2))
# Keep editable PNG extractions outside all QC folders. Raw VTFs remain authoritative,
# including full cubemap/mipmap data not represented by a flat PNG preview.
for p in sorted((C/'addon/materials').rglob('*.vtf')):
 rel=p.relative_to(C/'addon/materials/models/groennerland');dst=C/'texture_sources'/rel.with_suffix('.png');dst.parent.mkdir(parents=True,exist_ok=True);hsh=hashlib.sha256(p.read_bytes()).hexdigest()
 if hsh in cache:shutil.copy2(cache[hsh],dst);decoded.append({'vtf':p.relative_to(C).as_posix(),'png':dst.relative_to(C).as_posix(),'same_bytes_as':cache[hsh].relative_to(C).as_posix()});continue
 with FileBuffer(str(p)) as f:rgba,h,w=load_texture(f)
 assert rgba is not None and w>0 and h>0,p;im=bpy.data.images.new('V16_extract',width=w,height=h,alpha=True);im.pixels.foreach_set(rgba.flatten());im.filepath_raw=str(dst);im.file_format='PNG';im.save();bpy.data.images.remove(im);cache[hsh]=dst;decoded.append({'vtf':p.relative_to(C).as_posix(),'png':dst.relative_to(C).as_posix(),'width':w,'height':h})
(R/'reports/v16/textures_decoded.json').write_text(json.dumps(decoded,indent=2));print('V16_SMD_VTA_VTF_CHECK_COMPLETE',len(reports),len(decoded),len(cache),flush=True)
