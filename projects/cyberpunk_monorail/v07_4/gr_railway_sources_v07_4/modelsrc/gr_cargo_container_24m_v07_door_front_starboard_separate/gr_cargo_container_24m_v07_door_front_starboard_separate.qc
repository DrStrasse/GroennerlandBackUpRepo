$modelname "groennerland/railway_v07/gr_cargo_container_24m_v07_door_front_starboard_separate.mdl"
$upaxis Z
$surfaceprop "metal"
$cdmaterials "models/groennerland/railway_v07"
$body "door" "door.smd"
$bonemerge "door_front_starboard"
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
 $mass 350
 $concave
}
