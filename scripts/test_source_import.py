import sys, json
from pathlib import Path
sys.path.insert(0,'/home/user/tools')
import bpy
import SourceIO
SourceIO.register()
print('SOURCEIO_REGISTERED')
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
p=Path('/home/user/models_source/GroennerOfficersUndScientists/models/groennerofficersundscientists/male_04.mdl')
r=bpy.ops.sourceio.mdl(filepath=str(p), directory=str(p.parent)+'/', files=[{'name':p.name}], import_textures=True, import_animations=False)
print('IMPORT_RESULT',r)
print('MODEL_STATS',json.dumps({'objects':len(bpy.data.objects),'meshes':len(bpy.data.meshes),'armatures':len(bpy.data.armatures),'materials':len(bpy.data.materials),'images':len(bpy.data.images),'vertices':sum(len(m.vertices) for m in bpy.data.meshes)}))
