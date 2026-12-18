import numpy as np
from cranial_fields import smooth
NAMES=['vault_hair','swept_forelock','temple_hair','occipital_hair']
def hair_displacement(points,p,taper=None):
 q=np.asarray(points);x,y,z=q.T;rad=q-np.array([0,2.5,13.5]);rad/=np.maximum(np.linalg.norm(rad,axis=1)[:,None],1e-9)
 thickness=p[0]*smooth((z-14)/5.)
 thickness+=p[1]*np.exp(-((x+2.3)/3.6)**2-((y+2.6)/3.5)**2)*smooth((z-15)/3.)
 thickness+=p[2]*np.exp(-((np.abs(x)-5.8)/2.)**2-((z-16)/3.)**2)
 thickness+=p[3]*np.exp(-((y-8.)/4.)**2-((z-15)/4.)**2)
 if taper is not None:thickness*=np.asarray(taper)
 return rad*thickness[:,None]
