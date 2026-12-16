// Created by Crowbar 0.74

$modelname "lt_c\sci_fi\humans\female_Fang.mdl"

$model "fang_scifi" "fang_head.smd" {

	eyeball "eye_right" "ValveBiped.Bip01_Head1" -1.230000 -3.126000 64.411016 "fang_eyeball_r" 1 4 "iris_unused" 0.6
	eyeball "eye_left" "ValveBiped.Bip01_Head1" 1.230000 -3.126000 64.411016 "fang_eyeball_l" 1 -4 "iris_unused" 0.6


	flexfile "female_fang_01.vta" 
	{
		defaultflex frame 0
		flex "mouth_open" frame 1
		flex "mouth_open2" frame 2
		flex "jaw_clench" frame 3
		flex "lip_corner_r_up" frame 4
		flex "lip_corner_l_up" frame 5
		flex "lip_corner_r_down" frame 6
		flex "lip_corner_l_down" frame 7
		flex "lip_top_up" frame 8
		flex "lip_top_down" frame 9
		flex "lip_btm_up" frame 10
		flex "lip_btm_down" frame 11
		flex "lip_btm_roll" frame 12
		flex "lip_top_r_up" frame 13
		flex "lip_top_l_up" frame 14
		flex "lip_btm_r_down" frame 15
		flex "lip_btm_l_down" frame 16
		flex "pucker" frame 17
		flex "mouth_r_stretch" frame 18
		flex "mouth_l_stretch" frame 19
		flex "cheek_r_puff" frame 20
		flex "cheek_l_puff" frame 21
		flex "cheek_r_raise" frame 22
		flex "cheek_l_raise" frame 23
		flex "brow_r_down" frame 24
		flex "brow_l_down" frame 25
		flex "brow_r_up" frame 26
		flex "brow_l_up" frame 27
		flex "brow_r_inner_down" frame 28
		flex "brow_l_inner_down" frame 29
		flex "brow_r_inner_up" frame 30
		flex "brow_l_inner_up" frame 31
		flex "eyelid_r_upper_down" frame 32
		flex "eyelid_l_upper_down" frame 33
		flex "eyelid_r_upper_up" frame 34
		flex "eyelid_l_upper_up" frame 35
		flex "eyelid_r_lower_up" frame 36
		flex "eyelid_l_lower_up" frame 37
		flex "eyelid_r_lower_down" frame 38
		flex "eyelid_l_lower_down" frame 39
		flex "tongue_out" frame 40
		flex "nose_wrinkle" frame 41
	}

	flexcontroller eyes range -65 65 "eyes_updown"
	flexcontroller eyes range -65 65 "eyes_rightleft"
	flexcontroller Blank range 0 1 "Blank"
	flexcontroller mouth_open range 0 1 "mouth_open"
	flexcontroller mouth_open2 range 0 1 "mouth_open2"
	flexcontroller jaw_clench range 0 1 "jaw_clench"
	flexcontroller lip_corner_r_up range 0 1 "lip_corner_r_up"
	flexcontroller lip_corner_l_up range 0 1 "lip_corner_l_up"
	flexcontroller lip_corner_r_down range 0 1 "lip_corner_r_down"
	flexcontroller lip_corner_l_down range 0 1 "lip_corner_l_down"
	flexcontroller lip_top_up range 0 1 "lip_top_up"
	flexcontroller lip_top_down range 0 1 "lip_top_down"
	flexcontroller lip_btm_up range 0 1 "lip_btm_up"
	flexcontroller lip_btm_down range 0 1 "lip_btm_down"
	flexcontroller lip_btm_roll range 0 1 "lip_btm_roll"
	flexcontroller lip_top_r_up range 0 1 "lip_top_r_up"
	flexcontroller lip_top_l_up range 0 1 "lip_top_l_up"
	flexcontroller lip_btm_r_down range 0 1 "lip_btm_r_down"
	flexcontroller lip_btm_l_down range 0 1 "lip_btm_l_down"
	flexcontroller pucker range 0 1 "pucker"
	flexcontroller mouth_r_stretch range 0 1 "mouth_r_stretch"
	flexcontroller mouth_l_stretch range 0 1 "mouth_l_stretch"
	flexcontroller cheek_r_puff range 0 1 "cheek_r_puff"
	flexcontroller cheek_l_puff range 0 1 "cheek_l_puff"
	flexcontroller cheek_r_raise range 0 1 "cheek_r_raise"
	flexcontroller cheek_l_raise range 0 1 "cheek_l_raise"
	flexcontroller brow_r_down range 0 1 "brow_r_down"
	flexcontroller brow_l_down range 0 1 "brow_l_down"
	flexcontroller brow_r_up range 0 1 "brow_r_up"
	flexcontroller brow_l_up range 0 1 "brow_l_up"
	flexcontroller brow_r_inner_down range 0 1 "brow_r_inner_down"
	flexcontroller brow_l_inner_down range 0 1 "brow_l_inner_down"
	flexcontroller brow_r_inner_up range 0 1 "brow_r_inner_up"
	flexcontroller brow_l_inner_up range 0 1 "brow_l_inner_up"
	flexcontroller eyelid_r_upper_down range 0 1 "eyelid_r_upper_down"
	flexcontroller eyelid_l_upper_down range 0 1 "eyelid_l_upper_down"
	flexcontroller eyelid_r_upper_up range 0 1 "eyelid_r_upper_up"
	flexcontroller eyelid_l_upper_up range 0 1 "eyelid_l_upper_up"
	flexcontroller eyelid_r_lower_up range 0 1 "eyelid_r_lower_up"
	flexcontroller eyelid_l_lower_up range 0 1 "eyelid_l_lower_up"
	flexcontroller eyelid_r_lower_down range 0 1 "eyelid_r_lower_down"
	flexcontroller eyelid_l_lower_down range 0 1 "eyelid_l_lower_down"
	flexcontroller tongue_out range 0 1 "tongue_out"
	flexcontroller nose_wrinkle range 0 1 "nose_wrinkle"
	flexcontroller Blank range 0 1 "Blank2"

	localvar blank
	%blank = Blank
	%mouth_open = mouth_open
	%mouth_open2 = mouth_open2
	%jaw_clench = jaw_clench
	%lip_corner_r_up = lip_corner_r_up
	%lip_corner_l_up = lip_corner_l_up
	%lip_corner_r_down = lip_corner_r_down
	%lip_corner_l_down = lip_corner_l_down
	%lip_top_up = lip_top_up
	%lip_top_down = lip_top_down
	%lip_btm_up = lip_btm_up
	%lip_btm_down = lip_btm_down
	%lip_btm_roll = lip_btm_roll
	%lip_top_r_up = lip_top_r_up
	%lip_top_l_up = lip_top_l_up
	%lip_btm_r_down = lip_btm_r_down
	%lip_btm_l_down = lip_btm_l_down
	%pucker = pucker
	%mouth_r_stretch = mouth_r_stretch
	%mouth_l_stretch = mouth_l_stretch
	%cheek_r_puff = cheek_r_puff
	%cheek_l_puff = cheek_l_puff
	%cheek_r_raise = cheek_r_raise
	%cheek_l_raise = cheek_l_raise
	%brow_r_down = brow_r_down
	%brow_l_down = brow_l_down
	%brow_r_up = brow_r_up
	%brow_l_up = brow_l_up
	%brow_r_inner_down = brow_r_inner_down
	%brow_l_inner_down = brow_l_inner_down
	%brow_r_inner_up = brow_r_inner_up
	%brow_l_inner_up = brow_l_inner_up
	%eyelid_r_upper_down = eyelid_r_upper_down
	%eyelid_l_upper_down = eyelid_l_upper_down
	%eyelid_r_upper_up = eyelid_r_upper_up
	%eyelid_l_upper_up = eyelid_l_upper_up
	%eyelid_r_lower_up = eyelid_r_lower_up
	%eyelid_l_lower_up = eyelid_l_lower_up
	%eyelid_r_lower_down = eyelid_r_lower_down
	%eyelid_l_lower_down = eyelid_l_lower_down
	%tongue_out = tongue_out
	%nose_wrinkle = nose_wrinkle
}
$bodygroup "Hair"
{
	studio "fang_hair.smd"
	studio "fang_beret.smd"
	studio "fang_beret_badge.smd"
}
$bodygroup "Headset"
{
	studio "blank.smd"
	studio "fang_headset_in.smd"
	studio "fang_headset_out.smd"
	studio "fang_headset_on.smd"
	studio "fang_headset_holo.smd"
}
$bodygroup "Pants"
{
	studio "f_skirt_pumps.smd"
	studio "f_skirt_boots.smd"
	studio "f_pants_in_boots.smd"
	studio "f_pants.smd"
}
$bodygroup "Epaulettes"
{
	studio "f_epaulette_1.smd"
	studio "f_epaulette_2.smd"
	studio "f_epaulette_0.smd"
	studio "blank_2.smd"
}
$bodygroup "Ribbons"
{
	studio "f_ribbons.smd"
	studio "f_ribbons_big.smd"
	studio "blank_3.smd"
}
$bodygroup "Collar"
{
	studio "f_collar_badges.smd"
	studio "blank_4.smd"
}
$bodygroup "hands"
{
	studio "f_hands_fang.smd"
	studio "f_hands_gloves.smd"
}
$bodygroup "Tunic"
{
	studio "f_tunic.smd"
}


$surfaceprop "flesh"

$contents "solid"

$illumposition 1.165 0 34.294

$eyeposition 0 0 70

$mostlyopaque

$cdmaterials "models\lt_c\sci_fi\humans\female\"
$cdmaterials "models\lt_c\sci_fi\humans\fang\"
$cdmaterials "models\lt_c\sci_fi\humans\shared\"

$texturegroup "skinfamilies"
{
	{ "beret"   "headset_hologram"     "eve_skirt"   "pants"   "female_gloves"       "female_tunic"   }
	{ "beret"   "headset_hologram_blr" "eve_skirt_2" "pants_2" "female_gloves"       "female_tunic_2" }
	{ "beret_3" "headset_hologram"     "eve_skirt_3" "pants_3" "female_gloves_white" "female_tunic_3" }
}

$attachment "eyes" "ValveBiped.Bip01_Head1" 5 -3 0 rotate 0 -90 0
$attachment "forward" "ValveBiped.Bip01_Head1" 1.5 5 0 rotate 0 110 -180
$attachment "eyes" "ValveBiped.Bip01_Head1" 2.66 -4.29 0.04 rotate 0 -80.1 -90
$attachment "mouth" "ValveBiped.Bip01_Head1" 0.1 -5.7 0 rotate 0 -80 -90
$attachment "chest" "ValveBiped.Bip01_Spine2" 4 4 0 rotate 0 95 90
$attachment "forward" "ValveBiped.forward" 0 0 0 rotate 0 0 0
$attachment "anim_attachment_RH" "ValveBiped.Anim_Attachment_RH" 0 0 0 rotate -90 -90 0
$attachment "anim_attachment_LH" "ValveBiped.Anim_Attachment_LH" 0 0 0 rotate -90 -90 0

$cbox 0 0 0 0 0 0

$bbox -6.13 -23.341 -1.315 10.622 23.964 71.098

$hboxset "default"
$hbox 1 "ValveBiped.Bip01_Head1" -2.25 -5 -3.15 7.25 5 3.35
$hbox 4 "ValveBiped.Bip01_L_UpperArm" -0.81 -2.25 -3.05 11.19 2.75 1.2
$hbox 4 "ValveBiped.Bip01_L_Forearm" -1.25 -1.88 -2 11.75 1.62 1
$hbox 4 "ValveBiped.Bip01_L_Hand" 0 -1.07 -1.5 6 0.68 3
$hbox 5 "ValveBiped.Bip01_R_UpperArm" -1.5 -2.25 -1.25 11.5 2.75 2.75
$hbox 5 "ValveBiped.Bip01_R_Forearm" -0.82 -1.9 -1.15 11.18 1.6 1.85
$hbox 5 "ValveBiped.Bip01_R_Hand" -0.5 -1.13 -3.25 5.5 0.63 1.75
$hbox 6 "ValveBiped.Bip01_L_Thigh" 0.5 -3.5 -3.25 17.5 4.5 3.25
$hbox 6 "ValveBiped.Bip01_L_Calf" 0.74 -2.35 -2.15 17.74 3.65 2.35
$hbox 6 "ValveBiped.Bip01_L_Foot" -2 -1.8 -1.45 6 3.2 2.05
$hbox 6 "ValveBiped.Bip01_L_Toe0" -0.17 -1.5 -1.3 2.57 0.3 1.7
$hbox 7 "ValveBiped.Bip01_R_Thigh" 0.5 -3.5 -3 17.5 4.5 3
$hbox 7 "ValveBiped.Bip01_R_Calf" 0.74 -2.35 -2.35 17.74 3.65 2.15
$hbox 7 "ValveBiped.Bip01_R_Foot" -2 -1.75 -2.15 6 3.25 1.35
$hbox 7 "ValveBiped.Bip01_R_Toe0" 0 -1.38 -1.63 2.74 0.38 1.63
$hbox 3 "ValveBiped.Bip01_Pelvis" -5.25 -3.88 -6.25 5.75 4.12 3.75
$hbox 3 "ValveBiped.Bip01_Spine1" -4.5 -2 -4.98 3.5 6 4.97
$hbox 2 "ValveBiped.Bip01_Spine2" -0.5 -2.5 -6 10.5 7.5 6
$skipboneinbbox

$definebone "ValveBiped.Bip01_Pelvis" "" -0.000005 -0.78846 37.913784 0 0 89.999982 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_Spine" "ValveBiped.Bip01_Pelvis" 0.000005 4.212784 -1.689857 -1.602964 89.999982 89.999982 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_Spine1" "ValveBiped.Bip01_Spine" 3.837395 0 0 0 -6.452307 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_Spine2" "ValveBiped.Bip01_Spine1" 3.61787 0 0 0 -0.723932 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_Spine4" "ValveBiped.Bip01_Spine2" 7.539783 0.000001 0 0 8.927427 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_Neck1" "ValveBiped.Bip01_Spine4" 3.178295 0 0 0 12.841531 179.999855 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_Head1" "ValveBiped.Bip01_Neck1" 2.970276 -0.000004 0 0 6.295659 0 0 0 0 0 0 0
$definebone "ValveBiped.forward" "ValveBiped.Bip01_Head1" 0 0 0 0 -75.999986 -89.999982 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Clavicle" "ValveBiped.Bip01_Spine4" 2.023708 0.907461 0.852579 -76.440287 166.164378 93.870862 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_UpperArm" "ValveBiped.Bip01_L_Clavicle" 4.983666 -0.000004 0 13.809086 -43.17936 -87.04598 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Forearm" "ValveBiped.Bip01_L_UpperArm" 11.123066 0 -0.000004 0 -11.662214 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Hand" "ValveBiped.Bip01_L_Forearm" 11.208294 -0.000001 -0.000011 -2.211903 2.080007 86.253992 0 0 0 0 0 0
$definebone "ValveBiped.Anim_Attachment_LH" "ValveBiped.Bip01_L_Hand" 2.676094 -1.712448 0 0.000036 90.000016 90.000016 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Clavicle" "ValveBiped.Bip01_Spine4" 2.023705 0.907464 -0.852528 76.440513 166.163818 -97.982465 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_UpperArm" "ValveBiped.Bip01_R_Clavicle" 4.983665 0 0 -10.977412 -43.834945 90.098528 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Forearm" "ValveBiped.Bip01_R_UpperArm" 11.123055 -0.000001 0.000011 -0.000007 -11.660151 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Hand" "ValveBiped.Bip01_R_Forearm" 11.208302 -0.000001 0.000011 2.211436 2.080008 -85.770066 0 0 0 0 0 0
$definebone "ValveBiped.Anim_Attachment_RH" "ValveBiped.Bip01_R_Hand" 2.676086 -1.712448 0 0 -89.999975 -89.999982 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Thigh" "ValveBiped.Bip01_Pelvis" 3.984014 -0.000004 -0.000003 2.966031 -92.308197 -89.999982 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Calf" "ValveBiped.Bip01_L_Thigh" 15.940018 0 0 0 2.959556 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Foot" "ValveBiped.Bip01_L_Calf" 17.709568 -0.000002 0 -13.371116 -66.978993 -4.207688 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Thigh" "ValveBiped.Bip01_Pelvis" -3.984013 0.000008 0.000007 2.966031 -87.691938 -89.999982 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Calf" "ValveBiped.Bip01_R_Thigh" 15.940014 0 -0.000001 0 2.959557 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Foot" "ValveBiped.Bip01_R_Calf" 17.709558 0 0 12.672166 -67.209437 4.392066 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Toe0" "ValveBiped.Bip01_L_Foot" 6.203997 0.000003 0 0.053512 -28.677396 -0.63862 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Toe0" "ValveBiped.Bip01_R_Foot" 6.203995 0 0 -0.354373 -28.587328 -4.506313 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Trapezius" "ValveBiped.Bip01_L_Clavicle" 4.271699 0 0 0 -0.000002 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Trapezius" "ValveBiped.Bip01_R_Clavicle" 4.271696 -0.000004 0 0 -0.000003 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger4" "ValveBiped.Bip01_L_Hand" 3.549252 0.198822 -1.489469 21.265154 0.597192 -12.141548 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger41" "ValveBiped.Bip01_L_Finger4" 1.219004 -0.000015 0.000001 5.585304 -21.005729 -0.264245 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger42" "ValveBiped.Bip01_L_Finger41" 0.68 0.000004 0 4.98347 -9.905303 0.651109 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger3" "ValveBiped.Bip01_L_Hand" 3.698021 0.267551 -0.728979 14.909618 -7.17607 -4.669951 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger31" "ValveBiped.Bip01_L_Finger3" 1.749004 -0.000004 0.000001 1.552367 -10.89554 0.012203 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger32" "ValveBiped.Bip01_L_Finger31" 0.959997 -0.000004 0 2.257564 -13.628773 0.133213 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger2" "ValveBiped.Bip01_L_Hand" 3.768509 0.15255 0.071385 1.624104 -0.196866 5.042315 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger21" "ValveBiped.Bip01_L_Finger2" 2.038006 0 0 -0.250155 -32.972567 0.086747 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger22" "ValveBiped.Bip01_L_Finger21" 1.066994 0.000002 0 -0.324983 -5.671932 -0.071332 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger1" "ValveBiped.Bip01_L_Hand" 3.783924 -0.017265 0.794556 -12.383854 3.590785 16.236422 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger11" "ValveBiped.Bip01_L_Finger1" 1.629003 -0.000008 0.000002 -3.819797 -26.858717 1.078938 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger12" "ValveBiped.Bip01_L_Finger11" 0.955997 0 -0.000001 -3.994664 -9.741883 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger0" "ValveBiped.Bip01_L_Hand" 1.25897 -0.297989 1.252591 -30.375128 -37.494586 -73.854719 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger01" "ValveBiped.Bip01_L_Finger0" 1.393003 0.000004 -0.000006 0.115965 -2.497468 0.000001 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger02" "ValveBiped.Bip01_L_Finger01" 1.099998 -0.000002 0 0.752236 -16.433288 0.000001 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Wrist" "ValveBiped.Bip01_L_Forearm" 11.208302 -0.000001 -0.000011 0 -0.000001 -3.296971 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger4" "ValveBiped.Bip01_R_Hand" 3.549278 0.211403 1.487673 -21.265155 0.59713 12.141549 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger41" "ValveBiped.Bip01_R_Finger4" 1.218993 0 0.000002 -5.585307 -21.005728 0.264254 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger42" "ValveBiped.Bip01_R_Finger41" 0.679996 0.000004 0 -4.98347 -9.9053 -0.651106 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger3" "ValveBiped.Bip01_R_Hand" 3.698027 0.273712 0.726626 -14.90962 -7.176076 4.66995 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger31" "ValveBiped.Bip01_R_Finger3" 1.749006 0.000008 0 -1.552369 -10.895543 -0.012203 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger32" "ValveBiped.Bip01_R_Finger31" 0.960005 -0.000004 0.000001 -2.257566 -13.628779 -0.133213 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger2" "ValveBiped.Bip01_R_Hand" 3.768499 0.151947 -0.07274 -1.624105 -0.196932 -5.042315 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger21" "ValveBiped.Bip01_R_Finger2" 2.037994 -0.000011 0 0.250155 -32.972571 -0.086747 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger22" "ValveBiped.Bip01_R_Finger21" 1.067001 -0.000002 0 0.324983 -5.671874 0.071332 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger1" "ValveBiped.Bip01_R_Hand" 3.783905 -0.023949 -0.794451 12.383854 3.590717 -16.236422 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger11" "ValveBiped.Bip01_R_Finger1" 1.629003 0 0 3.819797 -26.858717 -1.078939 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger12" "ValveBiped.Bip01_R_Finger11" 0.955999 -0.000004 -0.000002 3.994662 -9.741886 -0.000002 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger0" "ValveBiped.Bip01_R_Hand" 1.258945 -0.308552 -1.250053 30.375125 -37.494583 73.854719 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger01" "ValveBiped.Bip01_R_Finger0" 1.393002 0.000006 -0.000004 -0.115967 -2.497463 0.000001 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger02" "ValveBiped.Bip01_R_Finger01" 1.1 -0.000006 0.000002 -0.752235 -16.433283 0.000001 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Wrist" "ValveBiped.Bip01_R_Forearm" 11.208307 -0.000001 0.000011 -0.000065 0 3.734023 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Ulna" "ValveBiped.Bip01_L_Forearm" 5.604153 0 -0.000008 0 -0.000001 -1.769064 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Shoulder" "ValveBiped.Bip01_L_UpperArm" 1.5 0 0 -0.000002 -0.000002 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Elbow" "ValveBiped.Bip01_L_UpperArm" 11.123058 0 -0.000015 0 -5.73422 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Ulna" "ValveBiped.Bip01_R_Forearm" 5.604155 -0.000001 0 -0.000065 0 2.001341 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Elbow" "ValveBiped.Bip01_R_UpperArm" 11.123062 0.000001 0.000015 -0.000007 -5.733189 -0.000001 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Shoulder" "ValveBiped.Bip01_R_UpperArm" 1.500004 -0.000001 0.000008 -0.000009 -0.000003 -0.000002 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Latt" "ValveBiped.Bip01_Spine2" 2.132019 1.532022 5 0 0 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Latt" "ValveBiped.Bip01_Spine2" 2.132011 1.532021 -5 0 0 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Pectoral" "ValveBiped.Bip01_Spine2" 1.999996 4.938042 -2.578 0 0 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Pectoral" "ValveBiped.Bip01_Spine2" 1.999985 4.938046 2.578 0 0 0 0 0 0 0 0 0


$ikchain "rhand" "ValveBiped.Bip01_R_Hand" knee 0.707 0.707 0
$ikchain "lhand" "ValveBiped.Bip01_L_Hand" knee 0.707 0.707 0
$ikchain "rfoot" "ValveBiped.Bip01_R_Foot" knee 0.707 -0.707 0
$ikchain "lfoot" "ValveBiped.Bip01_L_Foot" knee 0.707 -0.707 0

$sequence "ragdoll" {
	"female_fang_anims\ragdoll.smd"
	activity "ACT_DIERAGDOLL" 1
	fadein 0.2
	fadeout 0.2
	fps 30
	ikrule "rhand" release contact 0 fakeorigin 0 0 0 fakerotate 0 0 0 floor 0 height 0 radius 0 range 0 0 0 0 target 0
	ikrule "lhand" release contact 0 fakeorigin 0 0 0 fakerotate 0 0 0 floor 0 height 0 radius 0 range 0 0 0 0 target 1
	ikrule "rfoot" release contact 0 fakeorigin 0 0 0 fakerotate 0 0 0 floor 0 height 0 radius 0 range 0 0 0 0 target 2
	ikrule "lfoot" release contact 0 fakeorigin 0 0 0 fakerotate 0 0 0 floor 0 height 0 radius 0 range 0 0 0 0 target 3
}

$includemodel "humans/female_shared.mdl"
$includemodel "humans/female_ss.mdl"
$includemodel "humans/female_gestures.mdl"
$includemodel "humans/female_postures.mdl"
$includemodel "f_anm.mdl"
$includemodel "f_shd.mdl"
$includemodel "f_gst.mdl"
$includemodel "f_pst.mdl"

$collisionjoints "female_fang_physics.smd"
{
	$mass 90
	$inertia 10
	$damping 0.01
	$rotdamping 1.5
	$rootbone "valvebiped.bip01_pelvis"


	$jointconstrain "ValveBiped.Bip01_L_Thigh" x limit -40 40 0
	$jointconstrain "ValveBiped.Bip01_L_Thigh" y limit -55 90 0
	$jointconstrain "ValveBiped.Bip01_L_Thigh" z limit -110 120 0

	$jointconstrain "ValveBiped.Bip01_L_Calf" x limit -30 30 0
	$jointconstrain "ValveBiped.Bip01_L_Calf" y limit -12 12 0
	$jointconstrain "ValveBiped.Bip01_L_Calf" z limit -12 145 0

	$jointconstrain "ValveBiped.Bip01_L_Foot" x limit -40 40 0
	$jointconstrain "ValveBiped.Bip01_L_Foot" y limit -40 40 0
	$jointconstrain "ValveBiped.Bip01_L_Foot" z limit -55 35 0

	$jointconstrain "ValveBiped.Bip01_R_Thigh" x limit -40 40 0
	$jointconstrain "ValveBiped.Bip01_R_Thigh" y limit -90 55 0
	$jointconstrain "ValveBiped.Bip01_R_Thigh" z limit -110 125 0

	$jointconstrain "ValveBiped.Bip01_R_Calf" x limit -30 30 0
	$jointconstrain "ValveBiped.Bip01_R_Calf" y limit -12 12 0
	$jointconstrain "ValveBiped.Bip01_R_Calf" z limit -12 145 0

	$jointconstrain "ValveBiped.Bip01_R_Foot" x limit -40 40 0
	$jointconstrain "ValveBiped.Bip01_R_Foot" y limit -40 40 0
	$jointconstrain "ValveBiped.Bip01_R_Foot" z limit -55 35 0

	$jointconstrain "ValveBiped.Bip01_R_Toe0" x limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_R_Toe0" y limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_R_Toe0" z limit -46 46 0

	$jointconstrain "ValveBiped.Bip01_Spine2" x limit -70 70 0
	$jointconstrain "ValveBiped.Bip01_Spine2" y limit -25 25 0
	$jointconstrain "ValveBiped.Bip01_Spine2" z limit -65 95 0

	$jointconstrain "ValveBiped.Bip01_L_Clavicle" x limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_L_Clavicle" y limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_L_Clavicle" z limit 0 0 0

	$jointconstrain "ValveBiped.Bip01_L_UpperArm" x limit -40 40 0
	$jointconstrain "ValveBiped.Bip01_L_UpperArm" y limit -115 150 0
	$jointconstrain "ValveBiped.Bip01_L_UpperArm" z limit -135 135 0

	$jointconstrain "ValveBiped.Bip01_L_Forearm" x limit -30 30 0
	$jointconstrain "ValveBiped.Bip01_L_Forearm" y limit -60 60 0
	$jointconstrain "ValveBiped.Bip01_L_Forearm" z limit -140 30 0

	$jointconstrain "ValveBiped.Bip01_R_Clavicle" x limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_R_Clavicle" y limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_R_Clavicle" z limit 0 0 0

	$jointconstrain "ValveBiped.Bip01_R_UpperArm" x limit -40 40 0
	$jointconstrain "ValveBiped.Bip01_R_UpperArm" y limit -150 115 0
	$jointconstrain "ValveBiped.Bip01_R_UpperArm" z limit -135 135 0

	$jointconstrain "ValveBiped.Bip01_R_Forearm" x limit -30 30 0
	$jointconstrain "ValveBiped.Bip01_R_Forearm" y limit -60 60 0
	$jointconstrain "ValveBiped.Bip01_R_Forearm" z limit -140 30 0

	$jointconstrain "ValveBiped.Bip01_R_Hand" x limit -60 60 0
	$jointconstrain "ValveBiped.Bip01_R_Hand" y limit -60 60 0
	$jointconstrain "ValveBiped.Bip01_R_Hand" z limit -70 70 0

	$jointconstrain "ValveBiped.Bip01_L_Hand" x limit -60 60 0
	$jointconstrain "ValveBiped.Bip01_L_Hand" y limit -60 60 0
	$jointconstrain "ValveBiped.Bip01_L_Hand" z limit -70 70 0

	$jointconstrain "ValveBiped.Bip01_Head1" x limit -70 70 0
	$jointconstrain "ValveBiped.Bip01_Head1" y limit -25 25 0
	$jointconstrain "ValveBiped.Bip01_Head1" z limit -65 40 0

	$jointconstrain "ValveBiped.Bip01_L_Toe0" x limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_L_Toe0" y limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_L_Toe0" z limit -46 46 0
}
