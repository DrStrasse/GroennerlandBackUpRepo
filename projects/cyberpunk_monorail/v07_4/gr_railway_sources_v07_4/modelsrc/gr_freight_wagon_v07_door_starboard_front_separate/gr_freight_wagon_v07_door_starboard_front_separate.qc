$modelname "groennerland/railway_v07/gr_freight_wagon_v07_door_starboard_front_separate.mdl"
$upaxis Z
$surfaceprop "metal"
$cdmaterials "models/groennerland/railway_v07"
$body "door" "door.smd"
$bonemerge "door_starboard_front"
$sequence "idle" "idle.smd" fps 1
$lod 2400
{
 replacemodel "door.smd" "door_lod1.smd"
}
$lod 6000
{
 replacemodel "door.smd" "door_lod2.smd"
}
$collisionmodel "collision.smd"
{
 $mass 900
 $concave
}
