// Combat Gear v1 (male_04/army/field) — strict USER_QC_RULES.md syntax
// StudioMDL compilation to be run by user.
$modelname "groennerland/combat_gear_v1/combat_gear_v1.mdl"
$surfaceprop "cloth"
$contents "solid"
$cdmaterials ""
$cdmaterials "models/groennerland/combat_gear_v1/"
$cdmaterials "models/groennerland/humans/male_04/army/field/"
$body "base_frame" "idle.smd"
$bodygroup "combat_belt_only"
{

studio "../parts/combat_belt_only.smd"
blank

}
$bodygroup "lower_unload_strap"
{

studio "../parts/lower_unload_strap.smd"
blank

}
$bodygroup "combat_drop_mount"
{

studio "../parts/combat_drop_mount.smd"
blank

}
$sequence "idle" "idle.smd" fps 1
$illumposition 0 0 48
$eyeposition 0 0 70

$lod 25
{

replacemodel "../parts/combat_belt_only.smd" "../parts/lod1/combat_belt_only_lod1.smd"
replacemodel "../parts/lower_unload_strap.smd" "../parts/lod1/lower_unload_strap_lod1.smd"
replacemodel "../parts/combat_drop_mount.smd" "../parts/lod1/combat_drop_mount_lod1.smd"

}

$lod 55
{

replacemodel "../parts/combat_belt_only.smd" "../parts/lod2/combat_belt_only_lod2.smd"
replacemodel "../parts/lower_unload_strap.smd" "../parts/lod2/lower_unload_strap_lod2.smd"
replacemodel "../parts/combat_drop_mount.smd" "../parts/lod2/combat_drop_mount_lod2.smd"

}
