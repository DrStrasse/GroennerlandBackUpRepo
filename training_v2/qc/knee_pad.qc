// Standalone game-ready training gear part: knee_pad (male_04 ValveBiped rig)
// Strict USER_QC_RULES.md syntax; StudioMDL compilation to be run by user.
$modelname "groennerland/training_gear_v2/knee_pad.mdl"
$surfaceprop "cloth"
$contents "solid"
$cdmaterials ""
$cdmaterials "models/groennerland/training_gear_v2/"
$body "knee_pad" "../parts/knee_pad.smd"
$sequence "idle" "idle.smd" fps 1
$illumposition 0 0 50
$eyeposition 0 0 70

$lod 25
{

replacemodel "../parts/knee_pad.smd" "../parts/lod1/knee_pad_lod1.smd"

}

$lod 55
{

replacemodel "../parts/knee_pad.smd" "../parts/lod2/knee_pad_lod2.smd"

}
