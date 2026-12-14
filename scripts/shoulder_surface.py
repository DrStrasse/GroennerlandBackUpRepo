import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
b=bpy.data.objects['army_male_04_wehrmachtbody'];tree=BVHTree.FromObject(b,bpy.context.evaluated_depsgraph_get())
for y in [-5,-4.5,-4,-3,-2,-1,0,1,2,3,4,5,6]:
 hit,n,face,d=tree.ray_cast(Vector((5.5,y,75)),Vector((0,0,-1)),30)
 print(y,tuple(round(x,3) for x in hit) if hit else None)
