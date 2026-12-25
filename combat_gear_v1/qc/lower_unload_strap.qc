// Standalone Combat Gear v1 part: lower_unload_strap (male_04 ValveBiped rig)
// Strict USER_QC_RULES.md syntax; StudioMDL compilation to be run by user.
$modelname "groennerland/combat_gear_v1/lower_unload_strap.mdl"
$surfaceprop "cloth"
$contents "solid"
$cdmaterials ""
$cdmaterials "models/groennerland/combat_gear_v1/"
$body "lower_unload_strap" "../parts/lower_unload_strap.smd"
$sequence "idle" "idle.smd" fps 1
$illumposition 0 0 50
$eyeposition 0 0 70

$lod 25
{

replacemodel "../parts/lower_unload_strap.smd" "../parts/lod1/lower_unload_strap_lod1.smd"

}

$lod 55
{

replacemodel "../parts/lower_unload_strap.smd" "../parts/lod2/lower_unload_strap_lod2.smd"

}
