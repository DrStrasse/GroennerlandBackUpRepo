import bpy,bmesh,json
from pathlib import Path
s=bpy.context.scene
code=Path('/home/user/scripts/prepare_source_v11.py').read_text();exec(code[code.index('# Bake real existing'):code.index('# Consolidate constant')])
O=Path('/home/user/.cache/v11_eye_bake');O.mkdir(parents=True,exist_ok=True)
for name,im in bakeimages.items():
 im.filepath_raw=str(O/(im.name+'.png'));im.file_format='PNG';im.save();print('EYE_BAKE_IMAGE',im.filepath_raw,flush=True)
print('V11_STATIC_EYE_BAKE_COMPLETE',flush=True)
