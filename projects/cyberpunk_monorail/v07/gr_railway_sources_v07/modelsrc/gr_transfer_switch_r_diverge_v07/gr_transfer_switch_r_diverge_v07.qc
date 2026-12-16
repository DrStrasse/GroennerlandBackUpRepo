// Source-only release. StudioMDL / in-game acceptance is pending.
$modelname "groennerland/railway_v07/gr_transfer_switch_r_diverge_v07.mdl"
$upaxis Z
$surfaceprop "metal"
$cdmaterials "models/groennerland/railway_v07"
$maxverts 60000 30000
$staticprop
$body "part_00" "part_00.smd"
$body "part_01" "part_01.smd"
$body "part_02" "part_02.smd"
$sequence "idle" "idle.smd" fps 1
$lod 2400
{
    replacemodel "part_00.smd" "part_00_lod1.smd"
    replacemodel "part_01.smd" "part_01_lod1.smd"
    replacemodel "part_02.smd" "part_02_lod1.smd"
}
$lod 6000
{
    replacemodel "part_00.smd" "part_00_lod2.smd"
    replacemodel "part_01.smd" "part_01_lod2.smd"
    replacemodel "part_02.smd" "part_02_lod2.smd"
}
$collisionmodel "collision.smd"
{
    $mass 5000
    $inertia 1
    $damping 0
    $rotdamping 0
    $concave
    $maxconvexpieces 128
}

$attachment "in" "root" 0.000000 0.000000 0.000000 rotate -0.000000 0.000000 0
$attachment "out_straight" "root" 7086.614173 0.000000 0.000000 rotate -0.000000 0.000000 0
$attachment "out_diverge" "root" 7069.882337 -408.937240 0.000000 rotate -0.000000 -6.620846 0
