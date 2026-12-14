// Created by Crowbar 0.74

$modelname "CWTCSSv2\CWTC_SuperSoldierv2.mdl"

$model "CWTC" "eyeball.smd" {

	eyeball "eye_right" "NPCMedium-Head" -1.280030 -4.700020 69.440034 "eyeball_r" 1 4 "iris_unused" 0.63
	eyeball "eye_left" "NPCMedium-Head" 1.279969 -4.700016 69.440034 "eyeball_l" 1 -4 "iris_unused" 0.63

}
$bodygroup "Body"
{
	studio "CWTC_SS_Body.smd"
	studio "CWTC_SS_Body2.smd"
	studio "CWTC_SS_Body3.smd"
}
$bodygroup "Head"
{
	studio "CWTC_SS_Head.smd"
}
$bodygroup "helmet"
{
	blank
	studio "CWTC_SS_Shtalhelm.smd"
	studio "Helmet_Gasmask.smd"
	studio "Helmet.smd"
}
$bodygroup "MP Armband"
{
	blank
	studio "MP_Armband.smd"
}
$bodygroup "Back Power"
{
	blank
	studio "Back_SS_Power.smd"
}
$bodygroup "Radio"
{
	blank
	studio "Radio.smd"
}
$bodygroup "Badges"
{
	blank
	studio "MP_Badge.smd"
	studio "Gestapo_Badge.smd"
	studio "Army_Badge.smd"
}


$surfaceprop "flesh"

$contents "solid"

$illumposition 0 0.04 37.77

$eyeposition 0 0 70

$mostlyopaque

$cdmaterials "models\CWTCSS\"
$cdmaterials "models\CWTCSS\Shtalhelm\"
$cdmaterials "models\cwtcss\helmet\"
$cdmaterials "models\cwtcss\radio\"

$texturegroup "skinfamilies"
{
	{ "id_2_d_clean_grey" "id_3_d_clean_grey" "Helmet"   }
	{ "id_2_d_clean"      "id_3_d_clean"      "helmet_3" }
}

$attachment "eyes" "NPCMedium-Head" 3.42 3.99 -0.01 rotate 0.11 90 90
$attachment "mouth" "NPCMedium-Head" 0.8 -5.8 -0.15 rotate 0 -80 -90

$cbox 0 0 0 0 0 0

$bbox -11.23 -28.683 -0.146 11.149 28.683 75.686

$definebone "SMDImport" "" 0 0 0 0 0 0 0 0 0 0 0 0
$definebone "NPCMedium-Pelvis" "SMDImport" 0 0 41.475502 -89.999982 -179.999841 0 0 0 0 0 0 0
$definebone "NPCMedium-Spine" "NPCMedium-Pelvis" 2.466885 0.601018 -0.000001 0 2.729113 -0.000229 0 0 0 0 0 0
$definebone "NPCMedium-Spine1" "NPCMedium-Spine" 4.630711 -0.003673 0.000001 0 -4.960153 0 0 0 0 0 0 0
$definebone "NPCMedium-Spine2" "NPCMedium-Spine1" 4.630619 -0.003659 0.000001 0 -6.990143 0 0 0 0 0 0 0
$definebone "NPCMedium-Spine3" "NPCMedium-Spine2" 4.630863 -0.003798 0 0 -3.19911 0 0 0 0 0 0 0
$definebone "NPCMedium-Neck" "NPCMedium-Spine3" 4.838932 0.655397 0.000002 -0.000115 39.656877 -0.000057 0 0 0 0 0 0
$definebone "NPCMedium-Head" "NPCMedium-Neck" 3.79784 -0.021427 0.000003 0.000057 -27.23658 0.110294 0 0 0 0 0 0
$definebone "NPCMedium-R-Clavicle" "NPCMedium-Spine3" 2.098976 0.987411 -0.95496 78.547189 -70.058698 109.619605 0 0 0 0 0 0
$definebone "NPCMedium-R-UpperArm" "NPCMedium-R-Clavicle" 6.928712 -0.000002 -0.000031 -42.889282 -2.944895 -16.044937 0 0 0 0 0 0
$definebone "NPCMedium-R-Forearm" "NPCMedium-R-UpperArm" 11.45211 -0.000003 0.000061 -0.000009 -29.717538 -0.000009 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Hand" "NPCMedium-R-Forearm" 10.261665 0.000031 0.000072 -19.402874 4.643998 97.624269 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger0" "ValveBiped.Bip01_R_Hand" 2.020908 0.079826 1.467713 -14.068848 19.718249 -65.394198 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger01" "ValveBiped.Bip01_R_Finger0" 2.079281 -0.000011 -0.000002 -0.000014 10.313826 -6.740607 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger02" "ValveBiped.Bip01_R_Finger01" 1.37537 -0.000008 -0.000011 0.00004 9.814836 -6.740617 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger1" "ValveBiped.Bip01_R_Hand" 5.509418 -0.279335 0.950042 10.254047 16.388218 -13.928944 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger11" "ValveBiped.Bip01_R_Finger1" 1.846577 0.000019 -0.000001 -0.000017 15.956606 -0.000027 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger12" "ValveBiped.Bip01_R_Finger11" 1.068317 0.000002 -0.000004 -0.00002 3.251784 0.000084 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger2" "ValveBiped.Bip01_R_Hand" 5.382811 -0.328388 -0.066424 13.74359 14.472814 1.485111 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger21" "ValveBiped.Bip01_R_Finger2" 1.687067 -0.000004 -0.000005 -0.000011 10.817582 0.000062 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger22" "ValveBiped.Bip01_R_Finger21" 1.35191 0 -0.000004 -0.000014 5.178816 0.000118 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger3" "ValveBiped.Bip01_R_Hand" 4.954178 -0.273151 -1.020403 14.264749 18.930211 14.006829 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger31" "ValveBiped.Bip01_R_Finger3" 1.788845 0.000008 -0.000001 -0.000006 12.782139 0.000161 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger32" "ValveBiped.Bip01_R_Finger31" 1.268604 0.000006 -0.000007 -0.000004 3.775477 -0.000068 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger4" "ValveBiped.Bip01_R_Hand" 4.583763 0.187862 -1.809859 18.883643 23.54211 22.308002 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger41" "ValveBiped.Bip01_R_Finger4" 1.398724 0.000013 -0.000009 0.000001 8.050548 -0.000062 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger42" "ValveBiped.Bip01_R_Finger41" 0.859013 -0.000011 -0.000004 0.000002 2.152404 0.000052 0 0 0 0 0 0
$definebone "NPCMedium-R-ForeTwist1" "NPCMedium-R-Forearm" 5.130854 0.000019 0.000038 -0.000068 0.000005 4.830198 0 0 0 0 0 0
$definebone "NPCMedium-R-ForeTwist" "NPCMedium-R-Forearm" 0.000027 0.000007 -0.000008 -0.000068 0.000005 2.415123 0 0 0 0 0 0
$definebone "NPCMedium-RUpArmTwist" "NPCMedium-R-UpperArm" 0.000034 0.000002 -0.000015 -0.00006 -0.000006 -4.242587 0 0 0 0 0 0
$definebone "NPCMedium-RUpArmTwist1" "NPCMedium-R-UpperArm" 5.726097 0.000003 0.000031 -0.00006 -0.000006 -2.109523 0 0 0 0 0 0
$definebone "NPCMedium-L-Clavicle" "NPCMedium-Spine3" 2.098942 0.98741 0.954966 -78.546895 -70.059217 -109.618935 0 0 0 0 0 0
$definebone "NPCMedium-L-UpperArm" "NPCMedium-L-Clavicle" 6.928766 -0.00001 0.000057 42.889377 -2.944825 16.044992 0 0 0 0 0 0
$definebone "NPCMedium-L-Forearm" "NPCMedium-L-UpperArm" 11.45207 -0.000005 -0.000034 0.000003 -29.717542 -0.000003 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Hand" "NPCMedium-L-Forearm" 10.261599 0.000003 -0.000015 19.402756 4.643995 -97.624222 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger0" "ValveBiped.Bip01_L_Hand" 2.020884 0.079819 -1.467711 14.068871 19.718217 65.394198 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger01" "ValveBiped.Bip01_L_Finger0" 2.079254 0.000004 0.000013 -0.000014 10.313801 6.740588 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger02" "ValveBiped.Bip01_L_Finger01" 1.375378 -0.000006 -0.000002 -0.000019 9.814805 6.74064 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger1" "ValveBiped.Bip01_L_Hand" 5.509396 -0.279305 -0.950046 -10.254059 16.388248 13.928946 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger11" "ValveBiped.Bip01_L_Finger1" 1.846584 0.000011 0.000003 -0.000015 15.956574 0.000067 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger12" "ValveBiped.Bip01_L_Finger11" 1.068283 0.000013 0.000002 -0.000015 3.251753 -0.00005 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger2" "ValveBiped.Bip01_L_Hand" 5.382792 -0.328369 0.066428 -13.743551 14.472852 -1.485113 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger21" "ValveBiped.Bip01_L_Finger2" 1.687054 -0.000004 0.000001 -0.000006 10.817596 -0.000009 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger22" "ValveBiped.Bip01_L_Finger21" 1.351906 0.000011 0 -0.000005 5.178773 -0.000121 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger3" "ValveBiped.Bip01_L_Hand" 4.954157 -0.273148 1.020395 -14.264767 18.93017 -14.006823 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger31" "ValveBiped.Bip01_L_Finger3" 1.788872 -0.000008 0.000009 -0.000005 12.782156 -0.000129 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger32" "ValveBiped.Bip01_L_Finger31" 1.268593 -0.00001 0.000011 -0.000001 3.775429 0.0001 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger4" "ValveBiped.Bip01_L_Hand" 4.583727 0.187859 1.809838 -18.88367 23.542134 -22.307953 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger41" "ValveBiped.Bip01_L_Finger4" 1.398716 0.00001 0.000003 0 8.0505 0.000094 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger42" "ValveBiped.Bip01_L_Finger41" 0.859028 -0.000011 0.000003 0.000001 2.152419 -0.000076 0 0 0 0 0 0
$definebone "NPCMedium-L-ForeTwist1" "NPCMedium-L-Forearm" 5.130795 -0.000006 -0.000015 -0.000055 0.000007 -4.830213 0 0 0 0 0 0
$definebone "NPCMedium-L-ForeTwist" "NPCMedium-L-Forearm" -0.000008 -0.00001 -0.000011 -0.000055 0.000007 -2.415079 0 0 0 0 0 0
$definebone "NPCMedium-LUpArmTwist" "NPCMedium-L-UpperArm" -0.000023 -0.000002 -0.000042 -0.000053 0.000001 4.242632 0 0 0 0 0 0
$definebone "NPCMedium-LUpArmTwist1" "NPCMedium-L-UpperArm" 5.726032 -0.000008 -0.000034 -0.000053 0.000001 2.109571 0 0 0 0 0 0
$definebone "NPCMedium-L-Thigh" "NPCMedium-Pelvis" -0.000004 0.000007 3.673373 -5.224612 178.807222 169.28781 0 0 0 0 0 0
$definebone "NPCMedium-L-Calf" "NPCMedium-L-Thigh" 19.387566 -0.000003 -0.000001 0 -13.832803 -0.000003 0 0 0 0 0 0
$definebone "NPCMedium-L-Foot" "NPCMedium-L-Calf" 17.828835 0.000005 -0.000051 -4.909616 11.682896 0.072763 0 0 0 0 0 0
$definebone "NPCMedium-L-Toe0" "NPCMedium-L-Foot" 4.467587 6.196137 0 0.000061 90.000037 0.000001 0 0 0 0 0 0
$definebone "NPCMedium-LCalfTwist1" "NPCMedium-L-Calf" 8.914415 0.000001 -0.000032 0.000053 0.000004 0.712013 0 0 0 0 0 0
$definebone "NPCMedium-LCalfTwist" "NPCMedium-L-Calf" -0.000034 0.000003 -0.00003 0.000053 0.000004 0.355973 0 0 0 0 0 0
$definebone "NPCMedium-LThighTwist" "NPCMedium-L-Thigh" 0.000004 -0.000001 -0.000003 0 0 0.000052 0 0 0 0 0 0
$definebone "NPCMedium-LThighTwist1" "NPCMedium-LThighTwist" 9.69379 -0.000002 0 0 0 -0.000003 0 0 0 0 0 0
$definebone "NPCMedium-R-Thigh" "NPCMedium-Pelvis" 0.000008 -0.000004 -3.673373 5.224775 178.807222 -169.287687 0 0 0 0 0 0
$definebone "NPCMedium-R-Calf" "NPCMedium-R-Thigh" 19.387619 -0.000002 -0.000002 0 -13.832803 0.000003 0 0 0 0 0 0
$definebone "NPCMedium-R-Foot" "NPCMedium-R-Calf" 17.828896 -0.000009 -0.000051 4.90979 11.68284 -0.072761 0 0 0 0 0 0
$definebone "NPCMedium-R-Toe0" "NPCMedium-R-Foot" 4.467599 6.196127 0 -0.000061 90.000037 -0.000002 0 0 0 0 0 0
$definebone "NPCMedium-RCalfTwist1" "NPCMedium-R-Calf" 8.914451 -0.000004 -0.000032 0.000057 -0.000001 -0.712071 0 0 0 0 0 0
$definebone "NPCMedium-RCalfTwist" "NPCMedium-R-Calf" 0.000011 -0.000004 -0.000022 0.000057 -0.000001 -0.35603 0 0 0 0 0 0
$definebone "NPCMedium-RThighTwist1" "NPCMedium-R-Thigh" 9.693829 0.000005 -0.000024 0.000114 0 0.000001 0 0 0 0 0 0
$definebone "NPCMedium-RThighTwist" "NPCMedium-R-Thigh" 0.000011 0.000001 -0.000002 0.000114 0 0.000001 0 0 0 0 0 0
$definebone "LeftBrow_Out" "NPCMedium-Head" 3.902328 3.186529 2.367646 -42.362527 89.983938 87.987009 0 0 0 0 0 0
$definebone "Left_Nostral" "NPCMedium-Head" 2.252319 4.350894 0.546854 0 89.973399 90.017515 0 0 0 0 0 0
$definebone "Jaw_End" "NPCMedium-Head" -0.875473 4.172112 0.00064 0 89.972012 90.017515 0 0 0 0 0 0
$definebone "RightCheek" "NPCMedium-Head" 1.097191 3.660039 -1.776206 25.657551 89.999982 117.6814 0 0 0 0 0 0
$definebone "Jaw" "NPCMedium-Head" 2.263123 1.680519 -0.000683 0 89.973399 90.017631 0 0 0 0 0 0


$ikchain "rhand" "ValveBiped.Bip01_R_Hand" knee 0 0 0
$ikchain "lhand" "ValveBiped.Bip01_L_Hand" knee 0 0 0
$ikchain "rfoot" "NPCMedium-R-Foot" knee 0 0 0
$ikchain "lfoot" "NPCMedium-L-Foot" knee 0 0 0

$sequence "ragdoll" {
	"CWTC_SuperSoldierv2_anims\ragdoll.smd"
	activity "ACT_DIERAGDOLL" 1
	fadein 0.2
	fadeout 0.2
	fps 30
	ikrule "rhand" release contact 0 fakeorigin 0 0 0 fakerotate 0 0 0 floor 0 height 0 radius 0 range 0 0 1 1 target 0
	ikrule "lhand" release contact 0 fakeorigin 0 0 0 fakerotate 0 0 0 floor 0 height 0 radius 0 range 0 0 1 1 target 1
	ikrule "rfoot" release contact 0 fakeorigin 0 0 0 fakerotate 0 0 0 floor 0 height 0 radius 0 range 0 0 1 1 target 2
	ikrule "lfoot" release contact 0 fakeorigin 0 0 0 fakerotate 0 0 0 floor 0 height 0 radius 0 range 0 0 1 1 target 3
}

$collisionjoints "CWTC_SuperSoldierv2_physics.smd"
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
