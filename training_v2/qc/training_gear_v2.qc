// Standalone Training Gear v2 (belt, knee_pad, elbow_pad, holster) fitted on male_04/body.smd
// Strict USER_QC_RULES.md syntax; StudioMDL compilation to be run by user.
$modelname "groennerland/training_gear_v2/training_gear_v2.mdl"
$surfaceprop "cloth"
$contents "solid"
$cdmaterials ""
$cdmaterials "models/groennerland/training_gear_v2/"
$body "base_frame" "idle.smd"
$bodygroup "belt"
{

studio "../parts/belt.smd"
blank

}
$bodygroup "knee_pad"
{

studio "../parts/knee_pad.smd"
blank

}
$bodygroup "elbow_pad"
{

studio "../parts/elbow_pad.smd"
blank

}
$bodygroup "holster"
{

studio "../parts/holster.smd"
blank

}
$sequence "idle" "idle.smd" fps 1
$illumposition 0 0 48
$eyeposition 0 0 70

$lod 25
{

replacemodel "../parts/belt.smd" "../parts/lod1/belt_lod1.smd"
replacemodel "../parts/knee_pad.smd" "../parts/lod1/knee_pad_lod1.smd"
replacemodel "../parts/elbow_pad.smd" "../parts/lod1/elbow_pad_lod1.smd"
replacemodel "../parts/holster.smd" "../parts/lod1/holster_lod1.smd"

}

$lod 55
{

replacemodel "../parts/belt.smd" "../parts/lod2/belt_lod2.smd"
replacemodel "../parts/knee_pad.smd" "../parts/lod2/knee_pad_lod2.smd"
replacemodel "../parts/elbow_pad.smd" "../parts/lod2/elbow_pad_lod2.smd"
replacemodel "../parts/holster.smd" "../parts/lod2/holster_lod2.smd"

}
