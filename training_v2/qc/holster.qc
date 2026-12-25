// Standalone game-ready training gear part: holster (male_04 ValveBiped rig)
// Strict USER_QC_RULES.md syntax; StudioMDL compilation to be run by user.
$modelname "groennerland/training_gear_v2/holster.mdl"
$surfaceprop "cloth"
$contents "solid"
$cdmaterials ""
$cdmaterials "models/groennerland/training_gear_v2/"
$body "holster" "../parts/holster.smd"
$sequence "idle" "idle.smd" fps 1
$illumposition 0 0 50
$eyeposition 0 0 70

$lod 25
{

replacemodel "../parts/holster.smd" "../parts/lod1/holster_lod1.smd"

}

$lod 55
{

replacemodel "../parts/holster.smd" "../parts/lod2/holster_lod2.smd"

}
