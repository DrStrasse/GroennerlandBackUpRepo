// Standalone Combat Gear v1 part: combat_drop_mount (male_04 ValveBiped rig)
// Strict USER_QC_RULES.md syntax; StudioMDL compilation to be run by user.
$modelname "groennerland/combat_gear_v1/combat_drop_mount.mdl"
$surfaceprop "cloth"
$contents "solid"
$cdmaterials ""
$cdmaterials "models/groennerland/combat_gear_v1/"
$body "combat_drop_mount" "../parts/combat_drop_mount.smd"
$sequence "idle" "idle.smd" fps 1
$illumposition 0 0 50
$eyeposition 0 0 70

$lod 25
{

replacemodel "../parts/combat_drop_mount.smd" "../parts/lod1/combat_drop_mount_lod1.smd"

}

$lod 55
{

replacemodel "../parts/combat_drop_mount.smd" "../parts/lod2/combat_drop_mount_lod2.smd"

}
