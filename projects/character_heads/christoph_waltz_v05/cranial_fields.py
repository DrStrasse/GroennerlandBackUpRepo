import numpy as np
PARAMETERS=['crown_height','front_vault_height','posterior_depth','posterior_vault_height','parietal_breadth','lower_occiput_depth','upper_forehead_recession','additional_hair_envelope']
def smooth(a):a=np.clip(a,0,1);return a*a*(3-2*a)
def displacement(points,p,protected=None,hair=False,fade=None):
 q=np.asarray(points);x,y,z=q.T;d=np.zeros_like(q);high=smooth((z-14.5)/5.5);back=smooth((y+.5)/5.5);side=np.tanh(x/2)
 d[:,2]+=p[0]*high*np.exp(-((y-1.0)/6.5)**2)
 d[:,2]+=p[1]*smooth((z-16)/3.5)*np.exp(-((y+3.0)/3.)**2)
 d[:,1]+=p[2]*back*smooth((z-5.0)/8.)
 d[:,2]+=p[3]*high*np.exp(-((y-5.5)/3.2)**2)
 d[:,0]+=p[4]*side*np.exp(-((z-17.5)/4.)**2)*np.exp(-((y-2.)/5.5)**2)
 d[:,1]+=p[5]*back*np.exp(-((z-12.0)/3.2)**2)
 d[:,1]+=p[6]*smooth((z-15.5)/3.)*np.exp(-((y+4.5)/2.2)**2)
 if protected is not None:d[np.asarray(protected,dtype=bool)]=0
 if fade is not None:d*=np.asarray(fade)[:,None]
 if hair:
  center=np.array([0,2.5,13.5]);rad=q-center;rad/=np.maximum(np.linalg.norm(rad,axis=1)[:,None],1e-9)
  d+=rad*p[7]*smooth((z-12.5)/4.)[:,None]
 return d
