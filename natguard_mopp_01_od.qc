// Created by Crowbar 0.74

$modelname "JF/Humans/L4D/National_Guard/NatGuard_Mopp_01_OD.mdl"

$model "HEAD_BASE" "NatGuard_base_male_combat.smd" {

	eyeball "eye_right" "ValveBiped.Bip01_Head1" -1.278919 -3.719387 67.249836 "eyeball_r" 1 4 "iris_unused" 0.63
	eyeball "eye_left" "ValveBiped.Bip01_Head1" 1.329083 -3.719402 67.249835 "eyeball_l" 1 -4 "iris_unused" 0.63

	eyelid upper_right "natguard_mopp_01_od_01.vta" lowerer 1 -0.12 neutral 0 0.17 raiser 0 0.42 split 1 eyeball "eye_right"
	eyelid lower_right "natguard_mopp_01_od_01.vta" lowerer 2 -0.25 neutral 0 -0.16 raiser 3 -0.07 split 1 eyeball "eye_right"
	eyelid upper_left "natguard_mopp_01_od_01.vta" lowerer 4 -0.12 neutral 0 0.17 raiser 0 0.42 split -1 eyeball "eye_left"
	eyelid lower_left "natguard_mopp_01_od_01.vta" lowerer 5 -0.25 neutral 0 -0.16 raiser 6 -0.07 split -1 eyeball "eye_left"

	mouth 0 "mouth" "ValveBiped.Bip01_Head1" 0 1 0

	flexfile "natguard_mopp_01_od_01.vta" 
	{
		defaultflex frame 0
		// Already in eyelid lines: flex "upper_right" frame 1
		// Already in eyelid lines: flex "lower_right" frame 2
		// Already in eyelid lines: flex "lower_right" frame 3
		// Already in eyelid lines: flex "upper_left" frame 4
		// Already in eyelid lines: flex "lower_left" frame 5
		// Already in eyelid lines: flex "lower_left" frame 6
		flexpair "BU03" 1 frame 7
		flexpair "AU1" 1 frame 8
		flexpair "AU2" 1 frame 9
		flexpair "AU4" 1 frame 10
		flexpair "AU1AU2" 1 frame 11
		flexpair "AU12" 1 frame 12
		flex "AU12AU25" frame 13
		flexpair "AU15" 1 frame 14
		flexpair "AU17" 1 frame 15
		flexpair "AU10" 1 frame 16
		flex "AU16" frame 17
		flexpair "AU6" 1 frame 18
		flexpair "AU9" 1 frame 19
		flexpair "AU25" 1 frame 20
		flexpair "AU18" 1 frame 21
		flexpair "AU18" 1 frame 22
		flexpair "AU22" 1 frame 23
		flexpair "AU20" 1 frame 24
		flex "AU32" frame 25
		flex "AU24" frame 26
		flex "AU38" frame 27
		flex "AU31" frame 28
		flexpair "AU26" 1 frame 29
		flexpair "AU27" 1 frame 30
		flexpair "AU27Z" 1 frame 31
		flex "SH01" frame 32
		flex "SH02" frame 33
		flex "SH03" frame 34
		flex "SH04" frame 35
		flex "SH05" frame 36
		flex "SH06" frame 37
		flex "SH07" frame 38
		flex "SH08" frame 39
		flex "SH09" frame 40
		flex "SH10" frame 41
		flex "SH11" frame 42
		flex "SH12" frame 43
		flex "SH13" frame 44
		flex "SH14" frame 45
		flex "SH15" frame 46
		flex "SH16" frame 47
		flex "SH17" frame 48
		flex "SH18" frame 49
		flex "SH19" frame 50
		flex "SH20" frame 51
		flex "SH21" frame 52
		flex "SH22" frame 53
		flex "SH23" frame 54
		flex "SH24" frame 55
		flex "SH25" frame 56
		flex "SH26" frame 57
		flex "SH27" frame 58
		flex "SH28" frame 59
		flex "SH29" frame 60
		flex "SH30" frame 61
		flex "SH31" frame 62
		flex "SH32" frame 63
		flex "SH33" frame 64
		flex "SH34" frame 65
		flex "SH35" frame 66
		flex "SH36" frame 67
		flex "SH37" frame 68
		flex "SH38" frame 69
		flex "SH39" frame 70
		flex "SH40" frame 71
		flex "SH41" frame 72
		flex "SH42" frame 73
		flex "SH43" frame 74
		flex "SH44" frame 75
		flex "SH45" frame 76
		flex "SH46" frame 77
		flex "SH47" frame 78
		flex "SH48" frame 79
		flex "SH49" frame 80
		flex "SH50" frame 81
		flex "SH51" frame 82
		flex "SH52" frame 83
		flex "SH53" frame 84
		flex "SH54" frame 85
		flex "SH55" frame 86
		flex "SH56" frame 87
		flex "SH57" frame 88
		flex "SH58" frame 89
		flex "SH59" frame 90
		flex "SH60" frame 91
		flex "SH61" frame 92
		flex "SH62" frame 93
		flex "SH63" frame 94
		flex "SH64" frame 95
		flex "SH65" frame 96
		flex "SH66" frame 97
		flex "SH67" frame 98
		flex "SH68" frame 99
		flex "SH69" frame 100
		flex "SH70" frame 101
		flex "SH71" frame 102
		flex "SH72" frame 103
		flex "SH73" frame 104
		flex "SH74" frame 105
		flex "SH75" frame 106
		flex "SH76" frame 107
		flex "SH77" frame 108
		flex "SH79" frame 109
		flex "SH78" frame 110
	}

	flexcontroller eyelid range 0 1 "right_lid_raiser"
	flexcontroller eyelid range 0 1 "left_lid_raiser"
	flexcontroller eyelid range 0 1 "right_lid_tightener"
	flexcontroller eyelid range 0 1 "left_lid_tightener"
	flexcontroller eyelid range 0 1 "right_lid_droop"
	flexcontroller eyelid range 0 1 "left_lid_droop"
	flexcontroller eyelid range 0 1 "right_lid_closer"
	flexcontroller eyelid range 0 1 "left_lid_closer"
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
	flexcontroller shape range 0 1 "brow_h"
	flexcontroller shape range 0 1 "cheek_depth"
	flexcontroller shape range 0 1 "cheek_fat_max"
	flexcontroller shape range 0 1 "cheek_fat_min"
	flexcontroller shape range 0 1 "chin_butt"
	flexcontroller shape range 0 1 "chin_width"
	flexcontroller shape range 0 1 "chin_height"
	flexcontroller shape range 0 1 "face_d_min"
	flexcontroller shape range 0 1 "face_d_max"
	flexcontroller shape range 0 1 "head_height"
	flexcontroller shape range 0 1 "head_w_min"
	flexcontroller shape range 0 1 "head_w_max"
	flexcontroller shape range 0 1 "neck_size"
	flexcontroller shape range 0 1 "ears_angle"
	flexcontroller shape range 0 1 "ears_height"
	flexcontroller shape range 0 1 "eyes_ang_min"
	flexcontroller shape range 0 1 "eyes_ang_max"
	flexcontroller shape range 0 1 "eyes_height"
	flexcontroller shape range 0 1 "jaw_depth"
	flexcontroller shape range 0 1 "lowlip_size"
	flexcontroller shape range 0 1 "uplip_size"
	flexcontroller shape range 0 1 "mouth_w_min"
	flexcontroller shape range 0 1 "mouth_w_max"
	flexcontroller shape range 0 1 "mouth_h_min"
	flexcontroller shape range 0 1 "mouth_h_max"
	flexcontroller shape range 0 1 "mouth_depth"
	flexcontroller shape range 0 1 "nose_w_min"
	flexcontroller shape range 0 1 "nose_w_max"
	flexcontroller shape range 0 1 "nose_h_min"
	flexcontroller shape range 0 1 "nose_h_max"
	flexcontroller shape range 0 1 "nose_angle"
	flexcontroller shape range 0 1 "nose_d_max"
	flexcontroller shape range 0 1 "nost_height"
	flexcontroller shape range 0 1 "nost_width"
	flexcontroller shape range 0 1 "nose_tip"
	flexcontroller shape range 0 1 "cigar_mouth"
	flexcontroller shape range 0 1 "hairline_puff"
	flexcontroller head range -30 30 "head_rightleft"
	flexcontroller head range -15 15 "head_updown"
	flexcontroller head range -15 15 "head_tilt"
	flexcontroller eyes range -30 30 "eyes_updown"
	flexcontroller eyes range -30 30 "eyes_rightleft"
	flexcontroller body range -6 6 "move_rightleft"
	flexcontroller body range -10 6 "move_forwardback"
	flexcontroller body range -10 2 "move_updown"
	flexcontroller body range -30 30 "body_rightleft"
	flexcontroller chest range -30 30 "chest_rightleft"
	flexcontroller head range -0.2 0.2 "head_forwardback"
	flexcontroller gesture range -1 1 "gesture_updown"
	flexcontroller gesture range -1 1 "gesture_rightleft"

	localvar AU42a
	localvar AU42R
	localvar AU42L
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
	%upper_right_raiser = right_lid_raiser * (1 - right_lid_droop * 0.8) * (1 - right_lid_closer) * (1 - blink)
	%upper_left_raiser = left_lid_raiser * (1 - left_lid_droop * 0.8) * (1 - left_lid_closer) * (1 - blink)
	%upper_right_neutral = (1 - right_lid_droop * 0.8) * (1 - right_lid_raiser) * (1 - right_lid_closer) * (1 - blink)
	%upper_left_neutral = (1 - left_lid_droop * 0.8) * (1 - left_lid_raiser) * (1 - left_lid_closer) * (1 - blink)
	%upper_right_lowerer = right_lid_closer + blink * (1 - right_lid_closer)
	%upper_left_lowerer = left_lid_closer + blink * (1 - left_lid_closer)
	%lower_right_raiser = right_lid_closer + blink * 0.5 * (1 - right_lid_closer)
	%lower_left_raiser = left_lid_closer + blink * 0.5 * (1 - left_lid_closer)
	%lower_right_neutral = (1 - right_lid_closer) * (1 - 0.5 * blink) * (1 - right_lid_tightener * 0.5) * (1 - right_cheek_raiser * 0.25)
	%lower_left_neutral = (1 - left_lid_closer) * (1 - 0.5 * blink) * (1 - left_lid_tightener * 0.5) * (1 - left_cheek_raiser * 0.25)
	%lower_right_lowerer = 0
	%lower_left_lowerer = 0
	%BU03L = left_lid_tightener
	%BU03R = right_lid_tightener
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
	%AU42a = blink
	%AU42L = left_lid_droop
	%AU42R = right_lid_droop
	%AU16 = lower_lip * lower_lip * 0.25 * (%right_lip_suppressor + %left_lip_suppressor) * (1 - 0.5 * (%AU27R + %AU27L))
	%mouth = %AU27R * 0.5 + %AU27L * 0.5 + %AU22R * 0.35 + %AU22L * 0.35 + %AU18R * 0.25 + %AU18L * 0.25 + %AU25R * 0.35 + %AU25L * 0.35 + %AU32 * 0.5 + %AU12AU25 + %AU16 * 0.4
	%SH03 = brow_h
	%SH06 = cheek_depth
	%SH09 = cheek_fat_max
	%SH10 = cheek_fat_min
	%SH11 = chin_butt
	%SH13 = chin_width
	%SH15 = chin_height
	%SH23 = face_d_min
	%SH24 = face_d_max
	%SH28 = head_height
	%SH29 = head_w_min
	%SH30 = head_w_max
	%SH36 = neck_size
	%SH38 = ears_angle
	%SH42 = ears_height
	%SH45 = eyes_ang_min
	%SH46 = eyes_ang_max
	%SH48 = eyes_height
	%SH52 = jaw_depth
	%SH56 = lowlip_size
	%SH58 = uplip_size
	%SH59 = mouth_w_min
	%SH60 = mouth_w_max
	%SH61 = mouth_h_min
	%SH62 = mouth_h_max
	%SH64 = mouth_depth
	%SH65 = nose_w_min
	%SH66 = nose_w_max
	%SH67 = nose_h_min
	%SH68 = nose_h_max
	%SH70 = nose_angle
	%SH72 = nose_d_max
	%SH74 = nost_height
	%SH76 = nost_width
	%SH77 = nose_tip
	%SH78 = hairline_puff
	%SH79 = cigar_mouth
}
$bodygroup "Uniform"
{
	studio "Military_male_Body_Mopp.smd"
}
$bodygroup "Gloves"
{
	studio "Military_accessories_Gloves.smd"
}
$bodygroup "Cloth Helmet"
{
	studio "Militray_Body_Mopp_acces_Helmet01.smd"
	studio "Militray_Body_Mopp_acces_Helmet02.smd"
}
$bodygroup "Holster"
{
	studio "Military_accessories_holster.smd"
}


$surfaceprop "flesh"

$contents "solid"

$illumposition -0.021 0.498 34.768

$eyeposition 0 0 70

$opaque

$cdmaterials "models\JF\Humans\Military_National_Guard\"
$cdmaterials "models\JF\Humans\Military_National_Guard\Base_Male\"
$cdmaterials "models\humans\male\"

$texturegroup "skinfamilies"
{
	{ "Base_M_D"        }
	{ "Base_M_D2"       }
	{ "Base_M_03_D"     }
	{ "Base_M_04_D"     }
	{ "Base_M_05_D"     }
	{ "Base_M_06_D"     }
	{ "Base_M_07_D"     }
	{ "Base_M_07_D_Alt" }
	{ "Base_M_08_D"     }
	{ "Base_M_09_D"     }
	{ "Base_M_10_D"     }
	{ "Base_M_11_D"     }
	{ "Base_M_12_D"     }
	{ "Base_M_13_D"     }
	{ "Base_M_14_D"     }
	{ "Base_M_15_D"     }
	{ "Base_M_16_D"     }
	{ "Base_M_17_D"     }
	{ "Base_M_18_D"     }
	{ "Base_M_18_D_Alt" }
	{ "Base_M_19_D"     }
	{ "Base_M_20_D"     }
	{ "Base_M_21_D"     }
	{ "Base_M_22_D"     }
	{ "Base_M_23_D"     }
	{ "Base_M_24_D"     }
}

$attachment "eyes" "ValveBiped.Bip01_Head1" 3.58 -4.59 -0.02 rotate 0 -80 -90
$attachment "mouth" "ValveBiped.Bip01_Head1" 0.8 -5.8 -0.15 rotate 0 -80 -90
$attachment "anim_attachment_RH" "ValveBiped.Anim_Attachment_RH" 0 0 0 rotate -89.92 -90 0
$attachment "anim_attachment_LH" "ValveBiped.Anim_Attachment_LH" 0 0 0 rotate -89.92 -90 0
$attachment "anim_attachment_head" "ValveBiped.Bip01_Head1" 0 0 0 rotate -89.92 -90 0
$attachment "forward" "ValveBiped.forward" 0 0 0 rotate 0 0 0
$attachment "neck" "ValveBiped.Bip01_Neck1" 3 -4 0 rotate 0 -90 -90

$cbox 0 0 0 0 0 0

$bbox -10.912 -27.894 -4.779 9.917 27.852 74.314

$hboxset "default"
$hbox 3 "ValveBiped.Bip01_Pelvis" -7.5 -7 -7.5 7.5 12 3.5
$hbox 2 "ValveBiped.Bip01_Spine1" 2.09 -4.3 -7.7 6.65 7.7 7.8
$hbox 2 "ValveBiped.Bip01_Spine4" -8.85 -1.92 -7.56 5.05 7.08 7.44
$hbox 1 "ValveBiped.Bip01_Head1" -1.85 -5.7 -3.25 7.65 3.3 3.25
$hbox 5 "ValveBiped.Bip01_R_UpperArm" -2.45 -4.23 -3.5 15.58 2.77 3.5
$hbox 5 "ValveBiped.Bip01_R_Forearm" -3.1 -2.82 -1.81 11.9 2.18 3.19
$hbox 5 "ValveBiped.Bip01_R_Hand" -2.92 -1.98 -2.66 5.18 2.04 2.87
$hbox 4 "ValveBiped.Bip01_L_UpperArm" -0.89 -3.84 -3 14.11 4.16 3
$hbox 4 "ValveBiped.Bip01_L_Forearm" -0.92 -2.53 -3.41 11.08 2.47 1.59
$hbox 4 "ValveBiped.Bip01_L_Hand" -2.26 -1.74 -2.87 5.19 1.99 2.68
$hbox 7 "ValveBiped.Bip01_R_Thigh" -3 -3 -4.5 17 5 4.5
$hbox 7 "ValveBiped.Bip01_R_Calf" -3.48 -2.5 -4.64 20.629999 4.5 2.4
$hbox 7 "ValveBiped.Bip01_R_Foot" -3.39 -4.31 -4.39 9.42 4.59 1.05
$hbox 6 "ValveBiped.Bip01_L_Thigh" -1 -3 -4 19 5 4
$hbox 6 "ValveBiped.Bip01_L_Calf" -3.32 -3.5 -2.76 20.629999 3.5 4.64
$hbox 6 "ValveBiped.Bip01_L_Foot" -4.37 -5.16 -1.69 9.42 4.62 4.38
$skipboneinbbox

$definebone "ValveBiped.Bip01_Pelvis" "" -0.000005 -0.533615 38.566917 0 0 89.999989 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_Spine" "ValveBiped.Bip01_Pelvis" 0.000005 3.345127 -2.9819 4.944225 89.999989 89.999989 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_Spine1" "ValveBiped.Bip01_Spine" 4.018314 0 0 0 -1.675443 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_Spine2" "ValveBiped.Bip01_Spine1" 3.518536 0.000001 0 0 5.748831 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_Spine4" "ValveBiped.Bip01_Spine2" 8.942631 0 0 0 11.120883 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Clavicle" "ValveBiped.Bip01_Spine4" 2.033352 1.000772 -1.937609 73.71203 168.618779 -95.596496 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_UpperArm" "ValveBiped.Bip01_R_Clavicle" 6.028141 -0.000015 -0.000003 -0.462085 -33.623823 93.935243 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Forearm" "ValveBiped.Bip01_R_UpperArm" 11.69253 0 -0.000008 -0.000046 -3.459064 0.000001 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Hand" "ValveBiped.Bip01_R_Forearm" 11.481689 -0.000001 0.000004 6.108023 2.532072 -89.664285 0 0 0 0 0 0
$definebone "ValveBiped.Anim_Attachment_RH" "ValveBiped.Bip01_R_Hand" 2.421064 -1.710655 0.000001 0.000002 -89.999955 -89.999989 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Thigh" "ValveBiped.Bip01_Pelvis" 3.890451 -0.000004 -0.000003 2.970156 -89.700792 -89.999989 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Calf" "ValveBiped.Bip01_L_Thigh" 17.848125 0 0 0 1.95952 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Foot" "ValveBiped.Bip01_L_Calf" 16.525206 0 0 -2.336637 -61.400341 -1.599412 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Thigh" "ValveBiped.Bip01_Pelvis" -3.890451 0.000004 0.000007 2.9705 -90.299349 -89.999989 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Calf" "ValveBiped.Bip01_R_Thigh" 17.848146 0 0.000001 0 1.958771 0 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Foot" "ValveBiped.Bip01_R_Calf" 16.525225 0 0 2.336464 -61.400006 2.212247 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_Neck1" "ValveBiped.Bip01_Spine4" 3.30727 0 0 0 22.94571 179.999841 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_Head1" "ValveBiped.Bip01_Neck1" 3.593716 0.000008 0 -0.000057 23.295726 0 0 0 0 0 0 0
$definebone "ValveBiped.forward" "ValveBiped.Bip01_Head1" 1.999962 -2.999998 0 0 -75.999993 -89.999989 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Clavicle" "ValveBiped.Bip01_Spine4" 2.033344 1.00077 1.937659 -73.711798 168.619271 91.480596 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_UpperArm" "ValveBiped.Bip01_L_Clavicle" 6.028144 -0.000015 0 2.738855 -33.527968 -90.50515 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Forearm" "ValveBiped.Bip01_L_UpperArm" 11.692558 0 0.000008 -0.000014 -3.45906 -0.000004 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Hand" "ValveBiped.Bip01_L_Forearm" 11.481678 0 -0.000015 -6.108475 2.532072 90.136743 0 0 0 0 0 0
$definebone "ValveBiped.Anim_Attachment_LH" "ValveBiped.Bip01_L_Hand" 2.67609 -1.712437 -0.000002 -0.000002 90.000003 90.000043 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger3" "ValveBiped.Bip01_L_Hand" 3.942335 0.04678 -0.431442 4.201386 -46.446656 -8.88165 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger31" "ValveBiped.Bip01_L_Finger3" 1.539097 -0.00001 -0.000002 0.25553 -14.197668 0.000004 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger32" "ValveBiped.Bip01_L_Finger31" 1.196327 0.000008 0.000003 0.421748 -24.683129 0.000015 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger2" "ValveBiped.Bip01_L_Hand" 3.88369 -0.046764 0.431443 1.250767 -33.682248 4.921827 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger21" "ValveBiped.Bip01_L_Finger2" 1.71958 -0.000004 0.000001 0.316054 -20.997567 0.000009 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger22" "ValveBiped.Bip01_L_Finger21" 1.209175 -0.000004 0 0.17671 -12.398743 0.000006 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger1" "ValveBiped.Bip01_L_Hand" 3.859873 -0.137936 1.332466 -2.449391 -30.46514 20.308432 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger11" "ValveBiped.Bip01_L_Finger1" 1.719442 0.000004 0.000003 0.233446 -20.798831 0.000005 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger12" "ValveBiped.Bip01_L_Finger11" 1.099667 0.000006 -0.000006 0.148766 -13.999092 -0.000002 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger0" "ValveBiped.Bip01_L_Hand" 0.806049 -0.348919 1.321259 -38.931805 -45.223956 -69.147667 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger01" "ValveBiped.Bip01_L_Finger0" 1.78978 0.000001 0.000002 0.423196 13.093426 0.000015 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger02" "ValveBiped.Bip01_L_Finger01" 1.206993 -0.000001 0.000004 0.645499 20.79036 0.000005 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger4" "ValveBiped.Bip01_L_Hand" 3.859707 -0.142391 -1.191973 8.719846 -50.413018 -27.452933 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger41" "ValveBiped.Bip01_L_Finger4" 1.312553 0.000002 0 0.553731 -25.194049 0.000007 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Finger42" "ValveBiped.Bip01_L_Finger41" 0.729359 0.000009 -0.000001 0.28479 -13.997275 0.000014 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger4" "ValveBiped.Bip01_R_Hand" 3.859667 -0.132572 1.193108 -9.083959 -50.365347 27.452699 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger41" "ValveBiped.Bip01_R_Finger4" 1.312553 0.000004 -0.000001 -0.683641 -25.191333 0.000009 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger42" "ValveBiped.Bip01_R_Finger41" 0.729359 -0.000001 0.000001 -0.351436 -13.995655 0.000002 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger3" "ValveBiped.Bip01_R_Hand" 3.942289 0.050323 0.431042 -4.543838 -46.421319 8.880785 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger31" "ValveBiped.Bip01_R_Finger3" 1.539104 0.000002 0 -0.335407 -14.196219 -0.000002 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger32" "ValveBiped.Bip01_R_Finger31" 1.196323 0.000002 0.000001 -0.553647 -24.680754 -0.000005 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger2" "ValveBiped.Bip01_R_Hand" 3.883646 -0.050331 -0.431043 -1.512837 -33.672474 -4.921996 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger21" "ValveBiped.Bip01_R_Finger2" 1.71957 -0.000008 0 -0.456872 -20.995243 -0.000004 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger22" "ValveBiped.Bip01_R_Finger21" 1.209183 -0.000008 0 -0.255594 -12.397421 -0.000002 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger1" "ValveBiped.Bip01_R_Hand" 3.859821 -0.148949 -1.331281 2.20973 -30.481437 -20.306712 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger11" "ValveBiped.Bip01_R_Finger1" 1.719419 0 0.000002 -0.378887 -20.796642 -0.000002 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger12" "ValveBiped.Bip01_R_Finger11" 1.099655 -0.000002 -0.000002 -0.241267 -13.998059 -0.000009 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger0" "ValveBiped.Bip01_R_Hand" 0.806017 -0.359829 -1.318335 38.595442 -45.490327 68.995573 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger01" "ValveBiped.Bip01_R_Finger0" 1.78978 -0.00001 -0.000002 -0.361031 13.095247 0.000019 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Finger02" "ValveBiped.Bip01_R_Finger01" 1.206997 0.000002 0 -0.551086 20.792921 0.000012 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_R_Toe0" "ValveBiped.Bip01_R_Foot" 6.879443 -0.000001 0 -0.16908 -33.482137 -4.660042 0 0 0 0 0 0
$definebone "ValveBiped.Bip01_L_Toe0" "ValveBiped.Bip01_L_Foot" 6.87943 -0.000002 0 -0.169079 -33.482141 -0.418202 0 0 0 0 0 0

$bonemerge "ValveBiped.Bip01_Pelvis"
$bonemerge "ValveBiped.Bip01_Spine"
$bonemerge "ValveBiped.Bip01_Spine1"
$bonemerge "ValveBiped.Bip01_Spine2"
$bonemerge "ValveBiped.Bip01_Spine4"
$bonemerge "ValveBiped.Bip01_R_Clavicle"
$bonemerge "ValveBiped.Bip01_R_UpperArm"
$bonemerge "ValveBiped.Bip01_R_Forearm"
$bonemerge "ValveBiped.Bip01_R_Hand"
$bonemerge "ValveBiped.Bip01_Neck1"
$bonemerge "ValveBiped.Bip01_Head1"


$sectionframes 30 101

$ikchain "rhand" "ValveBiped.Bip01_R_Hand" knee 0.707 0.707 0
$ikchain "lhand" "ValveBiped.Bip01_L_Hand" knee 0.707 0.707 0
$ikchain "rfoot" "ValveBiped.Bip01_R_Foot" knee 0.707 -0.707 0
$ikchain "lfoot" "ValveBiped.Bip01_L_Foot" knee 0.707 -0.707 0

$sequence "ragdoll" {
	"natguard_mopp_01_od_anims\ragdoll.smd"
	activity "ACT_DIERAGDOLL" 1
	fadein 0.2
	fadeout 0.2
	fps 30
	ikrule "rhand" release contact 0 fakeorigin 0 0 0 fakerotate 0 0 0 floor 0 height 0 radius 0 range 0 0 100 100 target 0
	ikrule "lhand" release contact 0 fakeorigin 0 0 0 fakerotate 0 0 0 floor 0 height 0 radius 0 range 0 0 100 100 target 1
	ikrule "rfoot" release contact 0 fakeorigin 0 0 0 fakerotate 0 0 0 floor 0 height 0 radius 0 range 0 0 100 100 target 2
	ikrule "lfoot" release contact 0 fakeorigin 0 0 0 fakerotate 0 0 0 floor 0 height 0 radius 0 range 0 0 100 100 target 3
}

$includemodel "m_anm.mdl"
$includemodel "m_gst.mdl"
$includemodel "m_pst.mdl"
$includemodel "m_shd.mdl"
$includemodel "m_ss.mdl"

$collisionjoints "natguard_mopp_01_od_physics.smd"
{
	$mass 100
	$inertia 10
	$damping 0
	$rotdamping 4
	$rootbone " "


	$jointmassbias "ValveBiped.Bip01_R_Thigh" 0.8
	$jointconstrain "ValveBiped.Bip01_R_Thigh" x limit -12 12 0
	$jointconstrain "ValveBiped.Bip01_R_Thigh" y limit -12 20 0
	$jointconstrain "ValveBiped.Bip01_R_Thigh" z limit -79 24 0

	$jointmassbias "ValveBiped.Bip01_R_Calf" 1.2
	$jointrotdamping "ValveBiped.Bip01_R_Calf" 3
	$jointconstrain "ValveBiped.Bip01_R_Calf" x limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_R_Calf" y limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_R_Calf" z limit 0 116 0

	$jointmassbias "ValveBiped.Bip01_L_Thigh" 0.8
	$jointconstrain "ValveBiped.Bip01_L_Thigh" x limit -12 12 0
	$jointconstrain "ValveBiped.Bip01_L_Thigh" y limit -20 12 0
	$jointconstrain "ValveBiped.Bip01_L_Thigh" z limit -79 24 0

	$jointmassbias "ValveBiped.Bip01_L_Calf" 1.2
	$jointrotdamping "ValveBiped.Bip01_L_Calf" 3
	$jointconstrain "ValveBiped.Bip01_L_Calf" x limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_L_Calf" y limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_L_Calf" z limit 0 116 0

	$jointmassbias "ValveBiped.Bip01_L_Foot" 0.75
	$jointrotdamping "ValveBiped.Bip01_L_Foot" 7
	$jointconstrain "ValveBiped.Bip01_L_Foot" x limit -10 22 0
	$jointconstrain "ValveBiped.Bip01_L_Foot" y limit -19 25 0
	$jointconstrain "ValveBiped.Bip01_L_Foot" z limit -17 24 0

	$jointmassbias "ValveBiped.Bip01_Spine2" 1.6
	$jointrotdamping "ValveBiped.Bip01_Spine2" 12
	$jointconstrain "ValveBiped.Bip01_Spine2" x limit -30 30 0
	$jointconstrain "ValveBiped.Bip01_Spine2" y limit -16 16 0
	$jointconstrain "ValveBiped.Bip01_Spine2" z limit -20 15 0

	$jointmassbias "ValveBiped.Bip01_L_UpperArm" 0.8
	$jointrotdamping "ValveBiped.Bip01_L_UpperArm" 16
	$jointconstrain "ValveBiped.Bip01_L_UpperArm" x limit -40 50 0
	$jointconstrain "ValveBiped.Bip01_L_UpperArm" y limit -55 32 0
	$jointconstrain "ValveBiped.Bip01_L_UpperArm" z limit -80 25 0

	$jointmassbias "ValveBiped.Bip01_L_Forearm" 1.8
	$jointconstrain "ValveBiped.Bip01_L_Forearm" x limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_L_Forearm" y limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_L_Forearm" z limit -120 -6 0

	$jointmassbias "ValveBiped.Bip01_Head1" 1.5
	$jointrotdamping "ValveBiped.Bip01_Head1" 8
	$jointconstrain "ValveBiped.Bip01_Head1" x limit -50 50 0
	$jointconstrain "ValveBiped.Bip01_Head1" y limit -20 20 0
	$jointconstrain "ValveBiped.Bip01_Head1" z limit -26 30 0

	$jointmassbias "ValveBiped.Bip01_R_UpperArm" 0.8
	$jointrotdamping "ValveBiped.Bip01_R_UpperArm" 16
	$jointconstrain "ValveBiped.Bip01_R_UpperArm" x limit -50 40 0
	$jointconstrain "ValveBiped.Bip01_R_UpperArm" y limit -32 55 0
	$jointconstrain "ValveBiped.Bip01_R_UpperArm" z limit -80 25 0

	$jointmassbias "ValveBiped.Bip01_R_Forearm" 1.8
	$jointconstrain "ValveBiped.Bip01_R_Forearm" x limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_R_Forearm" y limit 0 0 0
	$jointconstrain "ValveBiped.Bip01_R_Forearm" z limit -120 -6 0

	$jointmassbias "ValveBiped.Bip01_R_Hand" 0.6
	$jointrotdamping "ValveBiped.Bip01_R_Hand" 8
	$jointconstrain "ValveBiped.Bip01_R_Hand" x limit -37 30 0
	$jointconstrain "ValveBiped.Bip01_R_Hand" y limit -8 12 0
	$jointconstrain "ValveBiped.Bip01_R_Hand" z limit -35 20 0

	$jointmassbias "ValveBiped.Bip01_L_Hand" 0.6
	$jointrotdamping "ValveBiped.Bip01_L_Hand" 8
	$jointconstrain "ValveBiped.Bip01_L_Hand" x limit -30 37 0
	$jointconstrain "ValveBiped.Bip01_L_Hand" y limit -12 8 0
	$jointconstrain "ValveBiped.Bip01_L_Hand" z limit -20 35 0

	$jointmassbias "ValveBiped.Bip01_R_Foot" 0.75
	$jointrotdamping "ValveBiped.Bip01_R_Foot" 7
	$jointconstrain "ValveBiped.Bip01_R_Foot" x limit -10 22 0
	$jointconstrain "ValveBiped.Bip01_R_Foot" y limit -19 25 0
	$jointconstrain "ValveBiped.Bip01_R_Foot" z limit -17 24 0
}

$collisiontext
{
	animatedfriction 
	{
		"animfrictionmin" "1.000000"
		"animfrictionmax" "1000.000000"
		"animfrictiontimein" "0.800000"
		"animfrictiontimeout" "0.000000"
		"animfrictiontimehold" "0.500000"
	}
	editparams 
	{
		"rootname" "valvebiped.bip01_pelvis"
		"totalmass" "60.000000"
		"jointmerge" "ValveBiped.Bip01_Pelvis,ValveBiped.Bip01_Spine1"
	}
}
