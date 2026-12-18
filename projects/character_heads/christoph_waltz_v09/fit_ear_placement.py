from pathlib import Path
import numpy as np,json,cv2
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parent;G=np.load(P.parent/'christoph_waltz_v05/work/V04_GEOMETRY.npz');E=np.load(P/'work/V08_GEOMETRY.npz');D=json.loads((P.parent/'christoph_waltz_v02/work/landmarks.json').read_text());priorcams=json.loads((P.parent/'christoph_waltz_v05/research/FACE_LOCKED_CAMERAS.json').read_text())['views'];F=np.c_[E['face'][:,0],E['face'][:,2]-10,-E['face'][:,1]]
annotations={'images (2).jpeg':{'side':1,'top_y':116,'bottom_y':179,'outer_x':328,'sigma_px':4},'Landa_cinema_closeup.jpg':{'side':-1,'top_y':279,'bottom_y':425,'outer_x':355,'sigma_px':7}}
views=[]
for fn,an in annotations.items():
 old=next(v for v in D['views_v02'] if v['file']==fn);pr=next(v for v in priorcams if v['file']==fn);R=np.array(pr['rotation_canonical_to_image']);A=np.array(old['landmarks_pixels'])[:,:2]*[1,-1];init=np.r_[Rotation.from_matrix(R.T).as_rotvec(),np.log(pr['scale']),pr['translation_2d']]
 N=G['face_normals'];N=np.c_[N[:,0],N[:,2],-N[:,1]];vis=np.clip(N@R[:,2],0,1);w=np.minimum(1,vis/.35)**2;w[(F[:,1]<-2)|(F[:,1]>5.2)]*=.05;w[np.abs(F[:,0])>5]*=.08;w[[75,305]]=0
 def fnc(p):
  r=Rotation.from_rotvec(p[:3]).as_matrix().T;return ((np.exp(p[3])*(F@r)[:,:2]+p[4:6]-A)*np.sqrt(w[:,None])).ravel()
 fit=least_squares(fnc,init,loss='soft_l1',f_scale=1.8,max_nfev=100);R=Rotation.from_rotvec(fit.x[:3]).as_matrix().T;s=np.exp(fit.x[3]);t=fit.x[4:6]
 views.append({'file':fn,'rotation_canonical_to_image':R.tolist(),'scale':float(s),'translation_2d':t.tolist(),'camera_face_rms_px':float(np.sqrt(np.sum(fnc(fit.x)**2)/w.sum())),'observation':an})

def project(q,v):
 c=np.c_[q[:,0],q[:,2]-10,-q[:,1]];return (v['scale']*(c@v['rotation_canonical_to_image'])[:,:2]+v['translation_2d'])*[1,-1]
def transform(q,p,side):
 x,y,z=q.T;ang=np.deg2rad(p[3]);yy=y-1.5;zz=z-11.4;out=q.copy();out[:,0]+=side*p[0]-.07*side*(y-1.5);out[:,1]=1.5+yy*np.cos(ang)+zz*np.sin(ang)+p[1];out[:,2]=11.4+(-yy*np.sin(ang)+zz*np.cos(ang))*p[4]+p[2];return out
samples={}
for side in [-1,1]:
 mask=(G['head'][:,0]*side>7.15)&(G['head'][:,2]>8.4)&(G['head'][:,2]<14.8)&(G['head'][:,1]<2.9);samples[side]=E['head'][mask]
prior=np.array([-.12,.15,-.55,5.,1.]);sigma=np.array([.30,.45,.45,6.,.06])
def residual(p):
 out=[]
 for v in views:
  a=v['observation'];pr=project(transform(samples[a['side']],p,a['side']),v);values=np.array([pr[:,1].min(),pr[:,1].max(),pr[:,0].max() if a['side']>0 else pr[:,0].min()]);tar=np.array([a['top_y'],a['bottom_y'],a['outer_x']]);out.extend((values-tar)/a['sigma_px'])
 return np.r_[out,(p-prior)/sigma*.7]
fit=least_squares(residual,prior,bounds=([-.45,-.5,-1.1,-8,.94],[.20,.70,.20,12.,1.04]),loss='soft_l1',max_nfev=160)
report={'method':'bounded photographic ear-envelope placement study on fixed evaluated v08 face; observations hand-marked with pixel grid; uncalibrated','not_exact_anatomy':True,'parameters':dict(zip(['lateral_cm','posterior_cm','vertical_cm','upper_back_tilt_deg','height_scale'],fit.x.tolist())),'prior':prior.tolist(),'views':views,'limits_reached':bool(np.any((fit.x-np.array([-.45,-.5,-1.1,-8,.94]))<.005)|np.any((np.array([.2,.7,.2,12,1.04])-fit.x)<.005)),'review_required':True}
for v in views:
 a=v['observation'];im=cv2.imread(str(P.parent/'christoph_waltz_v03/references'/v['file']))
 for p,col in [(np.array([0,0,0,0,1]),(40,100,255)),(fit.x,(50,220,60))]:
  pts=project(transform(samples[a['side']],p,a['side']),v);h=cv2.convexHull(np.int32(np.round(pts)));cv2.polylines(im,[h],True,col,1)
 cv2.imwrite(str(P/'research'/('ear_fit_'+v['file'].replace('.jpeg','.jpg'))),im)
(P/'research/EAR_PLACEMENT_STUDY.json').write_text(json.dumps(report,indent=2));np.savez_compressed(P/'work/EAR_PLACEMENT.npz',parameters=fit.x);print(json.dumps({k:v for k,v in report.items() if k!='views'},indent=2))
