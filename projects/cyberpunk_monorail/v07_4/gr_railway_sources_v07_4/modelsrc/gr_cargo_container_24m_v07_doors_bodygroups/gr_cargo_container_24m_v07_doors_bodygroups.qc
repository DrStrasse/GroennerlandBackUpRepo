// V07.4 source-only. Fixed VPhysics per MDL; bodygroups NEVER switch physics.
$modelname "groennerland/railway_v07/gr_cargo_container_24m_v07_doors_bodygroups.mdl"
$upaxis Z
$surfaceprop "metal"
$cdmaterials "models/groennerland/railway_v07"
$maxverts 60000 30000
$body "body_00" "body_00.smd"
$bodygroup "door_rear_port"
{
 blank
 studio "door_rear_port_closed.smd"
 studio "door_rear_port_open.smd"
}
$bodygroup "door_rear_starboard"
{
 blank
 studio "door_rear_starboard_closed.smd"
 studio "door_rear_starboard_open.smd"
}
$bodygroup "door_front_port"
{
 blank
 studio "door_front_port_closed.smd"
 studio "door_front_port_open.smd"
}
$bodygroup "door_front_starboard"
{
 blank
 studio "door_front_starboard_closed.smd"
 studio "door_front_starboard_open.smd"
}
$bonemerge "chassis"
$bonemerge "door_rear_port"
$bonemerge "door_rear_starboard"
$bonemerge "door_front_port"
$bonemerge "door_front_starboard"
$sequence "idle" "idle.smd" fps 1
$lod 2400
{
 replacemodel "body_00.smd" "body_00_lod1.smd"
 replacemodel "door_rear_port_closed.smd" "door_rear_port_closed_lod1.smd"
 replacemodel "door_rear_port_open.smd" "door_rear_port_open_lod1.smd"
 replacemodel "door_rear_starboard_closed.smd" "door_rear_starboard_closed_lod1.smd"
 replacemodel "door_rear_starboard_open.smd" "door_rear_starboard_open_lod1.smd"
 replacemodel "door_front_port_closed.smd" "door_front_port_closed_lod1.smd"
 replacemodel "door_front_port_open.smd" "door_front_port_open_lod1.smd"
 replacemodel "door_front_starboard_closed.smd" "door_front_starboard_closed_lod1.smd"
 replacemodel "door_front_starboard_open.smd" "door_front_starboard_open_lod1.smd"
}
$lod 6000
{
 replacemodel "body_00.smd" "body_00_lod2.smd"
 replacemodel "door_rear_port_closed.smd" "door_rear_port_closed_lod2.smd"
 replacemodel "door_rear_port_open.smd" "door_rear_port_open_lod2.smd"
 replacemodel "door_rear_starboard_closed.smd" "door_rear_starboard_closed_lod2.smd"
 replacemodel "door_rear_starboard_open.smd" "door_rear_starboard_open_lod2.smd"
 replacemodel "door_front_port_closed.smd" "door_front_port_closed_lod2.smd"
 replacemodel "door_front_port_open.smd" "door_front_port_open_lod2.smd"
 replacemodel "door_front_starboard_closed.smd" "door_front_starboard_closed_lod2.smd"
 replacemodel "door_front_starboard_open.smd" "door_front_starboard_open_lod2.smd"
}
$attachment "lock_0" "root" -464.566929 -94.488189 0
$attachment "lock_1" "root" -464.566929 94.488189 0
$attachment "lock_2" "root" 464.566929 -94.488189 0
$attachment "lock_3" "root" 464.566929 94.488189 0
$attachment "door_rear_port_pivot" "door_rear_port" 0 0 0
$attachment "door_rear_starboard_pivot" "door_rear_starboard" 0 0 0
$attachment "door_front_port_pivot" "door_front_port" 0 0 0
$attachment "door_front_starboard_pivot" "door_front_starboard" 0 0 0
$collisionmodel "collision.smd"
{
 $mass 5000
 $inertia 1
 $damping 0
 $rotdamping 0
 $concave
 $maxconvexpieces 128
}
