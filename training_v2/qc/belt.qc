// Standalone game-ready training gear part: belt (male_04 ValveBiped rig)
// Strict USER_QC_RULES.md syntax; StudioMDL compilation to be run by user.
$modelname "groennerland/training_gear_v2/belt.mdl"
$surfaceprop "cloth"
$contents "solid"
$cdmaterials ""
$cdmaterials "models/groennerland/training_gear_v2/"
$body "belt" "../parts/belt.smd"
$sequence "idle" "idle.smd" fps 1
$illumposition 0 0 50
$eyeposition 0 0 70

$lod 25
{

replacemodel "../parts/belt.smd" "../parts/lod1/belt_lod1.smd"

}

$lod 55
{

replacemodel "../parts/belt.smd" "../parts/lod2/belt_lod2.smd"

}
