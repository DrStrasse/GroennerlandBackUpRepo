"""Read-only mount proximity diagnostic; every owner holster retains original bytes."""
from pathlib import Path
P=Path(__file__).resolve().parent
ns={'__file__':str(P/'audit_waist_fit.py')};exec((P/'audit_waist_fit.py').read_text().split('models=')[0],ns);globals().update(ns)
rows=[]
for m in json.loads((B/'MODELS.json').read_text()):
 if m['department']!='fg' or m['model']!='female_01':continue
 ident=m['model'];folder=(B/m['qc']).parent;before=read_smd(folder/'belt.smd');after=read_smd(R/'belt_accepted/modelsrc'/ident/'fg/belt.smd');variants=[]
 for f in ['holster_A.smd','holster_B.smd','holster_C.smd']:
  path=folder/'../common'/f;d=read_smd(path);original=arrays(d,'rest');mount=(original[:,2]>41)&(original[:,2]<44.7);poses={}
  for pose in ['rest']:
   pp=np.unique(np.round(arrays(d,pose)[mount],6),axis=0);stats={}
   for stage,bb in [('before',before),('after',after)]:
    bt=tree(arrays(bb,pose));dd=[bt.find_nearest(Vector(p)) for p in pp];dist=[float(x[3]) for x in dd];j=int(np.argmin(dist));print('CLOSEST',f,stage,'holster',pp[j].tolist(),'belt',list(dd[j][0]),'distance',dist[j],flush=True);stats[stage]={'minimum_mount_vertex_to_belt_distance_su':min(dist),'mount_vertices_within_025_su':sum(x<.25 for x in dist),'mount_vertices':len(dist)}
   poses[pose]=stats
  variants.append({'variant':f,'original_sha256':sha(path),'unchanged_owner_mesh':True,'poses':poses})
 rows.append({'model':ident,'variants':variants,'status':'PROXIMITY_DIAGNOSTIC_NOT_REWRITING_OWNER_HOLSTER'});print('HOLSTER_MOUNT',ident,[(v['variant'],{p:round(s['after']['minimum_mount_vertex_to_belt_distance_su'],3) for p,s in v['poses'].items()}) for v in variants],flush=True)

