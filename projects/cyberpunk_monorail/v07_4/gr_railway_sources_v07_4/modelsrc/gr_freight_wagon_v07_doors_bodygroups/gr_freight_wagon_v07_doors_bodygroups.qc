// V07.4 source-only. Fixed VPhysics per MDL; bodygroups NEVER switch physics.
$modelname "groennerland/railway_v07/gr_freight_wagon_v07_doors_bodygroups.mdl"
$upaxis Z
$surfaceprop "metal"
$cdmaterials "models/groennerland/railway_v07"
$maxverts 60000 30000
$body "body_00" "body_00.smd"
$bodygroup "door_port_rear"
{
 blank
 studio "door_port_rear_closed.smd"
 studio "door_port_rear_open.smd"
}
$bodygroup "door_port_front"
{
 blank
 studio "door_port_front_closed.smd"
 studio "door_port_front_open.smd"
}
$bodygroup "door_starboard_rear"
{
 blank
 studio "door_starboard_rear_closed.smd"
 studio "door_starboard_rear_open.smd"
}
$bodygroup "door_starboard_front"
{
 blank
 studio "door_starboard_front_closed.smd"
 studio "door_starboard_front_open.smd"
}
$bonemerge "chassis"
$bonemerge "door_port_rear"
$bonemerge "door_port_front"
$bonemerge "door_starboard_rear"
$bonemerge "door_starboard_front"
$sequence "idle" "idle.smd" fps 1
$lod 2400
{
 replacemodel "body_00.smd" "body_00_lod1.smd"
 replacemodel "door_port_rear_closed.smd" "door_port_rear_closed_lod1.smd"
 replacemodel "door_port_rear_open.smd" "door_port_rear_open_lod1.smd"
 replacemodel "door_port_front_closed.smd" "door_port_front_closed_lod1.smd"
 replacemodel "door_port_front_open.smd" "door_port_front_open_lod1.smd"
 replacemodel "door_starboard_rear_closed.smd" "door_starboard_rear_closed_lod1.smd"
 replacemodel "door_starboard_rear_open.smd" "door_starboard_rear_open_lod1.smd"
 replacemodel "door_starboard_front_closed.smd" "door_starboard_front_closed_lod1.smd"
 replacemodel "door_starboard_front_open.smd" "door_starboard_front_open_lod1.smd"
}
$lod 6000
{
 replacemodel "body_00.smd" "body_00_lod2.smd"
 replacemodel "door_port_rear_closed.smd" "door_port_rear_closed_lod2.smd"
 replacemodel "door_port_rear_open.smd" "door_port_rear_open_lod2.smd"
 replacemodel "door_port_front_closed.smd" "door_port_front_closed_lod2.smd"
 replacemodel "door_port_front_open.smd" "door_port_front_open_lod2.smd"
 replacemodel "door_starboard_rear_closed.smd" "door_starboard_rear_closed_lod2.smd"
 replacemodel "door_starboard_rear_open.smd" "door_starboard_rear_open_lod2.smd"
 replacemodel "door_starboard_front_closed.smd" "door_starboard_front_closed_lod2.smd"
 replacemodel "door_starboard_front_open.smd" "door_starboard_front_open_lod2.smd"
}
$attachment "coupler_rear" "root" -635.826772 0 44.488189 rotate 0 180 0
$attachment "coupler_front" "root" 635.826772 0 44.488189 rotate 0 0 0
$attachment "door_port_rear_pivot" "door_port_rear" 0 0 0
$attachment "door_port_front_pivot" "door_port_front" 0 0 0
$attachment "door_starboard_rear_pivot" "door_starboard_rear" 0 0 0
$attachment "door_starboard_front_pivot" "door_starboard_front" 0 0 0
$collisionmodel "collision.smd"
{
 $mass 55000
 $inertia 1
 $damping 0
 $rotdamping 0
 $concave
 $maxconvexpieces 128
}
