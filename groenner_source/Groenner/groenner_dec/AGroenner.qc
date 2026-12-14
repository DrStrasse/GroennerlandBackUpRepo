// Created by Crowbar 0.74

$modelname "models/groenner/AGroenner.mdl"

$model "Groenner" "03_agroenners_head.smd" {

	eyeball "eye_right" "ValveBiped.Bip01_Head1" -1.265001 -3.574995 67.870010 "eyeball_r" 1 4 "iris_unused" 0.63
	eyeball "eye_left" "ValveBiped.Bip01_Head1" 1.205999 -3.574995 67.876007 "eyeball_l" 1 -4 "iris_unused" 0.63


	mouth 0 "mouth" "ValveBiped.Bip01_Head1" 0 1 0

	flexfile "AGroenner_01.vta" 
	{
		defaultflex frame 0
		flex "right_lid_raiser" frame 1
		flex "left_lid_raiser" frame 2
		flex "right_lid_droop" frame 3
		flex "left_lid_droop" frame 4
		flex "right_lid_closer" frame 5
		flex "left_lid_closer" frame 6
		flex "upper_right" frame 7
		flex "lower_right" frame 8
		flex "upper_left" frame 9
		flex "lower_left" frame 10
		flex "AU42" frame 11
		flexpair "AU1" 1 frame 12
		flexpair "AU2" 1 frame 13
		flexpair "AU4" 1 frame 14
		flexpair "AU1AU2" 1 frame 15
		flexpair "AU12" 1 frame 16
		flex "AU12AU25" frame 17
		flexpair "AU15" 1 frame 18
		flexpair "AU17" 1 frame 19
		flexpair "AU10" 1 frame 20
		flex "AU16" frame 21
		flexpair "AU6" 1 frame 22
		flexpair "AU9" 1 frame 23
		flexpair "AU25" 1 frame 24
		flexpair "AU18" 1 frame 25
		flexpair "AU22" 1 frame 26
		flexpair "AU20" 1 frame 27
		flex "AU32" frame 28
		flex "AU24" frame 29
		flex "AU38" frame 30
		flex "AU31" frame 31
		flexpair "AU26" 1 frame 32
		flexpair "AU27" 1 frame 33
	}

	flexcontroller phoneme range 0 1 "right_lid_raiser"
	flexcontroller phoneme range 0 1 "left_lid_raiser"
	flexcontroller phoneme range 0 1 "right_lid_droop"
	flexcontroller phoneme range 0 1 "left_lid_droop"
	flexcontroller phoneme range 0 1 "right_lid_closer"
	flexcontroller phoneme range 0 1 "left_lid_closer"
	flexcontroller eyelid range 0 1 "right_lid_tightener"
	flexcontroller eyelid range 0 1 "left_lid_tightener"
	flexcontroller eyelid range 0 1 "half_closed"
	flexcontroller eyelid range 0 1 "blink"
	flexcontroller brow range 0 1 "right_inner_raiser"
	flexcontroller brow range 0 1 "left_inner_raiser"
	flexcontroller brow range 0 1 "right_outer_raiser"
	flexcontroller brow range 0 1 "left_outer_raiser"
	flexcontroller brow range 0 1 "right_lowerer"
	flexcontroller brow range 0 1 "left_lowerer"
	flexcontroller nose range 0 1 "right_cheek_raiser"
	flexcontroller nose range 0 1 "left_cheek_raiser"
	flexcontroller nose range 0 1 "wrinkler"
	flexcontroller nose range 0 1 "dilator"
	flexcontroller mouth range 0 1 "right_upper_raiser"
	flexcontroller mouth range 0 1 "left_upper_raiser"
	flexcontroller mouth range 0 1 "right_corner_puller"
	flexcontroller mouth range 0 1 "left_corner_puller"
	flexcontroller mouth range 0 1 "right_corner_depressor"
	flexcontroller mouth range 0 1 "left_corner_depressor"
	flexcontroller mouth range 0 1 "chin_raiser"
	flexcontroller phoneme range 0 1 "right_part"
	flexcontroller phoneme range 0 1 "left_part"
	flexcontroller phoneme range 0 1 "right_puckerer"
	flexcontroller phoneme range 0 1 "left_puckerer"
	flexcontroller phoneme range 0 1 "right_funneler"
	flexcontroller phoneme range 0 1 "left_funneler"
	flexcontroller phoneme range 0 1 "right_stretcher"
	flexcontroller phoneme range 0 1 "left_stretcher"
	flexcontroller phoneme range 0 1 "bite"
	flexcontroller phoneme range 0 1 "presser"
	flexcontroller phoneme range 0 1 "tightener"
	flexcontroller phoneme range 0 1 "jaw_clencher"
	flexcontroller phoneme range 0 1 "jaw_drop"
	flexcontroller phoneme range 0 1 "right_mouth_drop"
	flexcontroller phoneme range 0 1 "left_mouth_drop"
	flexcontroller mouth range 0 1 "smile"
	flexcontroller mouth range 0 1 "lower_lip"
	flexcontroller head range 0 1 "head_rightleft"
	flexcontroller head range 0 1 "head_updown"
	flexcontroller head range 0 1 "head_tilt"
	flexcontroller eyes range 0 1 "eyes_updown"
	flexcontroller eyes range 0 1 "eyes_rightleft"
	flexcontroller body range 0 1 "body_rightleft"
	flexcontroller chest range 0 1 "chest_rightleft"
	flexcontroller head range 0 1 "head_forwardback"
	flexcontroller gesture range 0 1 "gesture_updown"
	flexcontroller gesture range 0 1 "gesture_rightleft"

	localvar AU27ZR
	localvar AU27ZL
	localvar upper_right_raiser
	localvar upper_right_neutral
	localvar upper_right_lowerer
	localvar upper_left_raiser
	localvar upper_left_neutral
	localvar upper_left_lowerer
	localvar lower_right_raiser
	localvar lower_right_neutral
	localvar lower_right_lowerer
	localvar lower_left_raiser
	localvar lower_left_neutral
	localvar lower_left_lowerer
	localvar right_open
	localvar left_open
	localvar right_lip_suppressor
	localvar left_lip_suppressor
	localvar right_depressor_suppressor
	localvar left_depressor_suppressor
	localvar right_corner_suppressor
	localvar left_corner_suppressor
	localvar right_drop_suppressor
	localvar left_drop_suppressor
	localvar right_drop
	localvar left_drop
	%right_lid_raiser = right_lid_raiser
	%left_lid_raiser = left_lid_raiser
	%right_lid_droop = right_lid_droop
	%left_lid_droop = left_lid_droop
	%right_lid_closer = right_lid_closer
	%left_lid_closer = left_lid_closer
	%upper_right_raiser = right_lid_raiser * (1 - right_lid_droop * 0.8) * (1 - right_lid_closer) * (1 - blink)
	%upper_right_neutral = (1 - right_lid_droop * 0.8) * (1 - right_lid_raiser) * (1 - right_lid_closer) * (1 - blink)
	%upper_right_lowerer = right_lid_closer + blink * (1 - right_lid_closer)
	%upper_left_raiser = left_lid_raiser * (1 - left_lid_droop * 0.8) * (1 - left_lid_closer) * (1 - blink)
	%upper_left_neutral = (1 - left_lid_droop * 0.8) * (1 - left_lid_raiser) * (1 - left_lid_closer) * (1 - blink)
	%upper_left_lowerer = left_lid_closer + blink * (1 - left_lid_closer)
	%lower_right_raiser = right_lid_closer + blink * 0.5 * (1 - right_lid_closer)
	%lower_right_neutral = (1 - right_lid_closer) * (1 - 0.5 * blink) * (1 - right_lid_tightener * 0.5) * (1 - right_cheek_raiser * 0.25)
	%lower_right_lowerer = 0
	%lower_left_raiser = left_lid_closer + blink * 0.5 * (1 - left_lid_closer)
	%lower_left_neutral = (1 - left_lid_closer) * (1 - 0.5 * blink) * (1 - left_lid_tightener * 0.5) * (1 - left_cheek_raiser * 0.25)
	%lower_left_lowerer = 0
	%AU1R = right_inner_raiser * (1 - right_outer_raiser) * (1 - right_lowerer)
	%AU1L = left_inner_raiser * (1 - left_outer_raiser) * (1 - left_lowerer)
	%AU2R = right_outer_raiser * (1 - right_inner_raiser) * (1 - right_lowerer)
	%AU2L = left_outer_raiser * (1 - left_inner_raiser) * (1 - left_lowerer)
	%AU1AU2R = right_inner_raiser * right_outer_raiser * (1 - right_lowerer)
	%AU1AU2L = left_inner_raiser * left_outer_raiser * (1 - left_lowerer)
	%AU4R = right_lowerer
	%AU4L = left_lowerer
	%AU6R = right_cheek_raiser
	%AU6L = left_cheek_raiser
	%AU9R = wrinkler
	%AU9L = wrinkler
	%AU38 = dilator
	%right_open = smile + right_part * (1 - smile) + right_puckerer + right_funneler + right_upper_raiser * 0.5 + lower_lip * 0.5
	%left_open = smile + left_part * (1 - smile) + left_puckerer + left_funneler + left_upper_raiser * 0.5 + lower_lip * 0.5
	%right_lip_suppressor = 1 / %right_open * (1 - presser) * (1 - bite)
	%left_lip_suppressor = 1 / %left_open * (1 - presser) * (1 - bite)
	%AU10R = right_upper_raiser * right_upper_raiser * 0.5 * %right_lip_suppressor
	%AU10L = left_upper_raiser * left_upper_raiser * 0.5 * %left_lip_suppressor
	%AU25R = right_part * right_part * %right_lip_suppressor * (1 - smile)
	%AU25L = left_part * left_part * %left_lip_suppressor * (1 - smile)
	%AU12AU25 = smile * smile * 0.5 * (%right_lip_suppressor + %left_lip_suppressor)
	%AU18R = right_puckerer * right_puckerer * %right_lip_suppressor
	%AU18L = left_puckerer * left_puckerer * %left_lip_suppressor
	%AU22R = right_funneler * right_funneler * %right_lip_suppressor
	%AU22L = left_funneler * left_funneler * %left_lip_suppressor
	%AU17R = chin_raiser * (1 - jaw_drop * 0.5) * (1 - bite) * (1 - 0.6 * (%AU25R + %AU18R + %AU22R)) * (1 - smile)
	%AU17L = chin_raiser * (1 - jaw_drop * 0.5) * (1 - bite) * (1 - 0.6 * (%AU25L + %AU18L + %AU22L)) * (1 - smile)
	%right_depressor_suppressor = 1 / (%AU18R * 0.8 + %AU22R * 0.8 + %AU17R + bite + right_corner_puller + right_stretcher + right_corner_depressor) * (1 - jaw_drop * 0.5) * (1 - smile * 0.5)
	%left_depressor_suppressor = 1 / (%AU18L * 0.8 + %AU22L * 0.8 + %AU17L + bite + left_corner_puller + left_stretcher + left_corner_depressor) * (1 - jaw_drop * 0.5) * (1 - smile * 0.5)
	%AU15R = right_corner_depressor * right_corner_depressor * %right_depressor_suppressor
	%AU15L = left_corner_depressor * left_corner_depressor * %left_depressor_suppressor
	%right_corner_suppressor = 1 / (%AU18R * 0.8 + %AU22R * 0.8 + %AU17R + bite + right_corner_puller + right_stretcher + right_corner_depressor) * (1 - jaw_drop * 0.5) * (1 - smile)
	%left_corner_suppressor = 1 / (%AU18L * 0.8 + %AU22L * 0.8 + %AU17L + bite + left_corner_puller + left_stretcher + left_corner_depressor) * (1 - jaw_drop * 0.5) * (1 - smile)
	%AU12R = right_corner_puller * right_corner_puller * %right_corner_suppressor
	%AU12L = left_corner_puller * left_corner_puller * %left_corner_suppressor
	%AU20R = right_stretcher * right_stretcher * %right_corner_suppressor
	%AU20L = left_stretcher * left_stretcher * %left_corner_suppressor
	%AU32 = bite
	%AU24 = presser + (1 - presser) * tightener
	%AU31 = jaw_clencher * jaw_clencher / (jaw_clencher + jaw_drop)
	%right_drop_suppressor = 1 / (0.5 * %right_open + right_mouth_drop) * (1 - presser) * (1 - bite)
	%left_drop_suppressor = 1 / (0.5 * %left_open + left_mouth_drop) * (1 - presser) * (1 - bite)
	%right_drop = right_mouth_drop * right_mouth_drop * %right_drop_suppressor
	%left_drop = left_mouth_drop * left_mouth_drop * %left_drop_suppressor
	%AU26R = jaw_drop * (1 - %right_drop) * jaw_drop / (jaw_clencher + jaw_drop)
	%AU26L = jaw_drop * (1 - %left_drop) * jaw_drop / (jaw_clencher + jaw_drop)
	%AU27R = jaw_drop * %right_drop * jaw_drop / (jaw_clencher + jaw_drop)
	%AU27L = jaw_drop * %left_drop * jaw_drop / (jaw_clencher + jaw_drop)
	%AU16 = lower_lip * lower_lip * 0.25 * (%right_lip_suppressor + %left_lip_suppressor) * (1 - 0.5 * (%AU27R + %AU27L))
	%mouth = %AU27R * 0.5 + %AU27L * 0.5 + %AU22R * 0.35 + %AU22L * 0.35 + %AU18R * 0.25 + %AU18L * 0.25 + %AU25R * 0.35 + %AU25L * 0.35 + %AU32 * 0.5 + %AU12AU25 + (%AU27ZR + %AU27ZL) * 0.5 * 0.7 + %AU16 * 0.4
}
$bodygroup "Headwear"
{
	blank
	studio "03_AGroennerS_cap.smd"
	studio "Groenner_beret.smd"
}
$bodygroup "Headset"
{
	blank
	studio "groenner_headset.smd"
}
$bodygroup "Collar Piping"
{
	blank
	studio "collar_double_breasted_piping.smd"
}
$bodygroup "Shirt"
{
	studio "shirt_db_white.smd"
}
$bodygroup "Tunic"
{
	studio "tunic_db_blue_i.smd"
}
$bodygroup "Trousers"
{
	studio "trousers_db_blue_i_ceremonial.smd"
}
$bodygroup "Gloves"
{
	studio "hands_white_nogloves.smd"
	studio "hands_ger_gloves_white.smd"
	studio "hands_ger_gloves_grey.smd"
}
$bodygroup "Ranks"
{
	blank
	studio "Rank_SS.smd"
}
$bodygroup "MP_Badge"
{
	blank
	studio "MP_Badge.smd"
}
$bodygroup "MP_Armband"
{
	blank
	studio "MP_Armband.smd"
}


$surfaceprop "flesh"

$contents "solid"

$illumposition -0.202 -0.145 36.273

$eyeposition 0 0 70

$mostlyopaque

$cdmaterials "models\eyes\"
$cdmaterials "models\head\"
$cdmaterials "models\suit\"
$cdmaterials "models\headset\"
$cdmaterials "models\beret\"

$attachment "eyes" "ValveBiped.Bip01_Head1" 3.98 -3.72 0.03 rotate 0 -80.1 -90
$attachment "mouth" "ValveBiped.Bip01_Head1" 1.2 -5.7 0 rotate 0 -80 -90
$attachment "chest" "ValveBiped.Bip01_Spine2" 5 4 0 rotate 0 90 90
$attachment "forward" "ValveBiped.forward" 0 0 0 rotate 0 0 0
$attachment "anim_attachment_RH" "ValveBiped.Anim_Attachment_RH" 0 0 0 rotate -90 -90 0
$attachment "anim_attachment_LH" "ValveBiped.Anim_Attachment_LH" 0 0 0 rotate -90 -90 0
$attachment "anim_attachment_head" "ValveBiped.Bip01_Head1" 0 0 0 rotate -90 -90 0

$cbox 0 0 0 0 0 0

$bbox -10.738 -24.94 -1.296 11.028 24.537 73.843

$hboxset "default"
$hbox 1 "ValveBiped.Bip01_Neck1" -2 -5 -3 4 1 3
$hbox 1 "ValveBiped.Bip01_Head1" -1.25 -5.75 -3.25 7.25 2.75 3.25
$hbox 1 "ValveBiped.Bip01_Spine4" -3 -2 -5 3 8 5
$hbox 2 "ValveBiped.Bip01_Spine2" -3 -3.5 -7 9 8.5 7
$hbox 3 "ValveBiped.Bip01_Spine1" -3 -3.5 -7 5 7.5 7
$hbox 3 "ValveBiped.Bip01_Spine" -3 -3.5 -8 5 7.5 8
$hbox 3 "ValveBiped.Bip01_Pelvis" -8 -5 -6.7 8 5 4.3
$hbox 3 "ValveBiped.Bip01_R_Clavicle" 0.5 -5 -3.2 7.5 2 2.8
$hbox 3 "ValveBiped.Bip01_L_Clavicle" 0.5 -5 -3.2 7.5 2 2.8
$hbox 4 "ValveBiped.Bip01_R_UpperArm" 0 -3 -2.5 12 3 3.5
$hbox 4 "ValveBiped.Bip01_L_UpperArm" 0 -3 -3.5 12 3 2.5
$hbox 4 "ValveBiped.Bip01_R_Thigh" 0 -3.5 -4.25 20 5.5 3.25
$hbox 4 "ValveBiped.Bip01_L_Thigh" 0 -3.5 -3.25 20 5.5 4.25
$hbox 5 "ValveBiped.Bip01_R_Forearm" 0 -2.7 -2.8 11 2.3 2.8
$hbox 5 "ValveBiped.Bip01_R_Hand" -0.5 -1 -2 4.5 1 2
$hbox 5 "ValveBiped.Bip01_L_Forearm" 0 -2.7 -2.8 11 2.3 2.8
$hbox 5 "ValveBiped.Bip01_L_Hand" -0.5 -1 -2 4.5 1 2
$hbox 6 "ValveBiped.Bip01_R_Calf" 0 -3.3 -3.2 15 3.7 2.8
$hbox 6 "ValveBiped.Bip01_R_Foot" -1.5 -3 -2 5.5 3 2
$hbox 6 "ValveBiped.Bip01_L_Calf" 0 -3.7 -2.8 15 3.3 3.2
$hbox 6 "ValveBiped.Bip01_L_Foot" -1.5 -3 -2 5.5 3 2
$hbox 6 "ValveBiped.Bip01_R_Toe0" -0.3 -2.3 -2 3.7 0.7 2
$hbox 6 "ValveBiped.Bip01_L_Toe0" -0.3 -2.3 -2 3.7 0.7 2
$skipboneinbbox

$definebone "ValveBiped.Bip01_Pelvis" "" -0.002346 -0.531266 38.566914 0 0 89.999982 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_Spine" "ValveBiped.Bip01_Pelvis" 0 3.345131 -2.981898 4.943766 89.999982 89.999982 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_Spine1" "ValveBiped.Bip01_Spine" 4.015408 0 0 0 -1.675043 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_Spine2" "ValveBiped.Bip01_Spine1" 3.520359 0 0 0 5.748315 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_Spine4" "ValveBiped.Bip01_Spine2" 8.941051 0 0 0 11.120824 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_Neck1" "ValveBiped.Bip01_Spine4" 3.306416 0.000005 0 0 22.946272 179.999841 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_Head1" "ValveBiped.Bip01_Neck1" 3.594193 0.000004 0 -0.000057 23.29526 0 0 0 0 0 0 0
$definebone "ValveBiped.forward" "ValveBiped.Bip01_Head1" 2.000008 -3.00001 0 0 -75.999986 -89.999982 0 0 0 0 0 0
$definebone "hts_helmet" "ValveBiped.Bip01_Head1" 4.601074 0.421865 -0.000031 89.999982 -79.843218 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Clavicle" "ValveBiped.Bip01_Spine4" 2.036121 0.997459 -1.93766 73.711859 168.618902 -95.596441 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_UpperArm" "ValveBiped.Bip01_R_Clavicle" 6.028152 -0.000008 0 -0.46255 -33.62328 93.934943 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Forearm" "ValveBiped.Bip01_R_UpperArm" 11.692547 -0.000001 0.000011 0.000019 -3.459064 0.000004 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Hand" "ValveBiped.Bip01_R_Forearm" 11.481686 0 0.000034 6.108031 2.531555 -89.663957 0 0 0 0 0 0
$definebone "ValveBiped.Anim_Attachment_RH" "ValveBiped.Bip01_R_Hand" 2.676085 -1.712452 0.000001 -0.000003 -89.999968 -89.999982 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger4" "ValveBiped.Bip01_R_Hand" 3.859663 -0.132599 1.193109 0.420492 -68.03423 28.802481 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger41" "ValveBiped.Bip01_R_Finger4" 1.312599 -0.000015 0.000003 -0.683699 -45.191247 -0.000022 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger42" "ValveBiped.Bip01_R_Finger41" 0.729347 -0.000015 0.000001 -0.351516 -33.995586 0.000016 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger3" "ValveBiped.Bip01_R_Hand" 3.942293 0.050308 0.431044 -1.249676 -66.17648 9.88953 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger31" "ValveBiped.Bip01_R_Finger3" 1.539131 0.000004 0 -0.335422 -34.196203 -0.000003 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger32" "ValveBiped.Bip01_R_Finger31" 1.196346 -0.000002 0 -0.55366 -44.680659 0.000009 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger2" "ValveBiped.Bip01_R_Hand" 3.881338 0.211346 -0.402028 -3.643141 -49.738653 -4.024455 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger21" "ValveBiped.Bip01_R_Finger2" 1.719589 -0.000002 0.000004 -0.43451 -40.995687 -0.000003 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger22" "ValveBiped.Bip01_R_Finger21" 1.209183 -0.000013 -0.000001 -0.242976 -32.397558 -0.000012 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger1" "ValveBiped.Bip01_R_Hand" 3.871243 0.106594 -1.301831 -5.194248 -45.392505 -19.612577 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger11" "ValveBiped.Bip01_R_Finger1" 1.719418 0.000008 -0.000004 -0.443227 -40.795665 0.000004 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger12" "ValveBiped.Bip01_R_Finger11" 1.09967 -0.000008 0.00001 -0.282348 -33.996993 -0.000094 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger0" "ValveBiped.Bip01_R_Hand" 0.8388 -0.31118 -1.310231 18.902166 -34.956652 74.694218 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger01" "ValveBiped.Bip01_R_Finger0" 1.789787 -0.00001 0.000011 0.18779 33.098755 0.000001 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger02" "ValveBiped.Bip01_R_Finger01" 1.207008 -0.000006 -0.000011 0.287019 40.798038 -0.000107 0 0 0 0 0 0
$definebone "hts.Weapon" "ValveBiped.Bip01_R_Hand" 3.494553 -1.291248 -0.496439 -0.000003 -89.999914 179.999964 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Ulna" "ValveBiped.Bip01_R_Forearm" 5.351967 0 0.000011 0.000014 -0.000006 7.369214 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Wrist" "ValveBiped.Bip01_R_Forearm" 11.481691 0 -0.000061 0.000014 -0.000006 0.008598 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Elbow" "ValveBiped.Bip01_R_UpperArm" 10.622549 0 0.000015 0.000029 -9.262269 -0.000001 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Clavicle" "ValveBiped.Bip01_Spine4" 2.036098 0.997455 1.93766 -73.711859 168.619735 91.480255 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_UpperArm" "ValveBiped.Bip01_L_Clavicle" 6.028152 -0.000015 0 2.739427 -33.52738 -90.504815 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Forearm" "ValveBiped.Bip01_L_UpperArm" 11.692581 0.000003 -0.000057 0.000041 -3.459049 -0.000013 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Hand" "ValveBiped.Bip01_L_Forearm" 11.481667 0.000001 -0.000076 -6.107809 2.531558 90.136688 0 0 0 0 0 0
$definebone "ValveBiped.Anim_Attachment_LH" "ValveBiped.Bip01_L_Hand" 2.676086 -1.712452 -0.000001 0.000023 90.000037 90.000016 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger4" "ValveBiped.Bip01_L_Hand" 3.859715 -0.142403 -1.191978 -0.767521 -68.082957 -28.692184 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger41" "ValveBiped.Bip01_L_Finger4" 1.312565 -0.000011 0 0.553751 -45.19405 -0.000039 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger42" "ValveBiped.Bip01_L_Finger41" 0.729362 0 0 0.284788 -33.997308 -0.000021 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger3" "ValveBiped.Bip01_L_Hand" 3.942327 0.046741 -0.431443 0.927115 -66.199491 -9.774603 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger31" "ValveBiped.Bip01_L_Finger3" 1.539063 -0.000009 -0.000001 0.255533 -34.197613 -0.000003 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger32" "ValveBiped.Bip01_L_Finger31" 1.19632 0.000016 -0.000001 0.421748 -44.68322 0.000004 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger2" "ValveBiped.Bip01_L_Hand" 3.881372 0.214687 0.400259 3.420974 -49.748024 4.10467 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger21" "ValveBiped.Bip01_L_Finger2" 1.719597 -0.000015 0.000002 0.286777 -40.998098 -0.000006 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger22" "ValveBiped.Bip01_L_Finger21" 1.20916 -0.000006 -0.000001 0.160318 -32.399036 -0.000011 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger1" "ValveBiped.Bip01_L_Hand" 3.871294 0.117409 1.300907 4.992469 -45.373561 19.680359 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger11" "ValveBiped.Bip01_L_Finger1" 1.719448 -0.000006 0.00001 0.292616 -40.798195 0.000003 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger12" "ValveBiped.Bip01_L_Finger11" 1.099667 -0.00001 -0.000009 0.186497 -33.998762 -0.000002 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger0" "ValveBiped.Bip01_L_Hand" 0.838839 -0.300278 1.312773 -19.199353 -34.723183 -74.872978 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger01" "ValveBiped.Bip01_L_Finger0" 1.789793 -0.00001 0.000011 -0.123678 33.099554 -0.00002 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger02" "ValveBiped.Bip01_L_Finger01" 1.207029 -0.000013 -0.000004 -0.18905 40.799192 0.000014 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Ulna" "ValveBiped.Bip01_L_Forearm" 5.351974 0 -0.000011 0.000041 0.000003 -7.237041 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Wrist" "ValveBiped.Bip01_L_Forearm" 11.481686 0.000001 -0.000042 0.000041 0.000003 0.072867 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Elbow" "ValveBiped.Bip01_L_UpperArm" 10.622543 0.000001 -0.000057 0.000003 -9.262318 -0.000013 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Thigh" "ValveBiped.Bip01_Pelvis" -3.890447 0 0 2.97013 -90.299158 -90.000016 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Calf" "ValveBiped.Bip01_R_Thigh" 17.848114 0 -0.000003 0 1.958828 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Foot" "ValveBiped.Bip01_R_Calf" 16.525225 0.000001 0.000001 2.336579 -61.400389 2.212133 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Toe0" "ValveBiped.Bip01_R_Foot" 6.879426 -0.000001 0.00001 -0.168965 -33.4821 -4.660095 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Thigh" "ValveBiped.Bip01_Pelvis" 3.890447 0 0 2.970156 -89.700792 -89.999982 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Calf" "ValveBiped.Bip01_L_Thigh" 17.848133 0 -0.000001 0 1.95952 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Foot" "ValveBiped.Bip01_L_Calf" 16.525185 0.000001 0.00001 -2.336588 -61.400348 -1.599412 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Toe0" "ValveBiped.Bip01_L_Foot" 6.879436 -0.000011 -0.000004 -0.169083 -33.48213 -0.418202 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_Spine3" "ValveBiped.Bip01_Pelvis" -0.000018 -0.006165 1.320826 -0.000115 -0.000115 -0.008193 0 0 0 0 0 0
$definebone "CHR_PelvisFlap" "ValveBiped.Bip01_Pelvis" 0.000008 3.289146 3.803689 0.000057 -89.999982 179.999841 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Forearm_twist1" "ValveBiped.Bip01_R_Forearm" 0 0 -0.000038 0.000014 -0.000006 0.000061 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Forearm_twist2" "ValveBiped.Bip01_R_Forearm_twist1" 4.178205 -0.000001 -0.000008 0.000009 -0.000006 -0.000053 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Forearm_twist3" "ValveBiped.Bip01_R_Forearm_twist2" 3.757793 0.000007 -0.000004 0.000014 -0.000006 -0.000168 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Forearm_twist1" "ValveBiped.Bip01_L_Forearm" -0.000013 -0.000005 -0.000031 -0.000075 -0.000169 -0.00007 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Forearm_twist2" "ValveBiped.Bip01_L_Forearm_twist1" 4.178183 0.000011 -0.000011 0.000068 0.000003 -0.00007 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Forearm_twist3" "ValveBiped.Bip01_L_Forearm_twist2" 3.757847 0 -0.000004 0.000068 0.000002 -0.000185 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Shoulder" "ValveBiped.Bip01_L_UpperArm" 1.499985 0.000001 -0.000027 0.000034 0.000003 -0.000013 0 0 0 0 0 0
$definebone "gear_stuff" "ValveBiped.Bip01_Spine2" 2.35973 -2.799294 -0.437649 -40.300411 -86.668919 -89.410865 0 0 0 0 0 0
$definebone "gear_gascan" "ValveBiped.Bip01_Pelvis" -2.449872 6.795033 -5.553889 51.237952 -3.746284 -80.006507 0 0 0 0 0 0
$definebone "gear_breadbag" "ValveBiped.Bip01_Pelvis" -4.788195 4.710125 -3.821153 77.531328 56.364661 -25.549907 0 0 0 0 0 0
$definebone "gear_canteen" "gear_breadbag" -2.102427 3.253015 -5.477516 -4.027525 29.042641 5.636249 0 0 0 0 0 0
$definebone "gear_entrenchtool" "ValveBiped.Bip01_Pelvis" 5.908529 5.818119 -2.07281 -11.005768 13.433682 -80.277693 0 0 0 0 0 0
$definebone "gear_l_kit" "ValveBiped.Bip01_Spine" 3.711792 7.24299 4.923487 16.31438 98.744496 90.325454 0 0 0 0 0 0
$definebone "gear_r_kit" "ValveBiped.Bip01_Spine" 3.62112 7.699121 -4.719059 76.078595 94.933721 87.071887 0 0 0 0 0 0
$definebone "gear_bino" "ValveBiped.Bip01_Spine4" -1.658245 8.840747 0.126791 44.58615 67.736618 91.811963 0 0 0 0 0 0

$bonemerge "ValveBiped.Bip01_Pelvis"
$bonemerge "ValveBiped.Bip01_Spine"
$bonemerge "ValveBiped.Bip01_Spine1"
$bonemerge "ValveBiped.Bip01_Spine2"
$bonemerge "ValveBiped.Bip01_Spine4"
$bonemerge "ValveBiped.Bip01_Neck1"
$bonemerge "ValveBiped.Bip01_Head1"
$bonemerge "ValveBiped.forward"
$bonemerge "hts_helmet"
$bonemerge "ValveBiped.Bip01_R_Clavicle"
$bonemerge "ValveBiped.Bip01_R_UpperArm"
$bonemerge "ValveBiped.Bip01_R_Forearm"
$bonemerge "ValveBiped.Bip01_R_Hand"
$bonemerge "ValveBiped.Anim_Attachment_RH"
$bonemerge "ValveBiped.Bip01_R_Finger4"
$bonemerge "ValveBiped.Bip01_R_Finger41"
$bonemerge "ValveBiped.Bip01_R_Finger42"
$bonemerge "ValveBiped.Bip01_R_Finger3"
$bonemerge "ValveBiped.Bip01_R_Finger31"
$bonemerge "ValveBiped.Bip01_R_Finger32"
$bonemerge "ValveBiped.Bip01_R_Finger2"
$bonemerge "ValveBiped.Bip01_R_Finger21"
$bonemerge "ValveBiped.Bip01_R_Finger22"
$bonemerge "ValveBiped.Bip01_R_Finger1"
$bonemerge "ValveBiped.Bip01_R_Finger11"
$bonemerge "ValveBiped.Bip01_R_Finger12"
$bonemerge "ValveBiped.Bip01_R_Finger0"
$bonemerge "ValveBiped.Bip01_R_Finger01"
$bonemerge "ValveBiped.Bip01_R_Finger02"
$bonemerge "hts.Weapon"
$bonemerge "ValveBiped.Bip01_R_Ulna"
$bonemerge "ValveBiped.Bip01_R_Wrist"
$bonemerge "ValveBiped.Bip01_R_Elbow"
$bonemerge "ValveBiped.Bip01_L_Clavicle"
$bonemerge "ValveBiped.Bip01_L_UpperArm"
$bonemerge "ValveBiped.Bip01_L_Forearm"
$bonemerge "ValveBiped.Bip01_L_Hand"
$bonemerge "ValveBiped.Anim_Attachment_LH"
$bonemerge "ValveBiped.Bip01_L_Finger4"
$bonemerge "ValveBiped.Bip01_L_Finger41"
$bonemerge "ValveBiped.Bip01_L_Finger42"
$bonemerge "ValveBiped.Bip01_L_Finger3"
$bonemerge "ValveBiped.Bip01_L_Finger31"
$bonemerge "ValveBiped.Bip01_L_Finger32"
$bonemerge "ValveBiped.Bip01_L_Finger2"
$bonemerge "ValveBiped.Bip01_L_Finger21"
$bonemerge "ValveBiped.Bip01_L_Finger22"
$bonemerge "ValveBiped.Bip01_L_Finger1"
$bonemerge "ValveBiped.Bip01_L_Finger11"
$bonemerge "ValveBiped.Bip01_L_Finger12"
$bonemerge "ValveBiped.Bip01_L_Finger0"
$bonemerge "ValveBiped.Bip01_L_Finger01"
$bonemerge "ValveBiped.Bip01_L_Finger02"
$bonemerge "ValveBiped.Bip01_L_Ulna"
$bonemerge "ValveBiped.Bip01_L_Wrist"
$bonemerge "ValveBiped.Bip01_L_Elbow"
$bonemerge "ValveBiped.Bip01_R_Thigh"
$bonemerge "ValveBiped.Bip01_R_Calf"
$bonemerge "ValveBiped.Bip01_R_Foot"
$bonemerge "ValveBiped.Bip01_R_Toe0"
$bonemerge "ValveBiped.Bip01_L_Thigh"
$bonemerge "ValveBiped.Bip01_L_Calf"
$bonemerge "ValveBiped.Bip01_L_Foot"
$bonemerge "ValveBiped.Bip01_L_Toe0"


$ikchain "rhand" "ValveBiped.Bip01_R_Hand" knee 0.707 0.707 0
$ikchain "lhand" "ValveBiped.Bip01_L_Hand" knee 0.707 0.707 0
$ikchain "rfoot" "ValveBiped.Bip01_R_Foot" knee 0.707 -0.707 0
$ikchain "lfoot" "ValveBiped.Bip01_L_Foot" knee 0.707 -0.707 0

$ikautoplaylock "rfoot" 1 0.1
$ikautoplaylock "lfoot" 1 0.1

$sequence "ragdoll" {
	"AGroenner_anims\ragdoll.smd"
	activity "ACT_DIERAGDOLL" 1
	fadein 0.2
	fadeout 0.2
	fps 30
	ikrule "rhand" release contact 0 fakeorigin 0 0 0 fakerotate 0 0 0 floor 0 height 0 radius 0 range 0 0 1 1 target 0
	ikrule "lhand" release contact 0 fakeorigin 0 0 0 fakerotate 0 0 0 floor 0 height 0 radius 0 range 0 0 1 1 target 1
	ikrule "rfoot" release contact 0 fakeorigin 0 0 0 fakerotate 0 0 0 floor 0 height 0 radius 0 range 0 0 1 1 target 2
	ikrule "lfoot" release contact 0 fakeorigin 0 0 0 fakerotate 0 0 0 floor 0 height 0 radius 0 range 0 0 1 1 target 3
}

$includemodel "m_anm.mdl"

$collisionjoints "AGroenner_physics.smd"
{
	$mass 62
	$inertia 10
	$damping 0.01
	$rotdamping 1.5
	$rootbone " "


	$jointconstrain "ValveBiped.Bip01_L_Thigh" x limit -12 12 0
	$jointconstrain "ValveBiped.Bip01_L_Thigh" y limit -73 6 0
	$jointconstrain "ValveBiped.Bip01_L_Thigh" z limit -93 30 0

	$jointconstrain "ValveBiped.Bip01_L_Calf" x limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_L_Calf" y limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_L_Calf" z limit -8 126 0

	$jointconstrain "ValveBiped.Bip01_R_Thigh" x limit -12 12 0
	$jointconstrain "ValveBiped.Bip01_R_Thigh" y limit -8 75 0
	$jointconstrain "ValveBiped.Bip01_R_Thigh" z limit -97 32 0

	$jointconstrain "ValveBiped.Bip01_R_Calf" x limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_R_Calf" y limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_R_Calf" z limit -12 126 0

	$jointconstrain "ValveBiped.Bip01_R_Foot" x limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_R_Foot" y limit -25 6 0
	$jointconstrain "ValveBiped.Bip01_R_Foot" z limit -15 35 0

	$jointconstrain "ValveBiped.Bip01_Spine2" x limit -48 48 0
	$jointconstrain "ValveBiped.Bip01_Spine2" y limit -25 25 0
	$jointconstrain "ValveBiped.Bip01_Spine2" z limit -25 50 0

	$jointconstrain "ValveBiped.Bip01_L_UpperArm" x limit -30 30 0
	$jointconstrain "ValveBiped.Bip01_L_UpperArm" y limit -95 84 0
	$jointconstrain "ValveBiped.Bip01_L_UpperArm" z limit -86 26 0

	$jointconstrain "ValveBiped.Bip01_L_Forearm" x limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_L_Forearm" y limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_L_Forearm" z limit -149 4 0

	$jointconstrain "ValveBiped.Bip01_R_UpperArm" x limit -39 39 0
	$jointconstrain "ValveBiped.Bip01_R_UpperArm" y limit -79 95 0
	$jointconstrain "ValveBiped.Bip01_R_UpperArm" z limit -93 23 0

	$jointconstrain "ValveBiped.Bip01_R_Forearm" x limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_R_Forearm" y limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_R_Forearm" z limit -149 4 0

	$jointconstrain "ValveBiped.Bip01_R_Hand" x limit -60 60 0
	$jointconstrain "ValveBiped.Bip01_R_Hand" y limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_R_Hand" z limit -57 70 0

	$jointconstrain "ValveBiped.Bip01_Head1" x limit -20 20 0
	$jointconstrain "ValveBiped.Bip01_Head1" y limit -25 25 0
	$jointconstrain "ValveBiped.Bip01_Head1" z limit -13 30 0

	$jointconstrain "ValveBiped.Bip01_L_Hand" x limit -37 37 0
	$jointconstrain "ValveBiped.Bip01_L_Hand" y limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_L_Hand" z limit -57 59 0

	$jointconstrain "ValveBiped.Bip01_L_Foot" x limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_L_Foot" y limit -19 19 0
	$jointconstrain "ValveBiped.Bip01_L_Foot" z limit -15 35 0
}

$collisiontext
{
	animatedfriction 
	{
		"animfrictionmin" "1.000000"
		"animfrictionmax" "400.000000"
		"animfrictiontimein" "0.500000"
		"animfrictiontimeout" "0.300000"
		"animfrictiontimehold" "0.000000"
	}
	editparams 
	{
		"rootname" "valvebiped.bip01_pelvis"
		"totalmass" "90.000000"
		"jointmerge" "valvebiped.bip01_pelvis,valvebiped.bip01"
		"jointmerge" "valvebiped.bip01_pelvis,valvebiped.bip01_spine1"
	}
}
