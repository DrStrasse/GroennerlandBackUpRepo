import bpy,bmesh,json,sys
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'design/v14';args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];tags=args or [f'{f}_{role}' for f in ['fg','orpo','army','sec'] for role in ['office','parade']]
for tag in tags:
 bpy.ops.wm.open_mainfile(filepath=str(O/f'{tag}.blend'));s=bpy.context.scene;cam=s.camera;report=json.loads((O/f'{tag}_qa.json').read_text());cuts=[]
 for ob in list(bpy.data.objects):
  if ob.type!='MESH' or not ob.name.startswith(('V05_center_fly','V05_parade_fly_edge')):continue
  oldmax=max((ob.matrix_world@v.co).z for v in ob.data.vertices);oldverts=len(ob.data.vertices);bm=bmesh.new();bm.from_mesh(ob.data)
  p=ob.matrix_world.inverted()@Vector((0,0,58.20));n=ob.matrix_world.to_3x3().transposed()@Vector((0,0,1))
  ret=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-6,plane_co=p,plane_no=n,clear_outer=True,clear_inner=False)
  edges=[e for e in ret['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_boundary]
  if edges:
   caps=bmesh.ops.holes_fill(bm,edges=edges,sides=0)['faces'];uv=bm.loops.layers.uv.active
   for face in caps:
    face.smooth=False
    if uv:
     coords=[loop.vert.co for loop in face.loops];xmin=min(v.x for v in coords);xmax=max(v.x for v in coords);ymin=min(v.y for v in coords);ymax=max(v.y for v in coords)
     for loop in face.loops:loop[uv].uv=((loop.vert.co.x-xmin)/max(1e-7,xmax-xmin),(loop.vert.co.y-ymin)/max(1e-7,ymax-ymin))
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free();ob.data.update()
  for v in ob.data.vertices:
   ws=sorted([(g.group,g.weight) for g in v.groups if g.weight>1e-8],key=lambda x:-x[1])[:3];total=sum(w for _,w in ws);assert total>0
   for group in ob.vertex_groups:group.remove([v.index])
   for i,w in ws:ob.vertex_groups[i].add([v.index],w/total,'REPLACE')
  ob.data.calc_loop_triangles();zmax=max((ob.matrix_world@v.co).z for v in ob.data.vertices);assert zmax<58.201 and not any(t.area<1e-10 for t in ob.data.loop_triangles)
  cuts.append({'name':ob.name,'old_max_z':oldmax,'new_max_z':zmax,'old_vertices':oldverts,'new_vertices':len(ob.data.vertices),'end_capped':True,'max_weights':max(len(v.groups) for v in ob.data.vertices),'uv_present':bool(ob.data.uv_layers)})
 assert len(cuts)==(2 if tag.endswith('parade') else 1),cuts
 report['closure_trim']=cuts;report['closure_reason']='Old center closure ran to z60 inside neck opening (lowest facing about z58.316); clipped and capped at z58.20. No rods extend into throat.'
 s['V14_closure_trim']='Closure ends clipped and capped below neck opening at z58.20; cap V13 unchanged.';bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(O/f'{tag}.blend'),compress=True);(O/f'{tag}_qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
 def render(name,pos,target,scale,w,h):
  cam.data.type='ORTHO';cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.filepath=str(O/f'{tag}_{name}.png');bpy.ops.render.render(write_still=True);print('V14_CLOSURE_RENDER',tag,name,flush=True)
 render('front',(0,-140,74),(0,-.3,52),30,1100,1100);render('collar',(18,-95,76),(0,0,61.3),13.5,1100,900)
 if tag in ['fg_office','fg_parade','sec_parade']:render('full',(75,-230,92),(0,0,37),86,900,1250)
 print('V14_CLOSURE_COMPLETE',tag,flush=True)
print('V14_ALL_CLOSURES_COMPLETE',flush=True)
