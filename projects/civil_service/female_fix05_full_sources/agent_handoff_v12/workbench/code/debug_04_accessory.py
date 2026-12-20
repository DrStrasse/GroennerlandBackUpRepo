from pathlib import Path
import sys,numpy as np
from mathutils.bvhtree import BVHTree
R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd
folder=B/'modelsrc/female_04/fg';import json
m=next(m for m in json.loads((B/'MODELS.json').read_text()) if m['model']=='female_04' and m['department']=='fg');g=next(g for g in m['bodygroups'] if g['name']=='Headset');acc=read_smd(folder/g['states'][3]['file']);hat=read_smd(R/'head_final/modelsrc/female_04/fg/hat_beret.smd')
def tree(d):
 p=[tuple(map(float,v[1:4])) for _,t in d['triangles'] for v in t];return BVHTree.FromPolygons(p,[tuple(range(i,i+3)) for i in range(0,len(p),3)],all_triangles=True)
ov=tree(hat).overlap(tree(acc));print('OVERLAP',len(ov))
for i,j in ov:print('HAT',i,np.mean([list(map(float,v[1:4])) for v in hat['triangles'][i][1]],axis=0),'ACC',j,np.mean([list(map(float,v[1:4])) for v in acc['triangles'][j][1]],axis=0))
(Path(__file__).resolve().parent/'ACCESSORY_04_CONTACT_DEBUG.json').write_text(json.dumps([{'hat_triangle':i,'hat_center':np.mean([list(map(float,v[1:4])) for v in hat['triangles'][i][1]],axis=0).tolist(),'accessory_triangle':j,'accessory_center':np.mean([list(map(float,v[1:4])) for v in acc['triangles'][j][1]],axis=0).tolist()} for i,j in ov],indent=2))
