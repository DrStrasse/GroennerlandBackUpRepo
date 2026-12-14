from pathlib import Path
import subprocess,sys
R=Path('/home/user');B=R/'.local/opt/blender-4.5.9-linux-x64/blender'
steps=[('library_build','design/v09/Rank_library_v09.blend','refine_boards_v10.py'),('library_seating','design/v10/Rank_library_v10.blend','seat_and_check_v10.py'),('office_build','design/v09/human_office.blend','fit_boards_v10.py'),('office_seating','design/v10/human_office.blend','seat_and_check_v10.py'),('parade_build','design/v09/human_parade.blend','fit_boards_v10.py'),('parade_seating','design/v10/human_parade.blend','seat_and_check_v10.py'),('library_render','design/v10/Rank_library_v10.blend','render_boards_v10.py'),('office_render','design/v10/human_office.blend','render_uniform_v10.py'),('parade_render','design/v10/human_parade.blend','render_uniform_v10.py'),('office_qa','design/v10/human_office.blend','check_uniform_v10.py'),('parade_qa','design/v10/human_parade.blend','check_uniform_v10.py')]
for name,scene,script in steps:
 print('V10_START',name,flush=True)
 with (R/'design'/('v10_'+name+'.log')).open('w') as f:p=subprocess.run([str(B),'-b',scene,'-t','2','--python-exit-code','1','--python','scripts/'+script],cwd=R,stdout=f,stderr=subprocess.STDOUT)
 if p.returncode:print('V10_FAILED',name,p.returncode,flush=True);sys.exit(p.returncode)
 print('V10_DONE',name,flush=True)
print('V10_PIPELINE_COMPLETE',flush=True)
