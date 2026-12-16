// Source-only release. StudioMDL / in-game acceptance is pending.
$modelname "groennerland/railway_v07/gr_track_transition_out_r1200_r_24m_v07.mdl"
$upaxis Z
$surfaceprop "concrete"
$cdmaterials "models/groennerland/railway_v07"
$maxverts 60000 30000
$staticprop
$body "part_00" "part_00.smd"
$sequence "idle" "idle.smd" fps 1
$lod 2400
{
    replacemodel "part_00.smd" "part_00_lod1.smd"
}
$lod 6000
{
    replacemodel "part_00.smd" "part_00_lod2.smd"
}
$attachment "in" "root" 0.000000 0.000000 0.000000 rotate -0.000000 0.000000 0
$attachment "out" "root" 944.856700 -6.298457 0.000000 rotate -0.000000 -0.572958 0
$collisionmodel "collision.smd"
{
    $mass 5000
    $inertia 1
    $damping 0
    $rotdamping 0
    $concave
    $maxconvexpieces 128
}
