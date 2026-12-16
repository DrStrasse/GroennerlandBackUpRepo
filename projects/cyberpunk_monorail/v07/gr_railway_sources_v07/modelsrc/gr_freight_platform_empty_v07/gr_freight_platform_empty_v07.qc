// Source-only release. StudioMDL / in-game acceptance is pending.
$modelname "groennerland/railway_v07/gr_freight_platform_empty_v07.mdl"
$upaxis Z
$surfaceprop "metal"
$cdmaterials "models/groennerland/railway_v07"
$maxverts 60000 30000
$body "part_00" "part_00.smd"
$body "part_01" "part_01.smd"
$sequence "idle" "idle.smd" fps 1
$lod 2400
{
    replacemodel "part_00.smd" "part_00_lod1.smd"
    replacemodel "part_01.smd" "part_01_lod1.smd"
}
$lod 6000
{
    replacemodel "part_00.smd" "part_00_lod2.smd"
    replacemodel "part_01.smd" "part_01_lod2.smd"
}
$attachment "coupler_rear" "root" -586.614173 0 44.488189 rotate 0 180 0
$attachment "coupler_front" "root" 586.614173 0 44.488189 rotate 0 0 0
$collisionmodel "collision.smd"
{
    $mass 23000
    $inertia 1
    $damping 0
    $rotdamping 0
    $concave
    $maxconvexpieces 128
}
