// V16 local inputs; native NPCMedium collision and ragdoll, no invented facial VTA or locomotion.
$modelname "groennerland/cyborgs/core/woodland.mdl"
$surfaceprop "cloth"
$contents "solid"
$cdmaterials "models/groennerland/cyborgs/core/woodland/"
$body "uniform" "body.smd"
$bodygroup "helmet"
{
    studio "part_helmet.smd"
    blank
}
$bodygroup "power"
{
    studio "part_power.smd"
    blank
}
$bodygroup "radio"
{
    studio "part_radio.smd"
    blank
}
$bodygroup "sensors"
{
    studio "part_sensors.smd"
    blank
}
$bodygroup "service"
{
    studio "part_service.smd"
    blank
}
$bodygroup "terminal"
{
    studio "part_terminal.smd"
    blank
}
$sequence "reference" "idle.smd" fps 1
$illumposition 0 0 38

$sequence "ragdoll" "ragdoll.smd" activity ACT_DIERAGDOLL 1 fps 30

$collisionjoints "physics.smd"
{
	$mass 90
	$inertia 10
	$damping 0.01
	$rotdamping 1.5
	$rootbone "NPCMedium-Pelvis"


	$jointconstrain "NPCMedium-R-Thigh" x limit -70 70 0
	$jointconstrain "NPCMedium-R-Thigh" y limit -80 30 0
	$jointconstrain "NPCMedium-R-Thigh" z limit -35 110 0

	$jointconstrain "NPCMedium-R-Calf" x limit 0 0 0
	$jointconstrain "NPCMedium-R-Calf" y limit 0 0 0
	$jointconstrain "NPCMedium-R-Calf" z limit -130 15 0

	$jointconstrain "NPCMedium-R-Foot" x limit -50 50 0
	$jointconstrain "NPCMedium-R-Foot" y limit -15 15 0
	$jointconstrain "NPCMedium-R-Foot" z limit -75 75 0

	$jointconstrain "NPCMedium-L-Thigh" x limit -70 70 0
	$jointconstrain "NPCMedium-L-Thigh" y limit -30 80 0
	$jointconstrain "NPCMedium-L-Thigh" z limit -35 110 0

	$jointconstrain "NPCMedium-L-Calf" x limit 0 0 0
	$jointconstrain "NPCMedium-L-Calf" y limit 0 0 0
	$jointconstrain "NPCMedium-L-Calf" z limit -130 15 0

	$jointconstrain "NPCMedium-L-Foot" x limit -50 50 0
	$jointconstrain "NPCMedium-L-Foot" y limit -15 15 0
	$jointconstrain "NPCMedium-L-Foot" z limit -75 75 0

	$jointconstrain "NPCMedium-L-Toe0" x limit 0 0 0
	$jointconstrain "NPCMedium-L-Toe0" y limit 0 0 0
	$jointconstrain "NPCMedium-L-Toe0" z limit 0 60 0

	$jointconstrain "NPCMedium-Spine2" x limit -50 50 0
	$jointconstrain "NPCMedium-Spine2" y limit -45 45 0
	$jointconstrain "NPCMedium-Spine2" z limit -35 60 0

	$jointconstrain "NPCMedium-L-Clavicle" x limit 0 0 0
	$jointconstrain "NPCMedium-L-Clavicle" y limit -50 50 0
	$jointconstrain "NPCMedium-L-Clavicle" z limit 0 0 0

	$jointconstrain "NPCMedium-L-UpperArm" x limit -100 100 0
	$jointconstrain "NPCMedium-L-UpperArm" y limit -100 60 0
	$jointconstrain "NPCMedium-L-UpperArm" z limit -100 60 0

	$jointconstrain "NPCMedium-L-Forearm" x limit -70 70 0
	$jointconstrain "NPCMedium-L-Forearm" y limit 0 0 0
	$jointconstrain "NPCMedium-L-Forearm" z limit -100 20 0

	$jointconstrain "NPCMedium-R-Clavicle" x limit 0 0 0
	$jointconstrain "NPCMedium-R-Clavicle" y limit -50 50 0
	$jointconstrain "NPCMedium-R-Clavicle" z limit 0 0 0

	$jointconstrain "NPCMedium-R-UpperArm" x limit -102 102 0
	$jointconstrain "NPCMedium-R-UpperArm" y limit -60 100 0
	$jointconstrain "NPCMedium-R-UpperArm" z limit -100 60 0

	$jointconstrain "NPCMedium-R-Forearm" x limit -70 70 0
	$jointconstrain "NPCMedium-R-Forearm" y limit 0 0 0
	$jointconstrain "NPCMedium-R-Forearm" z limit -100 20 0

	$jointconstrain "ValveBiped.Bip01_R_Hand" x limit -70 70 0
	$jointconstrain "ValveBiped.Bip01_R_Hand" y limit -70 70 0
	$jointconstrain "ValveBiped.Bip01_R_Hand" z limit -70 70 0

	$jointconstrain "ValveBiped.Bip01_L_Hand" x limit -70 70 0
	$jointconstrain "ValveBiped.Bip01_L_Hand" y limit -70 70 0
	$jointconstrain "ValveBiped.Bip01_L_Hand" z limit -70 70 0

	$jointconstrain "NPCMedium-Head" x limit -60 60 0
	$jointconstrain "NPCMedium-Head" y limit -50 50 0
	$jointconstrain "NPCMedium-Head" z limit -50 50 0

	$jointconstrain "NPCMedium-R-Toe0" x limit 0 0 0
	$jointconstrain "NPCMedium-R-Toe0" y limit 0 0 0
	$jointconstrain "NPCMedium-R-Toe0" z limit 0 60 0
}
