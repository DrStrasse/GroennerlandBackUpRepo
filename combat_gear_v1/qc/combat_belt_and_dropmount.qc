// Standalone Combat Gear v1 part: combat_belt_and_dropmount (male_04 ValveBiped rig)
// Strict USER_QC_RULES.md syntax; StudioMDL compilation to be run by user.
$modelname "groennerland/combat_gear_v1/combat_belt_and_dropmount.mdl"
$surfaceprop "cloth"
$contents "solid"
$cdmaterials ""
$cdmaterials "models/groennerland/combat_gear_v1/"
$body "combat_belt_and_dropmount" "../parts/combat_belt_and_dropmount.smd"
$sequence "idle" "idle.smd" fps 1
$illumposition 0 0 50
$eyeposition 0 0 70

$lod 25
{

replacemodel "../parts/combat_belt_and_dropmount.smd" "../parts/lod1/combat_belt_and_dropmount_lod1.smd"

}

$lod 55
{

replacemodel "../parts/combat_belt_and_dropmount.smd" "../parts/lod2/combat_belt_and_dropmount_lod2.smd"

}
