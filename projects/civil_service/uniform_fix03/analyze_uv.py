from pathlib import Path
import sys,numpy as np,json
K=Path('/var/tmp/gr_uniform_fix02/kit');sys.path.insert(0,str(K/'tools'));sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'uniform_fix02'));from smd_io_v26 import read_smd;from skinning import world
for dep in ['fg','orpo','gestapo','komitet','party']:
 d=read_smd(K/'modelsrc/female_01'/dep/('band2.smd' if dep=='party' else 'armband.smd'));w=world(d);a=w['ValveBiped.Bip01_R_UpperArm'][:3,3];ax=w['ValveBiped.Bip01_R_Forearm'][:3,3]-a;ax/=np.linalg.norm(ax);lat=np.array([-1.,0,0]);lat-=ax*np.dot(lat,ax);lat/=np.linalg.norm(lat);front=np.cross(ax,lat)
 if front[1]>0:front=-front
 pts=np.array([list(map(float,v[1:4])) for m,tr in d['triangles'] for v in tr]);uv=np.array([list(map(float,v[7:9])) for m,tr in d['triangles'] for v in tr]);r=pts-a;t=r@ax;x=r@lat;y=r@front;phi=np.arctan2(y,x);radius=np.sqrt(x*x+y*y)
 for center in [[.785,.6]] if dep!='party' else [[.5,.5]]:
  u0,v0=center;near=(abs(uv[:,0]-u0)<.08)&(abs(uv[:,1]-v0)<.12);pc=np.angle(np.mean(np.exp(1j*phi[near])));un=np.angle(np.exp(1j*(phi-pc)));sel=near&(abs(un)<.5);A=np.c_[uv[sel]-center,np.ones(sum(sel))];res=np.linalg.lstsq(A,np.c_[un[sel]*np.median(radius[sel]),-t[sel]],rcond=None)[0];print(dep,'R',np.median(radius[sel]),'pc',pc,'samples',sum(sel),'dXY/dUV',res.tolist(),'uvranges',uv.min(0),uv.max(0))
