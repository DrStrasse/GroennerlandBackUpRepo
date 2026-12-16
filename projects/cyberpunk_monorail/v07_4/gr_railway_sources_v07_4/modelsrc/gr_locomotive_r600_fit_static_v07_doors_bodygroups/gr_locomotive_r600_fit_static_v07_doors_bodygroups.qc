// V07.4 source-only. Fixed VPhysics per MDL; bodygroups NEVER switch physics.
$modelname "groennerland/railway_v07/gr_locomotive_r600_fit_static_v07_doors_bodygroups.mdl"
$upaxis Z
$surfaceprop "metal"
$cdmaterials "models/groennerland/railway_v07"
$maxverts 60000 30000
$body "body_00" "body_00.smd"
$body "body_01" "body_01.smd"
$body "body_02" "body_02.smd"
$body "body_03" "body_03.smd"
$body "body_04" "body_04.smd"
$body "body_05" "body_05.smd"
$body "body_06" "body_06.smd"
$body "body_07" "body_07.smd"
$body "body_08" "body_08.smd"
$body "body_09" "body_09.smd"
$bodygroup "cab_entry_sliding"
{
 blank
 studio "cab_entry_sliding_closed.smd"
 studio "cab_entry_sliding_open.smd"
}
$bonemerge "chassis"
$bonemerge "cab_entry_sliding"
$sequence "idle" "idle.smd" fps 1
$lod 2400
{
 replacemodel "body_00.smd" "body_00_lod1.smd"
 replacemodel "body_01.smd" "body_01_lod1.smd"
 replacemodel "body_02.smd" "body_02_lod1.smd"
 replacemodel "body_03.smd" "body_03_lod1.smd"
 replacemodel "body_04.smd" "body_04_lod1.smd"
 replacemodel "body_05.smd" "body_05_lod1.smd"
 replacemodel "body_06.smd" "body_06_lod1.smd"
 replacemodel "body_07.smd" "body_07_lod1.smd"
 replacemodel "body_08.smd" "body_08_lod1.smd"
 replacemodel "body_09.smd" "body_09_lod1.smd"
 replacemodel "cab_entry_sliding_closed.smd" "cab_entry_sliding_closed_lod1.smd"
 replacemodel "cab_entry_sliding_open.smd" "cab_entry_sliding_open_lod1.smd"
}
$lod 6000
{
 replacemodel "body_00.smd" "body_00_lod2.smd"
 replacemodel "body_01.smd" "body_01_lod2.smd"
 replacemodel "body_02.smd" "body_02_lod2.smd"
 replacemodel "body_03.smd" "body_03_lod2.smd"
 replacemodel "body_04.smd" "body_04_lod2.smd"
 replacemodel "body_05.smd" "body_05_lod2.smd"
 replacemodel "body_06.smd" "body_06_lod2.smd"
 replacemodel "body_07.smd" "body_07_lod2.smd"
 replacemodel "body_08.smd" "body_08_lod2.smd"
 replacemodel "body_09.smd" "body_09_lod2.smd"
 replacemodel "cab_entry_sliding_closed.smd" "cab_entry_sliding_closed_lod2.smd"
 replacemodel "cab_entry_sliding_open.smd" "cab_entry_sliding_open_lod2.smd"
}
$attachment "cab_entry_sliding_pivot" "cab_entry_sliding" 0 0 0
$collisionmodel "collision.smd"
{
 $mass 400000
 $inertia 1
 $damping 0
 $rotdamping 0
 $concave
 $maxconvexpieces 128
}
