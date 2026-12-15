"""Exercise the actual fixed writer functions without rerunning old one-shot jobs."""
from pathlib import Path
import ast,struct,json
import numpy as np
from PIL import Image
R=Path('/home/user');Q=Path('/var/tmp/gr42');O=Q/'generator_tests';O.mkdir(parents=True,exist_ok=True);results=[]
for file,function in [('preview_department_armbands.py','write_vtf'),('stage_approved_officer_glasses.py','vtf'),('build_cloth_holster_trials.py','vtf'),('refine_v35_humans.py','plain_vtf')]:
 source=(R/'scripts'/file).read_text();tree=ast.parse(source);nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==function];assert len(nodes)==1;ns={'np':np,'Image':Image,'struct':struct};exec(compile(ast.Module(body=nodes,type_ignores=[]),file,'exec'),ns);out=O/(file+'.vtf');image=Image.new('RGBA',(8,8),(73,94,81,211))
 if file=='preview_department_armbands.py':ns[function](out,image)
 elif file=='stage_approved_officer_glasses.py':ns[function](out,(73,94,81))
 elif file=='build_cloth_holster_trials.py':ns[function](out,np.array(image))
 else:out.write_bytes(ns[function]())
 b=out.read_bytes();flags=struct.unpack_from('<I',b,20)[0];assert b[56]==1 and flags&0x300==0x300;results.append({'generator':file,'function':function,'mip_levels':1,'NoMIP':True,'NoLOD':True,'flags':hex(flags),'passed':True})
(Q/'GENERATOR_REGRESSION_TESTS.json').write_text(json.dumps({'tests':results,'passed':4,'old_build_jobs_not_rerun':True},indent=2)+'\n');print('SINGLE_MIP_GENERATORS_REGRESSION_PASS',len(results))
