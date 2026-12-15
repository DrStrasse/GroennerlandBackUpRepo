"""Actual serialized V32 cuffs with actual V30 basecolor textures.
Neutral Blender preview only, not Source shader/game certification.
"""
import bpy,sys,ast,math,json,struct,zlib,re
from pathlib import Path
from mathutils import Vector
R=Path('/home/user');S=R/'compile/v30_rc1';O=R/('design/v32/weightfit_qa' if '--weightfit' in sys.argv else 'design/v32/qa');O.mkdir(parents=True,exist_ok=True);sys.path.insert(0,str(R/'tools/BlenderSourceTools'));import io_scene_valvesource;io_scene_valvesource.register()
tree=ast.parse((R/'scripts/test_render_v31.py').read_text());node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='render');exec(compile(ast.Module(body=[node],type_ignores=[]),'v31_actual_basecolor_renderer','exec'))
for foot in ['jackboots','combatboots']:
 render(R/('staging/v32_cuffs_weightfit/modelsrc/humans/male_04/army/service' if '--weightfit' in sys.argv else 'staging/v32_cuffs/modelsrc/humans/male_04/army/service')/('lower_'+foot+'_plain.smd'),foot+'_rebuilt','boot')
print('V32_REBUILT_CUFF_PREVIEWS_COMPLETE',flush=True)
