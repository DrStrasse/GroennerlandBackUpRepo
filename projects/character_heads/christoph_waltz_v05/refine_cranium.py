from pathlib import Path
import numpy as np,json
from scipy.spatial import ConvexHull
from scipy.optimize import least_squares
from cranial_fields import displacement,PARAMETERS
from hair_volume import hair_displacement,NAMES
P=Path(__file__).resolve().parent;G=np.load(P/'work/V04_GEOMETRY.npz');views=json.loads((P/'research/FACE_LOCKED_CAMERAS.json').read_text())['views'];ann=json.loads((P/'research/SILHOUETTE_ANNOTATIONS.json').read_text())
# This is an explicit, conservative volume correction, NOT the rejected joint
# hidden-skull/hair solver. Skull parameters are fixed before fitting the groom.
skull=np.array([.75,-.10,2.20,.15,.85,.25,.05,0.])
head=G['head'];d=displacement(head,skull,G['protected'],fade=G['fade']);hn=head+d
hc=G['hair'];hbase=hc+displacement(hc,skull)
sel=np.flatnonzero((head[:,2]>13.0)|((head[:,1]>2.5)&(head[:,2]>9.2)))[::2]
weights={'HANSLANDA_(1).jpg':1.,'images (2).jpeg':.85,'Landa_cinema_closeup.jpg':1.3,'ear_side_observation.jpg':.12}
def project(pts,v):
 c=np.c_[pts[:,0],pts[:,2]-10,-pts[:,1]];return (v['scale']*(c@np.array(v['rotation_canonical_to_image']))[:,:2]+v['translation_2d'])*[1,-1]
def residual(pts,v):
 xy=project(pts,v);hull=ConvexHull(xy);poly=xy[hull.vertices];a=poly;b=np.roll(poly,-1,0);edge=b-a;targets=np.array(v['points']);t=np.clip(np.sum((targets[:,None,:]-a)*edge,2)/np.maximum(np.sum(edge*edge,1),1e-9),0,1);dd=targets[:,None,:]-(a+t[:,:,None]*edge);dist=np.sqrt(np.min(np.sum(dd*dd,2),1));outside=np.max(targets@hull.equations[:,:2].T+hull.equations[:,2],1)>0
 return dist*np.where(outside,1.,-1.)/v['scale']
def geo(p):return np.vstack([hn[sel],hbase[::2]+hair_displacement(hc[::2],p,taper=G['hair_taper'][::2])])
prior=np.array([.65,.40,.25,.45]);sigma=np.array([.5,.45,.4,.55])
def fun(p):
 points=geo(p);r=[]
 for v in views:
  rr=residual(points,v);r.extend(rr/(.2+ann['uncertainty_pixels'][v['file']]/v['scale'])*np.sqrt(weights[v['file']]/len(rr)))
 r.extend((p-prior)/sigma*.35);return np.array(r)
fit=least_squares(fun,prior,bounds=([.15,0,0,.05],[1.6,1.0,1.0,1.6]),loss='soft_l1',f_scale=1.,max_nfev=120,diff_step=.002)
automatic_hair=fit.x.copy();fit.x=np.array([.55,.45,.20,.35])
report={'automatic_hair_suggestion_rejected_after_render':True,'rejected_automatic_hair_cm':dict(zip(NAMES,automatic_hair.tolist())),'hair_selection':'reduced after actual helmet-like render; not declared a correct final haircut','status':'NEW_EDITABLE_CANDIDATE_REQUIRES_VISUAL_REVIEW','rejected_joint_fit_not_applied':True,'skull_correction_is_art_directed_not_measured_bone':True,'skull_parameters_cm':dict(zip(PARAMETERS,skull.tolist())),'hair_parameters_cm':dict(zip(NAMES,fit.x.tolist())),'face_camera_fixed':True,'camera_and_photographic_hair_limits_retained':True,'views':[],'protected_vertices':int(G['protected'].sum()),'core_face_max_displacement_cm':float(np.max(np.linalg.norm(d[G['protected']],axis=1)))}
initial=np.vstack([head[sel],hc[::2]])
for v in views:
 b=residual(initial,v);a=residual(geo(fit.x),v);report['views'].append({'file':v['file'],'weight':weights[v['file']],'projected_envelope_rms_before_model_cm':float(np.sqrt(np.mean(b*b))),'projected_envelope_rms_after_model_cm':float(np.sqrt(np.mean(a*a))),'not_physical_measurement':True})
report['head_bounds_before_cm']=[head.min(0).tolist(),head.max(0).tolist()];report['head_bounds_after_cm']=[hn.min(0).tolist(),hn.max(0).tolist()]
(P/'research/TARGETED_REVISION.json').write_text(json.dumps(report,indent=2));np.savez_compressed(P/'work/V05_DEFORMATION.npz',head_delta=d,skull=skull,hair=fit.x)
print(json.dumps(report,indent=2))
