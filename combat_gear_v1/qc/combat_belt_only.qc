// Standalone Combat Gear v1 part: combat_belt_only (male_04 ValveBiped rig)
// Strict USER_QC_RULES.md syntax; StudioMDL compilation to be run by user.
$modelname "groennerland/combat_gear_v1/combat_belt_only.mdl"
$surfaceprop "cloth"
$contents "solid"
$cdmaterials ""
$cdmaterials "models/groennerland/combat_gear_v1/"
$body "combat_belt_only" "../parts/combat_belt_only.smd"
$sequence "idle" "idle.smd" fps 1
$illumposition 0 0 50
$eyeposition 0 0 70

$lod 25
{

replacemodel "../parts/combat_belt_only.smd" "../parts/lod1/combat_belt_only_lod1.smd"

}

$lod 55
{

replacemodel "../parts/combat_belt_only.smd" "../parts/lod2/combat_belt_only_lod2.smd"

}
