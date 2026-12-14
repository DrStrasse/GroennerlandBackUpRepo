"""V14: structural collar material assignment and removal of rejected false welt pockets. New copies."""
import bpy,json,sys,hashlib,collections
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'design/v14';O.mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
tags=args or [f'{f}_{role}' for f in ['fg','orpo','army','sec'] for role in ['office','parade']]
def sha(x):return hashlib.sha256(repr(x).encode()).hexdigest()
def gs(o):return sha(([tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],list(map(tuple,o.matrix_world)),[[tuple(d.uv) for d in u.data] for u in o.data.uv_layers],[(g.index,g.name) for g in o.vertex_groups],[[(g.group,g.weight) for g in v.groups] for v in o.data.vertices]))
def mats(o):return sha(([m.name if m else None for m in o.data.materials],[p.material_index for p in o.data.polygons]))
def rigsig(r):return sha([(b.name,b.parent.name if b.parent else None,list(map(tuple,b.matrix_local))) for b in r.data.bones])
for tag in tags:
 bpy.ops.wm.open_mainfile(filepath=str(R/'design/v13'/f'{tag}.blend'));s=bpy.context.scene;t=bpy.data.objects['04_tunic'];rig=bpy.data.objects['male_04_rig'];oldrig=rigsig(rig)
 before={o.name:(gs(o),mats(o)) for o in bpy.data.objects if o.type=='MESH' and o.name!='Studio floor' and not o.name.startswith('V05_welt') and (not o.hide_render or 'CAP_' in o.name)};report={'variant':tag,'source':'design/v13/'+tag+'.blend','pocket_choice':'no pockets; rejected surface welt imitations removed','removed':[],'author_cap_approval':'V13 cap positively assessed; preserved unchanged','compiled':False}
 cam=s.camera
 def render(name,pos,target,scale,w=1100,h=1000):
  cam.data.type='ORTHO';cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.filepath=str(O/(tag+'_'+name+'.png'));bpy.ops.render.render(write_still=True);print('V14_RENDER',tag,name,flush=True)
 if tag=='fg_office':render('before_front',(0,-140,74),(0,-.3,52),30,1100,1100)
 for ob in list(bpy.data.objects):
  if ob.name.startswith('V05_welt'):
   report['removed'].append({'name':ob.name,'vertices':len(ob.data.vertices),'triangles':sum(len(p.vertices)-2 for p in ob.data.polygons)});bpy.data.objects.remove(ob,do_unlink=True)
 assert len(report['removed'])==8,report['removed']
 # Find contiguous UV construction panels. Plane cuts used for the old paint retain their UV island connectivity.
 me=t.data;uv=me.uv_layers.active;es=collections.defaultdict(list)
 for p in me.polygons:
  vs=list(p.vertices);us=[tuple(uv.data[li].uv) for li in p.loop_indices]
  for a,b in zip(range(len(vs)),list(range(1,len(vs)))+[0]):es[tuple(sorted((vs[a],vs[b])))].append((p.index,{vs[a]:us[a],vs[b]:us[b]}))
 adj={p.index:set() for p in me.polygons}
 for k,ls in es.items():
  if len(ls)!=2:continue
  a,b=ls
  if all(sum(abs(x-y) for x,y in zip(a[1][v],b[1][v]))<1e-5 for v in k):adj[a[0]].add(b[0]);adj[b[0]].add(a[0])
 un=set(adj);groups=[]
 while un:
  st=[un.pop()];ids=[]
  while st:
   i=st.pop();ids.append(i)
   for j in adj[i]&un:un.remove(j);st.append(j)
  coords=[me.vertices[v].co for i in ids for v in me.polygons[i].vertices];bb=[[min(p[k] for p in coords),max(p[k] for p in coords)] for k in range(3)];groups.append({'faces':ids,'count':len(ids),'bbox':bb})
 collarfaces=set();bodyfaces=set();classified=[]
 for group in groups:
  bb=group['bbox'];isneck=max(abs(bb[0][0]),abs(bb[0][1]))<3 and bb[2][0]>58 and bb[2][1]>58.5
  isbody=group['count']>1000
  if isneck:collarfaces.update(group['faces'])
  if isbody:bodyfaces.update(group['faces'])
  classified.append({**{k:v for k,v in group.items() if k!='faces'},'classification':'inner neck / facing' if isneck else 'body' if isbody else 'unchanged sleeve / hem / shoulder panel'})
 assert len(collarfaces)>150 and len(bodyfaces)>1000,(len(collarfaces),len(bodyfaces))
 changed=[]
 for p in me.polygons:
  want=1 if p.index in collarfaces else 0 if p.index in bodyfaces else p.material_index
  # Small shoulder seam panels are cloth; old rectangular collar paint spilled over them.
  if p.index not in collarfaces:
   coords=[me.vertices[i].co for i in p.vertices]
   if min(v.z for v in coords)>58:want=0
  if want!=p.material_index:changed.append(p.index)
  p.material_index=want
 report['collar']={'classification':'UV-connected inner neck / facing panels darkened; outer collar and body uniformly cloth; shoulder spill removed; cuffs unchanged','construction_panels':classified,'collar_faces':len(collarfaces),'faces_recolored':len(changed),'geometry_uv_weights_unchanged':before[t.name][0]==gs(t)}
 mismatches=[]
 for name,(geometry,material) in before.items():
  ob=bpy.data.objects[name]
  if gs(ob)!=geometry or (name!='04_tunic' and mats(ob)!=material):mismatches.append(name)
 report['unchanged_visible_and_cap_meshes_checked']=len(before);report['unexpected_mesh_changes']=mismatches;report['rig_unchanged']=rigsig(rig)==oldrig;report['cap_geometry_uv_weights_materials_unchanged']=all((gs(bpy.data.objects[n]),mats(bpy.data.objects[n]))==v for n,v in before.items() if 'CAP_' in n)
 report['tunic_unweighted']=sum(not any(g.weight>1e-7 for g in v.groups) for v in me.vertices);report['tunic_bad_weights']=sum(len([g for g in v.groups if g.weight>1e-7])>3 or abs(sum(g.weight for g in v.groups)-1)>1e-5 for v in me.vertices)
 assert not mismatches and report['rig_unchanged'] and report['cap_geometry_uv_weights_materials_unchanged'] and not report['tunic_unweighted'] and not report['tunic_bad_weights'],report
 s['design_stage']='V14: V13 cap preserved; collar colors follow construction panels; rejected four false welt pockets removed. Source export remains V11; not compiled.'
 cam.data.type='ORTHO';cam.location=(75,-230,92);cam.rotation_euler=(Vector((0,0,37))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=86;s.render.resolution_x=900;s.render.resolution_y=1250
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(O/f'{tag}.blend'),compress=True);(O/f'{tag}_qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
 render('front',(0,-140,74),(0,-.3,52),30,1100,1100)
 render('collar',(18,-95,76),(0,0,61.3),13.5,1100,900)
 if tag=='fg_office':render('collar_back',(18,95,77),(0,.6,62),13.5,1100,900)
 if tag in ['fg_office','fg_parade','sec_parade']:render('full',(75,-230,92),(0,0,37),86,900,1250)
 print('V14_VARIANT_COMPLETE',tag,'recolored',len(changed),'removed',len(report['removed']),flush=True)
print('V14_PIPELINE_COMPLETE',flush=True)
