// Standalone game-ready training gear part: elbow_pad (male_04 ValveBiped rig)
// Strict USER_QC_RULES.md syntax; StudioMDL compilation to be run by user.
$modelname "groennerland/training_gear_v2/elbow_pad.mdl"
$surfaceprop "cloth"
$contents "solid"
$cdmaterials ""
$cdmaterials "models/groennerland/training_gear_v2/"
$body "elbow_pad" "../parts/elbow_pad.smd"
$sequence "idle" "idle.smd" fps 1
$illumposition 0 0 50
$eyeposition 0 0 70

$lod 25
{

replacemodel "../parts/elbow_pad.smd" "../parts/lod1/elbow_pad_lod1.smd"

}

$lod 55
{

replacemodel "../parts/elbow_pad.smd" "../parts/lod2/elbow_pad_lod2.smd"

}
