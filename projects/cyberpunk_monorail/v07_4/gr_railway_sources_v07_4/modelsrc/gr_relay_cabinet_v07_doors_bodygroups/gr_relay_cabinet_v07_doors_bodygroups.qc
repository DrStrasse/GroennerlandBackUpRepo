// V07.4 source-only. Fixed VPhysics per MDL; bodygroups NEVER switch physics.
$modelname "groennerland/railway_v07/gr_relay_cabinet_v07_doors_bodygroups.mdl"
$upaxis Z
$surfaceprop "metal"
$cdmaterials "models/groennerland/railway_v07"
$maxverts 60000 30000
$body "body_00" "body_00.smd"
$bodygroup "door_port"
{
 blank
 studio "door_port_closed.smd"
 studio "door_port_open.smd"
}
$bodygroup "door_starboard"
{
 blank
 studio "door_starboard_closed.smd"
 studio "door_starboard_open.smd"
}
$bonemerge "chassis"
$bonemerge "door_port"
$bonemerge "door_starboard"
$sequence "idle" "idle.smd" fps 1
$lod 2400
{
 replacemodel "body_00.smd" "body_00_lod1.smd"
 replacemodel "door_port_closed.smd" "door_port_closed_lod1.smd"
 replacemodel "door_port_open.smd" "door_port_open_lod1.smd"
 replacemodel "door_starboard_closed.smd" "door_starboard_closed_lod1.smd"
 replacemodel "door_starboard_open.smd" "door_starboard_open_lod1.smd"
}
$lod 6000
{
 replacemodel "body_00.smd" "body_00_lod2.smd"
 replacemodel "door_port_closed.smd" "door_port_closed_lod2.smd"
 replacemodel "door_port_open.smd" "door_port_open_lod2.smd"
 replacemodel "door_starboard_closed.smd" "door_starboard_closed_lod2.smd"
 replacemodel "door_starboard_open.smd" "door_starboard_open_lod2.smd"
}
$attachment "door_port_pivot" "door_port" 0 0 0
$attachment "door_starboard_pivot" "door_starboard" 0 0 0
$collisionmodel "collision.smd"
{
 $mass 220
 $inertia 1
 $damping 0
 $rotdamping 0
 $concave
 $maxconvexpieces 128
}
