$modelname "groennerland/railway_v07/gr_locomotive_r600_fit_static_v07_cab_entry_sliding_separate.mdl"
$upaxis Z
$surfaceprop "metal"
$cdmaterials "models/groennerland/railway_v07"
$body "door" "door.smd"
$bonemerge "cab_entry_sliding"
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
 $mass 90
 $concave
}
