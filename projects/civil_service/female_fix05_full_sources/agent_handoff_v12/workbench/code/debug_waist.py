from pathlib import Path
P=Path(__file__).resolve().parent
ns={'__file__':str(P/'audit_waist_fit.py')};exec((P/'audit_waist_fit.py').read_text().split('models=')[0],ns)
globals().update(ns)
u=read_smd(B/'modelsrc/female_01/fg/upper_long.smd');b=read_smd(R/'belt_final/modelsrc/female_01/fg/belt.smd');up=arrays(u,'rest').reshape(-1,3,3);mask=(up[:,:,2].max(1)<46.5)&(up[:,:,2].min(1)>38)&(np.abs(up[:,:,0]).max(1)<10)
for pose in ['rest','forward25']:
 ut=tree(arrays(u,pose).reshape(-1,3,3)[mask].reshape(-1,3));g=[];bp=arrays(b,pose);orig=arrays(b,'rest');vv=[v for _,t in b['triangles'] for v in t]
 for j,p in enumerate(bp):
  h,n,i,dist=ut.find_nearest(Vector(p));h=np.array(h);n=np.array(n);n*=1 if np.dot(n[:2],h[:2]-[0,-.2])>0 else -1;gap=float(np.dot(p-h,n));g.append((gap,j,h,n,dist))
 g.sort(key=lambda a:a[0]);print(pose,'range',g[0][0],g[-1][0],flush=True)
 for gap,j,h,n,dist in g[:3]:print('BAD',gap,'orig',orig[j],'posed',bp[j],'hit',h,'normal',n,'distance',dist,'weights',weights(vv[j]),flush=True)
