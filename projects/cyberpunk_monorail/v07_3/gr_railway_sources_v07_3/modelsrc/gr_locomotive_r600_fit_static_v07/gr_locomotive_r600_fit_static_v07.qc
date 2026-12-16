// Source-only release. StudioMDL / in-game acceptance is pending.
$modelname "groennerland/railway_v07/gr_locomotive_r600_fit_static_v07.mdl"
$upaxis Z
$surfaceprop "metal"
$cdmaterials "models/groennerland/railway_v07"
$maxverts 60000 30000
$body "part_00" "part_00.smd"
$body "part_01" "part_01.smd"
$body "part_02" "part_02.smd"
$body "part_03" "part_03.smd"
$body "part_04" "part_04.smd"
$body "part_05" "part_05.smd"
$body "part_06" "part_06.smd"
$body "part_07" "part_07.smd"
$body "part_08" "part_08.smd"
$body "part_09" "part_09.smd"
$sequence "idle" "idle.smd" fps 1
$lod 2400
{
    replacemodel "part_00.smd" "part_00_lod1.smd"
    replacemodel "part_01.smd" "part_01_lod1.smd"
    replacemodel "part_02.smd" "part_02_lod1.smd"
    replacemodel "part_03.smd" "part_03_lod1.smd"
    replacemodel "part_04.smd" "part_04_lod1.smd"
    replacemodel "part_05.smd" "part_05_lod1.smd"
    replacemodel "part_06.smd" "part_06_lod1.smd"
    replacemodel "part_07.smd" "part_07_lod1.smd"
    replacemodel "part_08.smd" "part_08_lod1.smd"
    replacemodel "part_09.smd" "part_09_lod1.smd"
}
$lod 6000
{
    replacemodel "part_00.smd" "part_00_lod2.smd"
    replacemodel "part_01.smd" "part_01_lod2.smd"
    replacemodel "part_02.smd" "part_02_lod2.smd"
    replacemodel "part_03.smd" "part_03_lod2.smd"
    replacemodel "part_04.smd" "part_04_lod2.smd"
    replacemodel "part_05.smd" "part_05_lod2.smd"
    replacemodel "part_06.smd" "part_06_lod2.smd"
    replacemodel "part_07.smd" "part_07_lod2.smd"
    replacemodel "part_08.smd" "part_08_lod2.smd"
    replacemodel "part_09.smd" "part_09_lod2.smd"
}
$collisionmodel "collision.smd"
{
    $mass 400000
    $inertia 1
    $damping 0
    $rotdamping 0
    $concave
    $maxconvexpieces 128
}
