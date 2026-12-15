## ACTIVE TRAIN V06 — FREIGHT PROPS AND LOGICAL TRACK SYSTEM DONE AS DESIGN SOURCES

Useraskedwagon+EMPTYplatform+SEPARATEcyberpunkcontainerandlogicaltrackconnections/forks/gentlecurves/gradesforlongtrain. ask_userselectedCOVEREDFREIGHT(notpassenger). Userthen"Дальше". BuiltactualBlenderV06sources. Threeindependentcargoassets:gr_freight_wagon_v06(~29.3mbody,32.3mnominalcouplingports,6.71mmaxwidth,top7.91maboverail),gr_freight_platform_empty_v06(deck27.6x7.2m,top2.25m,connectedboltedendguardrails,2bogies),gr_cargo_container_24m_v06(customNOTISO,nominal24x5.2x5.3m,actualprotrusions24.49x5.77x5.375m). Containerseparateoriginbottomcenter,place(0,0,2.25)onplatform;locksX±11.8Y±2.4,sideclearancetoprotuberances~.715m. Wagonsealedroofends/jambsclosed,2pivotbogiespervehicle;noNOtracksinvehicles. Couplingaxis1.13m.

27trackmodules:straight12/24m,expansion.5m,L/RarcsR600/R1200at1.5/3deg,24mclothoidin/outL/Rbothradii;2percentgradesup/downentry/constant/exit24m,crest/sag48m. NewmoduleoriginSTARTPORTZrailTOP(unlikelegacy12moriginCENTERports±6m!). Portsposition/yaw/pitch/curvatureJSON+CSV. EXAMPLE_ROUTESchecksall4quantities<1e-8. Recommendedtrackcenters12m,sweptbodyanalyticclear gap~3.86m. Standalone8mpier. 6staticMUTUALLYEXCLUSIVEswitchstates:Lstraight/diverge,Rstraight/diverge,Yleft/right.180msegmentedtransferbed,activecurvedrouteR1350min,endheading±6.62deg,endseparation10.387m;onlyONEactivebeam,NOTsoliduntraversableYintersection. Switchgameactuator/LuaNOTdone,largeproposed180mspanNOTuserapprovedstandard. CURRENT_SWITCH_STATE_PORTS.jsonhasactiveANDblockedexits. TOTAL37newsourcecollectionsconfirmedreload,preservedwithfakeusers.

CRITICALCOMPATIBILITY: canonicalV05rigidloco4fixedcassettesNOTcurve-ready. SeparateFIT_ONLY_LOCO_ARTICULATED_R600_PREVIEWcopyhascassetteyaw±1.293deg/lateral±67.7mm(bodydatum+.084979m),proposedtransversetravel±120mm. FrontplowinnerlipsoncopyONLYopenedfromhalfwidth1.3to1.5m(copy-on-write),canonicalV05blendhashverifiedUNCHANGED. CURRENT_CURVE_FIT_QA:34evaluatedlowermeshesvsR600STRUCTURALbeamsurfaceBVH0intersections. GUIDEWear/tirecontact,verticalsuspension/dynamiccouplings/fullswitchtraversalNOTvalidated,nativegameNOTRUN. FIT_ONLYneverexportwithprops. DoNOTtelluseroldrigidlocoautomaticallyrunsaroundcurves. Originalcharacters21SMDhashesalsoverifiedunchangedincluserholster.

Persistentgalleryprojects/cyberpunk_monorail/preview_v06.html7realrenders+interactiveSVGrouteexplainer(~252KB),FREIGHT_AND_NETWORK_V06.md,NETWORK_QA_V06.json. Presenteduser. Rawcurrent/var/tmp/gr_train_v06/freight_and_track_kit_v06.blendandexplicitCURRENT_*reports,TRACK_MODULES/EXAMPLE_ROUTES/SWITCH_ROUTES/FREIGHT_QA/NETWORK_QA. THEREAREOLDPARTIALV06FILESINTHESAMEVAR_TMPFOLDERfromstoppedearlierwork(R800,MODULE_CATALOG,olderblends/renders,etc),NOTcurrentandNOTpublished. Current7rendernames01_full_freight_consist,02_closed_freight_wagon,03_empty_platform,04_separate_container,05_gentle_curve_and_transitions,06_gentle_transfer_switch,07_grade_transitionsONLY. AttemptedextraR600beautyrendersyncgotextremelyslowandwasSTOPPED;DONOTCLAIM8threnderexists. ActualBVHQAandsavedcopyDONEseparatelywithout8thrender.

Scriptsdesign_monorail_network_v06.py->build_freight_and_track_v06.py->audit_freight_track_v06.py->curve_fit_monorail_v06.py. Auditclosesroof/jambsandconnectsplatformendguards,reloads37collections,measuredbounds. Lastcurvefitjobfinishedsavewithoutbeautyrender. FullDESIGNsourceZIP gr_freight_and_monorail_design_sources_v06.zip includescompleteblend,metadata,reports,7renders,preview,scripts+V05input(~5.84MB),ZIPtestPASS. NOTCOMPILE-READYSOURCENATIVEADDON:noUV/VTF/VMT/LOD/VPhysics/QC-SMDnativeyet. DoNOTpresentitassuch. GitHubnewdirprojects/cyberpunk_monorail/v06onbranchprops/cyberpunk-monorail-v01;receiptbackup/CYBERPUNK_MONORAIL_V06_PUBLICATION.jsonforcommit/hashes. Mainremainsunchanged. Nextuserfeedbackorproductionprep;needimplementarticulationiffunctionaltrainasked,butcurrentrequestisPROPS.

---

## ACTIVE TRAIN V05 — STRUCTURAL CAB SUPPORT + REAL RAILINGS/STAIRS

UserflaggedV04cab"какбудтовиситввоздухе";assistantacknowledgedmissingvisualsupportandpromisedbox/frameconnection. Useradded"Ипериланормальныесделайилестницынормальные". V05actualgeometrybuiltfromcanonicalV04:deepcabplinthbottom1.86top3.20mconnectedtoframeandcabfloor;longitudinalbearingbeams/webs/covers/bolts;walkways1.12mwideonoutriggersandtriangulargussets;rearcrossplatform. Connectedguardrailsheight1.10m,maxnominalpostspacing1.45m,basemountplates+bolts,midrails,toeboards;railsbreakONLYatdoorroute. TwoEXTERNALflights7stepseach,rise.16going.28width1m,bothapproachsameentrylanding2.16x1.12m,Z3.32fromwalkwayZ2.20. Realstringers/crossmembers/slattedtreads/nonslipnosing;landingpostsandbraces. OldoutwarddoorblockingwalkwayREMOVED,newslidingdoorparkedforward,clearentrynominal1.4x2.3m,guarddoesNOTcrossopening.

INTERNALstairreplacedbyquarter-turn2x5steps,rise.177going.23width1m,intermediate1.2x1.1mZ4.205,exitoperatorbridgeZ5.09. Oldbridgefloorreplacedwithnotchedsections,stairsdonotendinsideafloorslab. Actualm07V35standingcopyonentrylandingwitharmsdownviaread-onlybind/weightsfitfunction,scale1:1. Existingm07seatedproofshowsincutaway. FIT_ONLYmeshesneverexportwithtrain. All21characterSMDhashesrecheckedunchanged,inclcanonicaluserholster. ApprovedV03hullandV04consoles/seatsunchanged,6sourcecollectionsremainindependent,railNOTpartofloco.

Source/var/tmp/gr_train_v05/cyberpunk_monorail_access_v05.blend;5rawJPEGs/renders;ACCESS_QA.json. Persistentprojects/cyberpunk_monorail/preview_v05.html,ACCESS_V05.md,ACCESS_QA_V05.json. Buildscript scripts/structure_and_access_monorail_v05.pyusesDIRECTdataAPIboxes/cylinders(important:initialopsvariantgotverySLOWandwasstopped,nodeliverablefromit). Finaljobfinishedbeforepublication. FinalscriptloadsV04notpartialV05andbuildsallfromscratch. HTMLdenoise6,rawrendersno. NewGitHubdirectoryv05onbranchprops/cyberpunk-monorail-v01,receiptbackup/CYBERPUNK_MONORAIL_V05_PUBLICATION.json. Main/character/holster/emblemsunchanged. NOengineeringcertification,NOwalkthrough/game/nativecompileracceptance;stillrequiresSourceUV/materials/LOD/VPhysics/QC-SMDandactualplayerpathvalidation.

---

## ACTIVE TRAIN V04 — USER REJECTED V03 CAB FURNITURE; REBUILT USING ACTUAL V35 CHARACTERS

User: "А вот халтурить в кабине не надо...терминал нормальный...сидушку адекватную...возьми тех персонажей тело что делали". RemovedV03twoboxconsoles/chairs. Builtsharedthinworktop/hollowkneepockets,tiltedterminals,keycaps,traction/brakelevers,toggles,backupgauges,pedals;properseatwithslides/scissorsuspension/bolsters/lumbar/back/headrest/armrests/adjustmenthandles. ExternalapprovedV03hullUNTOUCHED,separatebeampropspreserved.

READONLYactualcanonicalV35SMDmale04/07/09army/svc: body.smdALWAYSON +body_of.smdOVERLAY +lo_jb_std/head/hand_glove/belt/holster. IMPORTANTbody_ofaloneISNOTfulltorso;firsttestcaughtandcorrected,finalfitincludesbody.smd. 21SMDhashesverifiedbefore/after,charactersandcanonicaluserholsterNOTMODIFIED. Standingmeshheightsm041.8395,m071.8286,m091.8340m. Posedactualm07andm09copieswithValveBipedbinds+weightsat1:1/.0254mSU,NOrescale. Finalproofcutaway03showsFULLmale07seated(notgenericmannequin),m09measured/posedbutrenderhidden. FitcopieseparatecollectionFIT_ONLY_V35_CHARACTERS_NOT_TRAIN_EXPORTmustNOTbeexportedwithtrain. Eyeproxy6.4165maboverail,bridgefloor5.09m=>1.3265mabovefloor;seatcushiontop5.5975m,footmeshmin5.1242m. Approxfitonly,noanimation/collision/nativeacceptance. Bodyhashdifferentfacesdueheaders/materials,donotclaimbyteidenticalbodyfiles.

Source /var/tmp/gr_train_v04/cyberpunk_monorail_cab_v04.blend;4rawrenders /var/tmp/gr_train_v04/renders,fitreportCAB_FIT_QA.json. Persistentprojects/cyberpunk_monorail/preview_v04.html(4images~502KB)shownuserandCAB_FIT_QA_V04.json. HTMLpreviewlightcv2denoise7;rawrendersunchanged. Scriptsrefine_monorail_cab_v04.pythenverify_monorail_cab_v04.py(secondcorrectsfullbody+screenUVandcutawayhides). BuildsDONE. Worktreebranchprops/cyberpunk-monorail-v01;newGitHubdirprojects/cyberpunk_monorail/v04,receiptbackup/CYBERPUNK_MONORAIL_V04_PUBLICATION.jsonforcommit. MainUNCHANGED. NofinalUV/LOD/VPhysics/QC/SMDyet,noStudioMDL/game. NextcontinueproperSourceprepwithwalkablecabcollisionandexcludeFIT_ONLYmeshes;waituserfeedbackoncabifany.

Spacepressure:losslesslygzipped6oldgenerateddesignlogs(v04_renders,v03_renders,v04_final_renders,v02_build,v02_fit,v02_final);nocharactersourcechanges. Keeplargeoutputs/var/tmp,homequota~1MBfree. Neverdeleteborrowedgitobjects.

---

## ACTIVE TRAIN V03 — USER APPROVED V02 SILHOUETTE, FIRST DETAIL PASS DONE

UserpraisedV02("Во красота...хайпово,круто"),asked+10–15cmheight,and2OR4lowerarmourcoversperside(undecided). Assistantrecommended2longand+15cm. Userthen"Начинай более детальную проработку". ImplementedV03:upperhull+150mm,guideway/chassisunchanged,2longskirtsPERsidewithsmallerinspectionhatchesunderneathstill4drivecassettes. PreserveapprovedV02long45mfacetedhullandintegratedcab. Count2isassistantinterpretationNOTexplicituservote,canreviseifasked.

RealBlendergeometryadded:deepfrontgrillewithbars/posts/hexbolts,protectedheadlamps,nosecentralaccessspine,wearplatesandrecoverypoints/remotecamerahousings;sidepanelhinges/handles/seals/numbers/bolts,coolantvalves/cleats;roofrotors/guards/frames/servicehatches/aerial. Cabinoperatorbridgefloor5.09mabovebeamwith10stepsfromentryfloor3.32m,seats/consolesraised1.74mtowindoweyeheight,3monitorswithPACKEDLOCALPNGstaticinstrumentart,buttons/throttles/doorgrab/handrail/openentrydoor. InstrumentartstaticdecorativeNOTfunctionalcameras/telemetryorLua. PreviewmaterialsproceduralroughnessarenotSourceVMT. Geometry863meshobjects46830polygonsbeforetriangulation/optimization. SurfaceBVH5beampositionszerooverlaps,NOTVPhysicsacceptance. NoLOD/finalUV/VTF/VMT/collision/QC/SMDyet,StudioMDL/gamenotrun.

Source /var/tmp/gr_train_v03/cyberpunk_monorail_detail_v03.blend. Sixrawrenders /var/tmp/gr_train_v03/renders. Persistentpreviewprojects/cyberpunk_monorail/preview_v03.html,DETAIL_V03.md,DETAIL_QA_V03.json. Scriptsdetail_cyberpunk_monorail_v03.py thencreate_monorail_display_art_v03.py thenfinish_monorail_cab_v03.py(finalfixeswallmonitorUVmirroring). Render2threads1200x760Cycles32samplesexterior48interiorwithoutdenoise. Lastfinisherjobcompletedsuccessfullybeforepublication. GitHubbranchprops/cyberpunk-monorail-v01,nextdirectoryprojects/cyberpunk_monorail/v03. Readbackup/CYBERPUNK_MONORAIL_V03_PUBLICATION.jsonforcommit. Main/characters/holster/emblemsunchanged. Home~fewhundredKBfree,use/var/tmpforlargefiles. DoNOTcallthiscompile-ready;nexttechnicalphaseUV/baking/LODs/walkablecabcollisionQC/SMDseparateprops.

---

## TRAIN V02 — USER REJECTED V01 BODY/CAB; NEW ANGULAR HULL

ACTIVE: userexplicitlydislikesV01cabandroundbody;likesfacetedfrontcloseupuploads/image-10.pngandwantsWHOLEbodybasedonthatmassivefront,giantANDlong. Repeatsuploads/alex-nice-001-train-ba-sm.jpgsnowreference. V01NOTAPPROVED. V02builtactualnewBlendergeometry /var/tmp/gr_train_v02,script scripts/blockout_cyberpunk_monorail_v02.py. Cylinders/ringsremoved,continuousfacetedarmourhull,tallslopedshoulders,flatcoolingroof,bodyheight8.13maboverail,length45.02mincludingcouplers. Cabintegratedrearnotraisedhut,actualentry/floor/simpleinteriorretained;windows/controlsneedplanningandarenotgame-ready. Width~6.88mincludinghandrail;lengthmodifiedin3Dworldcoordinatesnotimage. Sixindependentpropcollectionsremain,railNOTpartoflocomotive,assemblyinstancesonly. BVHsurfacecheckbeam5positionsnointersectionsNOTcollisionacceptance. FinalUV/LOD/VPhysics/QC/SMDnotdone. NoStudioMDL/game. V02appearanceawaitinguserfeedback.

Persistentgallery projects/cyberpunk_monorail/preview_v02.html shownuser;3mainrealrenderviews. REVISION_V02.md and BLOCKOUT_QA_V02.json persistent. Fullblend/raw5renders/var/tmp/gr_train_v02andGitHubproject/v02. Worktreebranchprops/cyberpunk-monorail-v01,mainunchanged. Readbackup/CYBERPUNK_MONORAIL_V02_PUBLICATION.jsonforcommit. DonotrerunV01publisher. Oldcharacter/holster/emblemsunchanged. Homealmostfull(~0.45MB),largeoutputsuse/var/tmp.

---

## ACTIVE NEW PROJECT — CYBERPUNK MONORAIL TRAIN V01 BLOCKOUT

GitHub SSH access was temporarily denied; supplied EXISTING PUBLIC key only, userrestoreddeploykey. SSH read,pushdryrunthenactualNEWbranchpushpassed. RepoDrStrasse/GroennerlandBackUpRepo. Newbranch props/cyberpunk-monorail-v01 committed 8e11dcbcd7403f1beaf05eb430288eb714bc5c7b;remoteheadverified,mainunchangedat 59593dc2b9fb60aceea996e8dd1b974f4a2a4710. WorktreeNOWONNEWTRAINBRANCH. Do not forcepush/switch blindly. Receiptbackup/CYBERPUNK_MONORAIL_V01_PUBLICATION.json.

User supplied6refs uploads/alex-nice-001-train-ba-sm.jpg,henry-chervenka-4884-snow.jpg,igor-poberezhnyuk-2.webp,martin-sabran-msabran-maglevtrainprague-conceptresearch2.jpg,occultart-_-2022-10-27-20-12-36-epic-pen-content-surface-display1-copy.jpg,stefano-federico-station-street-1b.jpg. WantsHUGEintimidatingBEAUTIFULcyberpunkhybridBigBoy+diesel/electric,NOTordinarytrainorpairedrails,notnecessarilyultradetailed. Needlocomotive,tworailpropvariantswith/withoutpiers,signals,junctionboxes,relaycabinets;wagons/freightplatformslater. Askedclarifiers:userEXPLICITCORRECTION locomotiveabovemonorailbutLOCO/BEAM/WAGONSARESEPARATEPROPS,neverincludebeamintolocomotive. Userchoseaccessiblecabwithdoorfloor/simpleinterior(machinecompartmentnotrequestedwalkable).

BuiltactualBlenderblockout(notAIimage)andrendered5views. WorkingtitleGR-M1ColossusNOTapproved. LongroundedtwoenergymachineryblocksfromBigBoy,sectionalradiators/sidepipes,frontarmormask/louvres,4guidedpowercassettesencirclingbeam,actualcabbehindwith2seatsconsolesfloorandopenentry. Sixsourcecollectionsidentityroots,assemblyONLYcollectioninstances. Rail2.0mwide1.8mdeep,module12m,withpierheight8m. Locobody~32mL6.5mW7mHABOVEguideway—ALLPROVISIONAL,NOTUSERAPPROVEDDIMENSIONS. OriginZrailrunningtop,+Xtravel,+Zup,BLENDERINMETRES;futureSourceconvert39.37007874SU/m. ActualsurfacetriangleBVHtestloco-vsbeam3positionszerooverlaps,NOTVPhysicsacceptance. Cablayout/dooropeningtrue;glazing/materials/controlssimpleplaceholders. NofinalUV,VTF,VMT,LOD,collision,QCs/SMDyet—awaitsilhouetteapprovalbeforefinalpipeline. NativeStudioMDL/gameNOTRUN. Donotdescribeascompile-readyaddon. Renderslookrough/lowdetailbydesign,onlyfirstmass/architecturestudy.

Persistentproject /home/user/projects/cyberpunk_monorail has BRIEF_V01.md,REFERENCE_MANIFEST.json,BLOCKOUT_QA.json,preview_v01.html,selfcontainedinlineimages~594KB,andcompressedBLEND236978B. Rawsource/renders/var/tmp/gr_train_v01;script scripts/blockout_cyberpunk_monorail_v01.py(finished),publishscriptfinishedoneshotdonotrerun. Present_filepreview_v01.htmlshownuser. Source https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/8e11dcbcd7403f1beaf05eb430288eb714bc5c7b/projects/cyberpunk_monorail. ActualremoteLFSblendbyteshashverifiedSHA decb2e66e3a1395007dd81aec8f5840a494fe3a09dd94a093c67bbce648e2840. CharacterV35,usercanonicalholster,emblemaddonarchivesUNCHANGED. PrioruserholsterislockedDONOTEDIT. Newtrainprojectseparatebranchsopriorusernativecharacterchecksnotdisrupted.

Awaituserfeedbackonblockoutsilhouette/overallstyle. Nextrefineformbasedfeedbackthenbuildactualseparatecompilepropswithproperwalkablecollisioncabandmaterials/LODs/QCs. Donotstartwagonsbeforeuserrefs/types. Homefilesystem~0.7MBfree(!);keepfuturelargeoutputs/var/tmpandGitHubLFS,avoidduplicatingrenders/referenceattachmentslocally. Sharedborrowedgitobjectsdonotdelete.

---

## NEW PARALLEL PROJECT — DEPARTMENT EMBLEM PROPS V1, USER VISUAL REVIEW PENDING

User asked to start separate props, not character modifications, using supplied exactlogos. Clarified via ask_user: chose REAL relief following silhouette without addedplaque, BOTH heights100cm/200cm. FourindependentaddonsFG/ORPO/Gestapo/Komitet,8descriptiveQCs. Sourcesuploads/{FG,ORPO,GESTAPO,KOMITET}_LOGO.png originalRGBA900x1700. Originalalphaalreadycontainscorrectcutsilhouette+blackfields; retainedasthecastbody,notaddedrectangularboard. Preserveallletters/logosincludingexactsourceart,noAIredraw/nochangedfonts. Originalimagebyteexactreferenceincluded. AlphaoutlineandRGBinkcontourstracedOpenCV+shapely,LOD0simplify.85px,3LODs. Extrudedsolidswithfrontbevels/closedbacks,layered18/24/29–32mmdepthfor1m;2mwholegeometrydoubled. Faceimageexactcropresampled1024x2048,mappedtomatchingUV;actualcoloredraisedgeometrynotflatdecal. Intentionaloverlappedclosedsolids,allweldedgeincidence2;Tjunctionsrepaired,zero-widthpixelcornercontactsseparated. Singlerootemblem_root,rigidweights. 1SU=2.54cm;front+X/up+Z/originbacklowercenter. Convexcollision40–60trisintentionalapproximateenvelope(noletterhollows),3LODs~15–23k/9–14k/7–12ktri. Metal/enameltwomaterials,RGBA8888VTF7.2fullmips12/7,noNoMIP/NoLOD. Allsourceassetscomplete. SourcechecksallSMDclosed/outwardpositivevolume/normals/weights/height/permaterialuniqueverts<32768,8QC/4dryrun/8VTFpayloadandmips,hashmanifestandallZIPmembersindependentPASS. NativeStudioMDL/gameNOTRUN;noacceptedclaim. StaticpropQC+$collisionmodel,estimatedmass12/72kg,spawnlistnoLua. Userbuild.pyvalidateshashes,installs/verifiesactualgamematerials,compilesQCs,andchecksMDL/VVD/VTXfreshness+checksumplusPHYpresence,copiesoutputsintoadxon. Needsnativeusertestsinclspawnlist,VPhysics,LOD.

Deliverables4independentcompleteZIPs inNEWcompile/emblems/v1/,notcompile/v35. Each4/3/3/3MB,rawsources/var/tmp/gr_emblems_v1/packages,ZIPs/var/tmp/gr_emblems_v1/archives. Publishedarchivecommit a06cf82ab3c42066b8d153f32bd3a0c0551697fd;allfourrealremoteLFSZIPstreamsSHA256verified. Links/hashesreceiptbackup/DEPARTMENT_EMBLEM_PROPS_V1_PUBLICATION.json. MainREADMEnewsectionseparateproject. V35fullarchive5d7b…pointerANDALLcompile/v35filesverifieduntouchedbythiscommit. Latestcharacterreleasecontinuesuserholsterdd8c…gr44;neverrevertuserholster. Userbusytestingcharacters;don'tmixpropassetsintohumanrelease.

RendersactualSMDshownuser via emblem_props_v1/preview.html,also11jpg(front/3quartereach+FGback+2details). Persistentlocalpreviews/QAin/home/user/emblem_props_v1;largeZIPsonGitHub(avoidhome14MBfreespace). NoBlendernative/gameclaim. Firstvisualversionawaituserfeedback. Sourcebuildersscripts/build_department_emblem_props_v1.py,preview_department_emblem_props_v1.py,package_department_emblem_props_v1.py,emblem_addon_build_tool.py,publish_department_emblem_props_v1.py. Buildersone-shotcompletedDONOTRERUNpublishedfolders. Hostshapely/mapbox_earcutdependenciesin/var/tmp/emblem_deps,sys.pathincluded;hostcv2/scipy/PIL/numpyavailable. Blender4.5.9/t2/Cycles650x78014samplesnodenoise;neutralactualsourceimages,notgeneration. Forfuturechangespreserveexactlogosanduserchosenform/sizes. UserdidNOTapproveappearanceyet.

---

## LATEST — AUTHORITATIVE USER HOLSTER INSTALLED AND PUBLISHED

User rejected assistant holster interpretation/loop edit: "Я сам исправлю кобуру. Я уже всё поправил... Ты просто не то делал." User specifically directed find their 7zip, remember it and replace ALL current holster.smd. GitHub upload had failed; user supplied Drive URL https://drive.google.com/file/d/15OCSoGwGDvfjZ9JuUgSmiCcW4haZ2sWr/view. Drive get_file/download_file succeeded: holster.7z 14385B SHA256ca275fdf5390f36a6c181cde867cf718ef890392496190ca889b7c7fd8955d2e, sole member holster.smd169716B SHA2567db494838d05a92353e1707d845828ddb8ff3c99d5e2e83b98eea1ef010bf9c8,548triangles. This is THE CANONICAL USER HOLSTER. No geometry edits, no fitting/translation/rotation/scaling, no normal/UV/weight changes. Never rerun assistant old holster-loop/inward/4mm builders over it. Latest user shape/position overrides old holster approvals/assistant fixes.

All12active modelsrc/h/{m04,m07,m09}/{army,fg,orpo,sec}/svc/holster.smd replaced with EXACT user vertex lines/triangleorder. ONLYcompatibility adaptation: original target nodes/skeleton header byteexact retained and sole m04_fg_s_pal material renamed to each preexisting targetmaterial. User nodes/parents identical; export unusedbones showtinyroundtripdrift, but allverticesrigidweightedtoSpine bone1 and entireancestorchain{0,1}BINDSEXACTvsuserexport. Therefore no retarget/coordinatechangesneeded/applied. Forfgm04same material unchanged. Detailedperfilehashes/userpayloadhash andprovenancein USER_HOLSTER_PROVENANCE.json. User told this technical adaptationbeforeapplying. Original7z+SMDrawbyteexact preserved persistent source_assets/user_holster/{holster.7z,holster.smd,PROVENANCE.json},publishedsamepath,andincompleteZIPreference/user_holster/{holster.7z,holster.smd}. Driveoriginalalso/home/user/google_drive/holster.7z. Historicalpublishedarchiveskeptimmutable,notrewritten.

ALLotherQC/SMD/VTF/VMT/VTA/VRDexactpreviousgr43. Preservefittedcaps07/09,16actualdescriptiveQCnamesandrunnerfix,clothB,glassesfit2/rightarmbands,lockedcyborgplate. OldCAP_MOUNT_FIT_REPORT/QC_RENAME_AND_FIT_QA markedholsterresultssuperseded;oldholstercomparisonpanelsremovedfromcurrentgallery,capcomparisonsretained. 16/16source+hashvalidationPASS,262VTFzeroerrors,allZIPmembersindependentlyhashed;oldgr43sourceindependentlyverifiedimmutableagainstb45b…ZIP. NativeStudioMDL/gameNOTRUN.

NEWFULLarchive 241584392bytes,1490members,SHA256 5d7b734b1455c61c418574f70f6b91cac7e05540854406d92e18b3f521348528
URL https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/dd8c7b13f80837c2c39231cb8ec896d83d27cc20/compile/v35/sources_v35.zip
Archivecommit dd8c7b13f80837c2c39231cb8ec896d83d27cc20;actualremoteLFSfullarchivebyteshashverified. Root /var/tmp/gr44/release/v35,ZIP/var/tmp/gr44/sources_v35.zip,revisionuser_corrected_holster_authoritative1. Receiptsbackup/V35_USER_HOLSTER_PUBLICATION.jsonandV35_USER_HOLSTER_HANDOFF.json. scripts/apply_user_holster_v35.pyandpublish_v35_user_holster.pyFINISHEDONE-SHOT,DONOTRERUN. Newcompleteordinaryselfcontainedarchive,NOTpatch. Usermanualholstercorrectionauthoritativeandlocked,nofurthershapeeditsunlessasked. Usermuststillinstallrealgame/materialswhenneeded;modernGMod64materialcapneededmax39;knownruntimeissuesremain.

---

## LATEST — INDIVIDUAL CAPS + ACTUAL QC FILENAMES FULL ARCHIVE PUBLISHED/VERIFIED

Active request addressed: individually fit both cap_of/cap_pa for m07/m09 across4svcdepartments(16SMD); m04capsunchanged. Fit measured to independent head upper crosssections with forehead correctionm07. SameZshifts m07-.42990338SU,m09-.219365108SU; m07scaleXY1.02313006/1.04383417,shiftXY-.09067726/.17475187; m09scaleXY1.14006144/.99782115,shiftXY-.03387878/.07062696. Metalbadge rigidshift(notstretched),allrig/weights/UV/material/triangleindicespreserved. Preview actual-sourcecomparisons shown via present_file previews/v35_caps_qc/comparison.html BEFOREpackaging/publication. UservisualapprovalNOTyetreceived. Do not claimaccepted.

Screenshot /home/user/uploads/20261215194937_1.jpg isolatedstand-offmatchesrearholstermountingloopscomponents8/12,notseparatelyidentifiedpistolmesh. Corrected14attachmentvertices togap.008SU(.2032mm),compressedloopstand-offto30%,12svcholsterSMD,96/548faceschanged. Mainholsterbody/flap/allothercomponentsEXACT;acceptedwholeholsterpositionnotmoved. Be precise: no independentlyidentifiedvisiblegunmesh; notclaimhiddenpistolfitted. Previousacceptedhorizontaland+4mmplacementpreserved.

Every16actualQCfilerenamed(m04/m07/m09_{army/fg/orpo/sec}_svc;army_fld;cyb_core_unified.qc). No genericmodel.qcdups;QCcontentbyteexactincludingexistingreadablem4/m7/m9MDLnames. indexlocal_files,paths,names,currentdocs/reportsupdated. Criticalhiddenrunnerbugfixed compile_all.py qc_sha256=input_hashes[qc.name] (notmodel.qc). dry-run16inclknownblockedPASS. 16/16validator+hashPASS;262VTFzeroerrorsandbyteexactpreviousfix,482VMT/646otherSMD/16VRD_VTAunchanged. Cybgeometry/chestplateuntouched. NativeStudioMDL/gameNOTRUN.

NewFULLarchive 241674728bytes,1487members,SHA256 b45b2e11fa503543ee43a74b6671da613faa0cff9de5e972e366c5c0f60e3f27
URL https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/d201b608da7f3c4eb9b5c84e158724b56bd1364b/compile/v35/sources_v35.zip
Archivecommit d201b608da7f3c4eb9b5c84e158724b56bd1364b;actualremoteLFSfullbyteshashverified. CompleteordinaryarchiveNOTpatch. Revisionindividual_caps_named_qc_mounts_fit1,root /var/tmp/gr43/release/v35,ZIP/var/tmp/gr43/sources_v35.zip. Oldgr42baselineindependentlyverifiedimmutableagainstpublished36ae071c…ZIP. Receiptsbackup/V35_CAPS_NAMED_QC_PUBLICATION.json;handoffbackup/V35_CAPS_NAMED_QC_HANDOFF.json. Currentmetadata compile/v35 inclQC_FILENAME_CHANGES.csv,CAP_MOUNT_FIT_REPORT.json,QC_RENAME_AND_FIT_QA.json,CAPS_AND_MOUNTS_PREVIEW.html. Persistent8comparisonJPG+HTML previews/v35_caps_qc/. Trials/components+allrawrenders/var/tmp/gr43. Staging/package/publishscriptsfinishedone-shotDONOTRERUN.

Maintainallpreviousapprovals:clothB,holsterinward/+4mm,glasses3styles/fit2,right-armbandscolorslogos/bodygroupindices,cyborgchestplatelocked. All262VTFpriorNoMIP/NoLODfixpreserved. Usermustinstallactualgame/materials beforecompile. ModernGMod64materialcapneeded(max39). Awaituservisualreview/newnativecompilefeedback.

---

## LATEST — SINGLE-MIP VTF FLAGS FIX FULL ARCHIVE PUBLISHED/REMOTE VERIFIED

User reported repeated StudioMDL warnings on m07/m09: one mip withoutNoLOD/NoMIP, compilerfixing. Whole262VTFauditfound8actualbadfiles:gl_oval/gl_round/gl_dark/gl_lens.vtf,officer_band_orpo/komitet/gestapo.vtf (sharedaccessories,flags0x2000->0x2300),h/fld/plain.vtf(flags0->0x300). SetNoMIP0x100+NoLOD0x200ONLYbytes20..23flagsfield. ALLpixels/alpha/allotherbytesexact. Other254VTFincludingwovenfullmipsbyteexact. AllQC,m4/m7/m9$modelnames,SMD,VMT,VRD,VTA,physics,animationsbyteexactpreviousnamedmodels.

NewstandalonevalidatorauditEVERYVTF(includingunreferenced),failsmissingone-mipflags;9regressiontestscovermissingboth/each,correctflags,alpha,normal,multimip,zerolevels,truncated. FourrealwriterfunctionASTtestscheckcorrectgeneration;fixedscripts preview_department_armbands.py,stage_approved_officer_glasses.py,build_cloth_holster_trials.py,refine_v35_humans.py. DidNOTrerunhistoricalone-shotjobs;onlywritercoderegressionexercisedinisolatedgr42/generator_tests.

CRITICAL USER NEXT STEP: Install NEWmaterialsintoactualGModgame/materials/models/gr/v35 BEFOREnativecompile. MerelynewQCunzippingnot enough;stalegameVTFcanstillwarn. Fromv35 use python install_materials.py --game PATH/GarrysMod/garrysmod then same --verify-only,orcopycontentsaddon/materialstogarrysmod/materialswithoverwrite. No nativewarningabsenceclaimuntiluserrecompile. NativeStudioMDL/gameNOTRUNhere.

NewFULLordinaryZIP 240502954bytes,1483members,SHA256 36ae071ce4aea9131fe89f89ad4e06b97296e522b443bc68fcd8d27ea0ef968c
Archivecommit 0ce0f4f852facd6634da9366fb098e1af34f0b11
URL https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/0ce0f4f852facd6634da9366fb098e1af34f0b11/compile/v35/sources_v35.zip
ActualremoteLFS240MBstream/hashverified;receiptbackup/V35_SINGLEMIP_FIX_PUBLICATION.json. Rootfulltree/var/tmp/gr42/release/v35,archive/var/tmp/gr42/sources_v35.zip,revisionnamed_models_vtf_singlemip_flags_fix1. Persistentcurrentmetadata compile/v35 includesVTF_SINGLE_MIP_FIX_REPORT.json,GENERATOR_REGRESSION_TESTS.json. Passed16/16dependenciesandhashes,262VTFzeroerrors. EverynewZIPmemberhashsizechecked;previousgr41sourceindependentlyverifiedimmutableagainst5e67870c…fullZIP. NewfullarchiveNOTpatch,oldarchivesnotneeded.

Scriptsfix_v35_singlemip_flags.py/buildpackageandpublish_v35_singlemip_fix.pyFINISHEDONE-SHOT,donotrerununchanged. PriorfullnamedZIP5e678…gr41/historykept;priorcloth/holsterfullca4002…gr40alsokept. Allapproveddesigns/clothB/holster4mm/cybplateunchanged. GModmodern64materialbudget(max39)stilltarget. Metadata/handoffcommitmayfollowarchivecommit;backup/V35_SINGLEMIP_FIX_HANDOFF.json. Awaitusernativecompilelogfeedback.

---

## LATEST — HUMAN MODELNAME BASENAMES CORRECTED, FULL ARCHIVE PUBLISHED

User explicitly requested descriptive human compiled filenames rather than generic svc.mdl/fld.mdl. NEW $modelname basenames: m4_army_svc.mdl,m4_fg_svc.mdl,m4_orpo_svc.mdl,m4_sec_svc.mdl,m4_army_fld.mdl; same m7/m9. All15humanQCupdated; foldersand$cdmaterialsUNCHANGED;cyborggr/v35/cyb.mdlUNCHANGED. Userinstructionoverridesearlierpreserve-output-basenameconstraint,ONLYnewbasename. ModelsrcQCfilenamesremainmodel.qc. Indexandpaths.csvupdated; compile_all/collectreadnewindex; existingLua/spawnlistsneednewmodelpaths. Mappingcompile/v35/MODELNAME_CHANGES.csv,proofMODELNAME_QA.json.

FULL ordinary sourcearchive 240497665bytes, 1482members,SHA256 5e67870c2d36a7dd367cea407c2d2b36a01a1843cf7aa4004f86d77d64806915
Archivecommit 1c9c30aacb315fcb0a15536200065d1fee8b7f95
URL https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/1c9c30aacb315fcb0a15536200065d1fee8b7f95/compile/v35/sources_v35.zip
ActualremoteLFSarchivebytesstreamed/hashverified;receipt backup/V35_NAMED_MODELS_PUBLICATION.json. Tree /var/tmp/gr41/release/v35 revisionapproved_officers_named_models,archive /var/tmp/gr41/sources_v35.zip. Smallpersistentcompile/v35metadatarefreshed.

Naming-onlysourcechange:15QC$modelline+index+paths. EveryotherQCbyte andALLSMD/VTF/VMT/VTA/VRD/physics/animationsbyteexactvspreviousfullca4002…archive; verifiedeverypreviousarchivemembergr40treeimmutable. Oldgroups/skins/rig,allapprovedglasses/bands/fabricB/holsterextra4mm/cybplateunchanged. Deliveredvalidator--hashes16/16PASS. NativeStudioMDL/gameNOTRUN. PriorposeQA2484inheritedunchangedassets,max39materialstargetGModStudioMDL64 stillrequired.

Build/packone-shot rename_v35_human_modelnames.py andpublisher publish_v35_named_model_release.py FINISHED,DO NOTRERUNunchanged. Priorfullarchiveca4002…retainedgr40/history,previous916ae7…gr36alsoimmutable. Mainarchivecorrectnewnames;olderlinksstillpointolderbasenames. Metadata/handoffcommitmayfollowarchivecommit; inspect backup/V35_NAMED_MODELS_HANDOFF.json. No pendinguserapproval/workotherthannativecompile/gamefeedback.

---

## LATEST TRUTH — FULL APPROVED OFFICER RELEASE PUBLISHED / REMOTE VERIFIED

User approved cloth and inward holster position, authorized another2–5mmup. Selected4mm after careful24coatcasechecks; no additional approval gate needed for same accepted designs. All current requested additions now integrated in ONE COMPLETE ORDINARY source ZIP, NOTpatch.

Archivecommit c3712f2fd40992321c661cc66e39c25d97dc2d05
ArchiveURL https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/c3712f2fd40992321c661cc66e39c25d97dc2d05/compile/v35/sources_v35.zip
PreviewURL https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/c3712f2fd40992321c661cc66e39c25d97dc2d05/previews/approved_officers_final
ZIP240494489bytes,1480members,SHA256 ca4002fe9b63fa90e5c7157a0624b2c4f5e4b23ee94b3e428b117d0e9a383332
Localroot /var/tmp/gr40/sources_v35.zip;fulltree /var/tmp/gr40/release/v35 revision approved_officers_clothB_holster4mm. Persistentsmallmetadata compile/v35 updated. Receipt backup/V35_APPROVED_OFFICER_PUBLICATION.json truepublished, everyZIPmemberindependentlyhashed, actualremoteLFSfull240MB+6previewmedia streamedandhashverified. No finalnative/gameexecution.

Contains45newglassesSMD/15humanQC;9rightbandSMD/6ORPOSECQC;allthreeapprovedstylesfittedmale04/07/09.144svcclothSMDonlyclothUV/materialschanged,8RGBoffice/paradepairs/13colorVTFs+normalwith10miplevels. FieldmeshUV+originalwoodlandVTFunchanged,scaledplainweave/bumpadded.12svcholstersrigidtotalshift[.4,0,.45+4/25.4]SU=[10.16,0,15.43]mm,extra4mmrelativepreviouspreview. Existinggroups/skins/rig/bind/boots/laces/fieldbelts/ranks/VRD/VTA/physics/animationspreserved. ALLCYBORGSOURCE/MATERIALSbyteexactincludingLOCKEDacceptedchestplate.

QA16/16dependencies+manifestpassed;54newSMDx46authoredpose=2484combinations,minnondegfacearea .03354092088255469,zero<1%; notnativeclips/fullcollision. Holster24coatcases directed+Xsurfacegapmin .24265060789982318SU~6.16mm,notvolumeacceptance.

IMPORTANT maxmaterials39, useMODERNGModStudioMDL64limit(notoldSFM32). VerifiedofficialJuly2025changelog https://gmod.facepunch.com/changelist/4019 explicitly32->64. Validatorenforces index.target_material_limit64,notdisabled. UserpreviouscompilerGModDec2026intendedcompatiblebutnativecompileNOTRUN. Do notmergeawaymaterials/oldskincolsjusttofitobsolete32limit.

Mainpersistentusergallery design/approved_officers_final/preview.html; exactfinalholster2renders gr40/previews andarmy/SECsourceclothes gr40/final_previews; sourcepreviewsummary compile/v35/FINAL_PREVIEW.jpg. Previousfullarchive916ae7…retainedimmutable gr36final/rootarchive andGit history. Oldthreefixbasealsoimmutable.

SCRIPTSFINISHEDone-shot: build_v35_approved_officer_release.py,audit_v35_approved_officer_release.py,package_v35_approved_officer_release.py,publish_v35_approved_officer_release.py; doNOTrepeatunchanged. Othernew helper refine_officer_holster_4mm.py,render_officer_holster_4mm.py,render_v35_approved_officer_release.py. Priorpending/stagingnotesbelowhistorical superseded bythissuccessfulpublication. No active backgroundwork. Metadata/handoffcommitmayfollowarchivecommit; inspect backup/V35_APPROVED_OFFICER_HANDOFF.json.

---

## CURRENT — complete approved officer release PACKAGED; publication next

User approved fabric and inward holster position, asked another2–5mmup. Selected+4mm, exactinwardpositionheld. All12svc holsters rigid totalshift[.4,0,.45+4/25.4]SU=[10.16,0,15.43]mm.24coatcases directed+XsurfaceQA minimumgap .24265060789982318SU~6.16mm. gr40/holster_overlay, previews.

Full ordinary tree assembled /var/tmp/gr40/release/v35 revision approved_officers_clothB_holster4mm, NEWcopy-on-write from gr36final. Both independent audits and standalonevalidator16/16passed;54newSMD x46authoredposes=2484combinations,minnondegfacearea .03354092088255469,0below1%. Cloth144svcSMDonlymat/UV,originalpositions/normals/weights/bindexact;8RGBoffice/paradepairs,13colors,actualapprovedweavewith10miplevels. Service oldskinindices/oldcolumnprefixretained,4newwovenVMTcolsappended. Allcolorspreserved. Fieldcloth meshUVunchanged, plainnewwovenbaseuses6xtransform; woodlandoriginalVTFinheritedunchanged,bump6xonly. Cyborgallsource/materialspreservedbyteexactincludingplate.

IMPORTANT compatibility: previousvalidator32materiallimit too oldforcurrentGModtarget. Actual fullrelease max39materials. Official GMod July2025 developer tools https://gmod.facepunch.com/changelist/4019 explicitly raises MAXSTUDIOSKINS32->64. Fetchedandread;actual2026GModusercompilerisintendedtarget. Newindex target_material_limit64,validatorenforces64(notdisabled);docsrequiresmodernGModStudioMDLJuly2025+ notoldSFM32. Do NOT needtoinventatlas/materialmergeorstripoldskincols. Compilernative/gameNOTRUN.

FULLZIP /var/tmp/gr40/sources_v35.zip 240494489bytes, 1480members SHA256 ca4002fe9b63fa90e5c7157a0624b2c4f5e4b23ee94b3e428b117d0e9a383332; everyoriginalgr36acceptedmemberindependentlycomparedtoarchive916ae7…unchanged; everynewZIPmemberhash/sizeverified. Newmanifestregenerated and delivered--hashes16/16passed. Receiptgr40/PACKAGE_VERIFICATION.json. Persistentmetadata compile/v35 refreshed; publicationNOTYETclaimed. Full package scripts build_v35_approved_officer_release.py / audit_v35_approved_officer_release.py / package_v35_approved_officer_release.py are FINISHEDone-shot, doNOTrepeatunchanged. Publisher publish_v35_approved_officer_release.py ready(next),checksnoexistingreceipt andremotemain; fullarchivecurrentremoteSTILLprior916ae7…untilpublishdone.

---

## LATEST — cloth/holster trial rendered + published; awaiting ONLY this new visual gate

User said «Дальше. За работу.» after approval of ALL3 glasses+corrected seating and rightarmORPO/Komitet/Gestapo bands. That accessory approval remains FINAL; do not reask. Current cyborgplate locked.

DONE this turn: build_cloth_holster_trials.py creates isolated /var/tmp/gr39/trial_overlay, five male04armySvc cloth source trials(body,body_of,lo_sh_off,lo_jb_off,lo_cb_off), two generated 512² color VTFs+weave normal VTF+VMT actualmaps. Material names trial_cloth/trial_collar, folder addon/materials/models/gr/v35/cloth_trial. Constant mainmean exactlyRGB69,82,74, collar own oldRGB36,50,45, bothbasedacceptedpalette armycloth_of. Selection service lower UVcell(6,3), upperbody/body_of cells(0,0),(2,0). ReUV ONLYselectedcloth to repeat4SU, no positions/normals/weights/rig changes, noncloth exact. Pantscylindrical UV aroundcenterx±3.8, radius2.6; topplanarprojection basednormal. Weave smalltwill128threadgroups/512 with actualnormalmap. No geometry/physicalstiffness/wrinkle redesign; surfacefacture only. May need proper mipchain for final to prevent distant aliasing (trialVTFonelevel). Preview generated Source normal convertedG for Blender.

Twelve isolated svc holster.smd rigid shift[+.40,0,+.45]SU =10.16mmcloser,+11.43mmup; normals/shape/pistol/UV/weights/bindexact. Independent audit24cases(12sets x2coats body_of/body_pa), densebary4 +Xsupport rays vsbody/coat/belt,105132successfulafterprobes,minimumhorizontalgap .27320888992408676SU~6.94mm. NOT fullcollision/gameclip/native claim. No fieldbelt/holster change in this turn; only separate svc holsters.

Scripts render_cloth_holster_trials.py imports SAMEsupplied SMD normals for baseline+trial (originalpreview renderer wasflat, source normals nowcorrect),650²12samples/noDenoise.9initialshots then render_cloth_holster_detail.py adds4macroshots and overwrites2holsters withcompletebody context,64samples. All13JPG /var/tmp/gr39/previews. Macro8SUfield shows finefabric; overall changes intentionallysubtle. Screens visuallyreviewed; sourceQA passes /var/tmp/gr39/TRIAL_QA.json. Rendered cloth baseline/Aonlypants/Bpants+tunic; macroandwiderpairs; holsterbeforeafter. Mainpersistent selfcontained gallery design/cloth_holster_trials/preview.html (~1.1MB),3smallJSONreports samefolder.

APPROVED ACCESSORIES NOW MERGED in isolated /var/tmp/gr39/approved_accessory_overlay (not fullpublished): copied gr38approved_glasses_overlay15QC45glassesSMD; appendednewlastarmbandgroupONLY6ORPO/SECQC,9bandSMD. Actual eachwhoFGbody_of material who_fg_s_tex05 exactly1152tri each, bindcheckedagainsttargetbody_of; copiedapprovedbandVTF/VMT. ORPO0off1orpo;SEC0off1komitet2gestapo. OldQCunits/directives, skins and oldbodypartindexorder checkedexact. Report /var/tmp/gr39/APPROVED_ACCESSORY_INTEGRATION.json. build script stage_approved_officer_accessories.py. Does NOT include unapprovedcloth/holster trials.

PUBLISHED preview-only commit da5c482ccd0dc59ced751d65d7fcf09a5fdb6817
URL https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/da5c482ccd0dc59ced751d65d7fcf09a5fdb6817/previews/cloth_holster_trials
RemoteLFSverified 19 distinctmediaobjects,receipt backup/CLOTH_HOLSTER_PREVIEW_PUBLICATION.json. rootpublishworkmainthiscommit,clean. Accepted fullarchivepointerunchanged. PublishedtrialsourcetexturesandSMDforreproducibility NOTinstallpatch; nofullarchiveupdate. publish_cloth_holster_trials.py one-shotFINISHEDdoNOTRERUNunchanged.

CURRENT GATE: User to choose A onlytrouserfacture or B trousers+tunic and approve adjustedholster (recommendBsubtle). Do not claim finalfullintegration/clothallfamilies yet; visualtrialonlymale04armysvc. Afterchoice: expandselectedcloth preserving exactowncolors perdepartment and existingoffice/paradeskins, include fieldcloth+woodland if desired/standingrequest clothall; materialskinmapping appendnewcolumnswithout renumbering; preserveboots/laces/ranks/noncloth. Mergeapprovedaccessories andapprovedholster into newordinarycompletesource. Generateupdatedmanifest/index/localfiles/reports/sourcevalidator and fullZIP,retainskeletonQCconstraintsandacceptedchestplate. Native/game notrun; noengineacceptanceclaim.

Allbackgroundworkfinished, noactivejobs. Largework/acceptedtrees root /var/tmp; home~16MBfree. Earlierhistory retainsacceptedarchive916ae7…+rootpaths.

---

## LATEST USER APPROVAL — fit2 accepted

User: «Всё хорошо. Утверждаю.» This approves the shown fit2 preview commit b35f19a46b26b74fac4b8cf1fc22f597e96a682d: all3 officer glasses with corrected closer nose seating on all3 heads, and new right-arm ORPOgreen / Komitetred / Gestapored bands using supplied emblems. Do NOT request reapproval of these same designs. Preserve accepted forms/colors/placement. Cyborg chestplate remains locked from earlier approval. Receipt backup/OFFICER_FIT2_APPROVAL.json.

NEXT WORK remains: integrate approved glasses+removable right-arm bands without renumbering old groups/skins; make and show trousers-first cloth/tunic comparison and officer holster higher/closer before-after (not yet implemented/approved). Prepare one complete ordinary source archive after remaining preview gate; full archive currently still original accepted final_fittings2, NOT replaced by this approval. No native compile/game execution claims.

---

## LATEST — all THREE glasses styles APPROVED; close nose fit + armbands preview published

User approved ALL 3 eyeglass forms and asked to give them to officers, but reduce distance to nose (they floated). Exact artwork files NOW exist uploads/{FG_LOGO,GESTAPO_LOGO,KOMITET_LOGO,ORPO_LOGO}.png, plus banners/Reich_gosorgs.jpg. Do NOT ask for reattachment again.

Completed: actual closer bridge/pad/temple fitting, all3styles x male04/07/09. Bridge front center clearance .055SU, pads preliminary front clearance .015SU; nearest distances unsigned are NOT signed collision test. male07 eye center requires offset[-.0905005,0,-.707001323],male09[.026344996,0,-.223183679]. QC eyeballs parsed to fit individual eye heights. Render-only Source face alpha ignored on m07/m09 (alpha0 caused black faces initially, corrected by preserving RGB+alpha255 only in decoded preview PNG; originals untouched). Render iris approximate. 19 new glasses JPG including nose closeup,9packed blends+9SMD /var/tmp/gr38/glasses_fit.

Prepared ALL15 human QC/45SMD and4VMT/VTF in ISOLATED /var/tmp/gr38/approved_glasses_overlay: new LAST group glasses=0off1oval2round3dark; old directive units and bodypart order checked exact, skins unmodified. Field bind differs from svc: preserve target head header and transform only new geometry by targetHeadGlobal@inv(sourceHeadGlobal), delta<.01; do not replace original field bind. New group manually selected, no automatic officer-rank logic. This is staged work, not yet installed or delivered in full archive; material transparency/game/flex/caps remain untested.

New right-arm ORPO/Komitet/Gestapo band preview real SMDs+VTF/VMT under /var/tmp/gr38/band_overlay; renders+reports /var/tmp/gr38/bands. Exact FG geometry1152tri from m04/fg/svc/body_of material m04_fg_s_tex05 (body_pa uses tex04), dominant R_UpperArm; original FG body_of also contains pal2222tri, do not indiscriminately remove whole uniform. Logo alpha: remove ONLY exterior connected black, preserve inside shield black. Existing FG texture 1024x1024 with logo bbox about(670,247)-(940,575); new art contained276x338 centered805,411 using same UV/weights. ORPOgreen; SECred both. Visible previews acceptable but user has NOT yet approved bands or corrected nose fit. ORPO0off1on;SEC0off1Komitet2Gestapo planned, not QC-installed.

Published preview-only commit b35f19a46b26b74fac4b8cf1fc22f597e96a682d
URL https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/b35f19a46b26b74fac4b8cf1fc22f597e96a682d/previews/officer_accessories_fit2
RemoteLFS media verified 41objects,receipt backup/OFFICER_FIT2_PUBLICATION.json; rootpublishwork currentHEAD thiscommit,clean. Full archive pointer preserved, accepted V35 tree untouched. Persistent main selfcontained gallery design/officer_accessories_fit2/preview.html,small reports samefolder. Original gallery design/officer_glasses/preview.html preserved.

Scripts: fit_officer_glasses_v2.py (depends prefix of preview_officer_glasses.py, default allheads; -- refresh-other-heads rerenders07/09 and retains existing04 records), decode_glasses_fit_textures.py, stage_approved_officer_glasses.py (safe isolated overwrite), preview_department_armbands.py (host PIL), render_department_armbands.py (Blender), publish_officer_fit2_previews.py (one-shot completed DO NOT RERUN unchanged).

STILL UNFINISHED: fabric trousers-first / tunic comparison; holster slightly higher/closer before-after; new armband removable QC/staging for other heads + fitposes; fit/flex/caps & actual Source glasses materials/game tests; final full ordinary archive ONLY after preview approval, never patch layering. Cyborg chestplate APPROVED/LOCKED do not touch. Home20MB available after moving ONLY expendable .cache/apt-lists to /var/tmp/gr38/apt-lists-cache; do not remove gitobjectstore. Large scratch root16GB.

---

## ACTIVE USER REVIEW — removable armbands, glasses options, cloth and holster

User APPROVED current cyborg chest plate: LOCK it, do not touch. Wants officer holster slightly higher/closer, preview before final installation. Wants right-arm FG-style removable organization armbands: ORPO off/on, GREEN field; SEC off/Komitet/Gestapo, RED fields and their own supplied logos. Preserve old bodygroup/skin indices. Gestapo label requested “Geheime Staat Polizei”; do not silently substitute FG emblem. Need inspect existing FG actual armband geometry in body before reusing. User supplied banner_feldgendarmerie.jpg/banner_gestapo.jpg/banner_komitet.jpg/banner_ORPO.jpg and FG_LOGO.png/GESTAPO_LOGO.png/KOMITET_LOGO.png/ORPO_LOGO.png in conversation, but files were NOT found in current /home/user/uploads (51 historical files only). Visual references visible in chat; exact original emblems cannot be applied from nonexistent paths, request reattachment rather than inventing them.

User wants more realistic cloth material, especially trousers; preview pants-only and pants+tunic, no recolor or premature final archive replacement. These armband/cloth/holster changes NOT implemented yet.

Glasses: user explicitly requested MULTIPLE SEPARATE models and renders BEFORE installation, not choose one sight unseen. Created 3 actual geometry proposals: 01_oval thin metal, 02_round gunmetal, 03_dark rounded rectangle. Each front3quarter+side JPG and packed .blend plus geometry-only SMD, /var/tmp/gr37/glasses. Reference male04 head unchanged, no new QC or accepted archive modifications. Preliminary front-ray perimeter fit only; temples/nosepads/all heads/flexes require refinement after approval. Render uses exact decoded face/mouth VTF and render-only iris approximation because Source EyeRefract is not Blender. Original accepted sources untouched.

Scripts preview_officer_glasses.py / publish_glasses_preview.py. Preview publishing process/receipt: backup/GLASSES_PREVIEW_PUBLICATION.json (inspect success/commit before claims); root publish_work, no source archive changes. Persistent self-contained separate-image gallery design/officer_glasses/preview.html. No final installation before user approval.

---

## PUBLISHED AND REMOTELY VERIFIED — V35 final_fittings2

Complete archive commit **07eb710c3f5693e653a31acc997cb9957062d14d**. `compile/v35/sources_v35.zip`: **230858725 bytes**, **1375 members**, SHA256 **916ae769ad695ce4ba60849686a31027f79f8e854a0d7c4b9f50dd65fbf9c47b**. Actual GitHub LFS bytes downloaded and size/hash matched. Publication receipt `backup/V35_FINAL_PUBLICATION.json`, phase complete, published/remote_archive_verified true. All expanded user requests implemented in the complete ordinary source archive; no patch layering. Source validator 16/16; 2162 authored mesh-pose checks. Native StudioMDL/game NOT RUN; remaining knee/elbow/physics/runtime limits documented.

Local publish worktree `/var/tmp/gr36/publish_work` is on root disk to avoid full home; borrows immutable object store from `.cache/groennerland-github-v10-stage/.git/objects`. Old stage remains at previous commit, intentionally untouched. Latest truth is GitHub/receipt, not that old worktree HEAD. Failed scratch clone `/var/tmp/gr36/publish_repo` was stopped, never used. Source baseline and all historical accepted archives preserved. Do NOT rerun one-shot packager/publisher. Final ZIP `/var/tmp/gr36/sources_v35.zip`, final source tree `/var/tmp/gr36/final/v35`; ephemeral outside home, recover from GitHub. Small final reports/preview persist at `compile/v35`.

---

## CURRENT: V35 final_fittings2 — latest user-authorized scope

The previous “only three repairs/no QC changes” limit was expanded by the user: preserve those repairs and accepted VRD; improve cyborg whole-body soft weights and plate/equipment seating; lift only upper officer/general epaulette layers 3–5 mm; human field camouflage copied from cyborg with plain retained; existing field pistol holster as a **separate last officer bodygroup**, blank/on; test field human and cyborg poses without node/hierarchy/bind changes. No arbitrary redesign.

Current final candidate: `/var/tmp/gr36/final/v35`, sourced from immutable three-repair ZIP SHA256 fd0cdd6e030783ea3c6cb59204b4e5b5d78d6948bd71d8e4c87aadca5a49e0ca. Base `/var/tmp/gr36/base/v35` and previous published/history files must not be modified. Final publication receipt: `backup/V35_FINAL_PUBLICATION.json` (inspect phase/commit; do not invent a published result). One complete ordinary `compile/v35/sources_v35.zip`, no patch application or hidden/hash payloads. Existing short model/material paths remain `gr/v35`; new mappings `ADDITIONS.csv`.

Implemented: upper layers 3 mm, 156 rank SMD; 12 separate holster SMD/groups; 3 field bodies + 27 lower SMD with cloth-only UV/skin changes; original cyborg woodland VTF reused exactly, skin 0 plain / skin 1 woodland. Cyborg soft weights/contact edits in 13 existing SMD. Prior field belts, lower power components, boot/lace geometry, accepted VRD unchanged. All original SMD node/parent/bind headers exact. Preserve old office/parade and all existing bodygroup indices. New holster is last bodygroup, 0 blank / 1 on, belt remains independent.

Strict QC still mandatory: header, `{`, each unindented studio/blank, `}` on individual lines, blank lines inside. Existing directive units remain byte-identical. Only explicitly authorized new holster/field-skin/material-path directives added. No general reformat.

Source validator passed 16/16 sets. Diagnostic pose report: 47 meshes × 46 samples = 2162; five authored motions × 9 frames + rest. Final samples finite, no nondegenerate rest faces shrink below 1% area. Shoulder smoothing regression found during testing was removed by retaining original clavicle-dominant weights. Existing rag SMD have 101 identical frames: NOT actual moving game clips. **Native StudioMDL and game NOT RUN.** Never equate regex/hash/FK/Blender QA with engine acceptance; no fully collision-free claim. Historical knee/elbow/face/runtime limitations remain in KNOWN_ISSUES.md.

Build/QA scripts: v35_final_common.py, refine_v35_cyborg.py, refine_v35_humans.py, test_v35_final_poses.py, audit_v35_final.py, assemble_v35_final.py, preview_v35_final.py; reports `/var/tmp/gr36/reports`. Use root disk `/var/tmp` for large scratch; home nearly full. Never delete historical archives or mutate hardlinked source trees for space. Never rerun a one-shot assembler/packager/publisher unchanged after success; inspect receipts first.

---

# CURRENT: V35 VRD fix1 published after user's native Missing-control-bone failure

- User compiled original V35 and got `Missing control bone "GroenKnee_Shoes_L" for procedural bone "ValveBiped.Bip01_L_Calf"` in `gr/v35/h/m04/army/fld.mdl`. **Original V35 native FAIL**, not merely unconfirmed. Earlier source checks missed XSI semantics.
- Corrected SAME ordinary complete archive/namespace V35, revision `vrd_fix1`, now main commit `57dc9e3ef4f4fc3040a7851d8611e671a44a2bcb`.
- Download https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/57dc9e3ef4f4fc3040a7851d8611e671a44a2bcb/compile/v35/sources_v35.zip
- 226857365 bytes SHA256 `ed86a5eadfefc271bdfd436de30c91162fc17b5159f71245cc0f29f9b368489d`; remote LFS size/hash readback PASS, stage clean. Receipt `backup/V35_VRD_FIX_PUBLICATION.json`. No running processes.
- Cause established from public Source-family compiler code: `IsGlobalBoneXSI` permits exact full name ONLY without dot in skeleton name; otherwise matches suffix following dot. Existing VRD full `ValveBiped.Bip01_*` references do NOT resolve. `GroenKnee_*` helpers resolve. Error-print arguments in found code are reversed vs diagnostic labels: **DO NOT SWAP helper and driver**. Initial assistant hypothesis of swapped fields was corrected before any change.
- ONLY model asset changed is `modelsrc/h/m04/army/fld/knee.vrd`: stripped `ValveBiped.` in 12 reference fields (parent/driver-parent/driver in 4 helper lines). Names/parent relationships in actual SMD unchanged; helper names, trigger/basepos bytes untouched. 16QC and ALL SMD/VTA/VMT/VTF byte-identical to original V35. Other modified ZIP members only README,KNOWN_ISSUES,validate_inputs,manifest (same1348membernames/order).
- `scripts/v35_vrd.py` implements reference fix and source resolver; embedded directly into delivered validate_inputs so no extra dependency. Tests missing/ambiguous refs, parentage,1..32finite triggers, cycles. `scripts/build_v35.py` future build wired to VRD fix and validator.
- `scripts/repair_v35_vrd.py` one-shot full ZIP revision; `scripts/test_v35_vrd_fix.py` negative original12failedrefs vs positive16unique refs,1984standaloneC++matching comparisons; `scripts/verify_v35.py` takes optionalZIParg, full1348membershashes+16QC+geometry/materialidentity+4VRDtables+deliveredvalidator16PASS. These are SOURCE/LOOKUP TESTS ONLY, **NOT StudioMDL**. Corrected nativecompile/game NOT RUN, cannot promise runtime acceptance.
- Reports `compile/v35/{QA_REPORT.json,VRD_REGRESSION.json,VRD_FIX_BUILD.json,DELIVERED_VALIDATOR.log,PACKAGE_VERIFICATION.json}`; logs `reports/v33/V35_VRD_{FIX_BUILD,FIX_VERIFY,REGRESSION,FIX_PUBLICATION}.log`. Publisher `scripts/publish_v35_vrd_fix.py` one-shot receipt alreadyexists DO NOT rerun.
- CorrectedZIP `/tmp/groennerland-v35-fix1/sources_v35.zip`, hardlinked LFS `/tmp/groennerland-v35-fix1-lfs`. Previous originalZIP and failednamesZIP preserved, older Git commits untouched. Home~7.5MiB, /tmp~124MiB free; cannot duplicate ZIP/extract1.7GB. Do not mutate hardlinked V34 inputs.
- Rules `USER_QC_RULES.md` updated/committed with latest nativeFAIL,exactallowedVRDchange,and no-QC/SMDchanges. User wants complete ordinary GitHub archive, not separate patch or experimental directories. Recommend fresh empty extraction to avoid old V35 confusion.

--- Older notes below; current status above overrides prior original-V35 success/unconfirmed notes ---

# CURRENT: V35 published, source-only checks passed (supersedes older V35 failure notes)

- GitHub main: `6532444f8651c8d02b034e0d043292fae45b13b1` (previous V34 preserved).
- Complete ordinary archive: https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/6532444f8651c8d02b034e0d043292fae45b13b1/compile/v35/sources_v35.zip
- 226854008 bytes; SHA256 `c90773cda9de50e4c70948b2671268834f7bc476ebef41b0deeb4092b30103d3`. Remote LFS readback size+hash verified; Git stage clean.
- Receipt `backup/V35_PUBLICATION.json`, report `compile/v35/QA_REPORT.json`, logs `reports/v33/V35_{BUILD,VERIFY,PUBLICATION}.log`, `compile/v35/DELIVERED_VALIDATOR.log`.
- 16 QC logically ordered: settings, base geometry/flexes, ALL bodygroups contiguous, skins, attachments/proceduralbones, animations/includes, physics. Header modelname first. Bodypart/bodygroup indices and variant order unchanged; whole directive byte comparison after inverse renames passed (bodygroups explicitly normalized to user's screenshot).
- 101 multiline bodygroups, including 36 formerly inline groups; no orphan studio. Unique meaningful VMT tags fix cross-cdmaterials collisions. 1348 archive members verified; material resolution identity preserved; 608 SMD nonmaterial data unchanged; 240 VTF/15 VTA/16 physics byte-identical, 457 VMT only path changes. Shipped source validator 16/16 + hashes passed via read-only ZIP adapter.
- File/resource basename maximum27 bytes, runtime material/texture identifier52 bytes, modelname25 bytes. Names mapping `compile/v35/names.csv`. SEC QC `v35/modelsrc/h/m04/sec/svc/model.qc`; output `models/gr/v35/h/m04/sec/svc.mdl`; material root `materials/models/gr/v35/`.
- **Native StudioMDL/game NOT run. V35 native compilation unconfirmed.** V34 user's unknown-studio abort remains historical evidence. No claim all native errors fixed. Geometry defects remain.
- Temporary VALID archive `/tmp/groennerland-v35-delivery/sources_v35.zip`, hardlinked into `/tmp/groennerland-v35-lfs/objects/`; separate FAILED first attempt `sources_v35_failed_names.zip` preserved and NOT published. No need to rerun one-shot scripts.
- Scripts: `scripts/v35_naming.py`, `qc_order_v35.py`, `build_v35.py`, `verify_v35.py`, `publish_v35.py`. Rules `USER_QC_RULES.md` committed. Previous archives never deleted.
- Home~7.8MiB free, /tmp~341MiB free; do not extract1.7GB duplicate or copyZIP tohome. Do not mutate hardlinked V34 inputs. No running build/publish processes.

--- Previous notes follow; current status above supersedes old V35 incomplete/failure statuses ---



## HIGHEST-PRIORITY USER CORRECTION — STRICT QC FORMAT; RECORD BEFORE CONTINUING
Latest user supplied uploads/image-8.png with exact multiline bodygroup uniform/cap/belt and explicitly forbids unauthorized structure/order/line/case changes. Read **USER_QC_RULES.md** before any further source/QC work. Header$bodygroupseparateline,openingbraceseparateline,eachstudio/blankseparateline,closingbraceseparateline;preserveblanklinesapprovedsampleandentryorder(uniformoffice→parade;capblank→office→parade;beltblank→belt). Noone-lineblocks/multiplecommandsperline, no arbitrary autoformatting, no generalizationtootherQCblockswithoutapprovedsyntax, nochangingbone/controllercase. RenamingtaskdoesNOTpermitstructuralchangesorbodygroupreordering. User demands acknowledgement and recording; DON'Tcontinueunsolicitedpublicationnow.
Current compile issue: user's actual GarrysModStudioMDLDec112026/Crowbar0.74 on V34male04SECservice read all9lower SMDs then ERRORunknowncommandstudio. SourceV34 has 36inlineuniform/cap/beltgroups across12serviceQCs; need approvedformatfixbutno nativeverificationperformed. User qdir addon/models/... vsourmodelsrc isn'tthe cause(allfilesread).
UNPUBLISHED V35 attempt from previous (interrupted)turn: scripts/v35_naming.py,build_v35.py,verify_v35.py. /tmp/groennerland-v35-delivery/sources_v35.zip built225879326bytes but **FAILED independent QA, DO NOT publish/use as repaired**. compile/v35/ has index,README,KNOWN_ISSUES,names.csv,paths.csv,manifest,BUILD_REPORT metadataonly(no fullsource tree). Complete sourcebytesinthetemporaryZIP,allarchivememberhash1347PASSbutmaterialidentitycheckfailed.
Failure: shortenedVMTbasenameslostoriginalnamespaceuniquenesswherefieldmale07/male09 searchbothmale04clothingandidentityheadmaterials. Example headhumans_male_07_fg_parade_mouth became mouth and incorrectlyresolvedfirstmale04fieldmouth.vmt instead ofmale07fgparade. Lastlog reports/v33/V35_VERIFY.log, QA_REPORTnotproduced, nativecompiler/gameNOTRUN, noGitcommit/pushV35. Need globallyuniqueBUTSHORTmeaningfulVMTbasenames (e.g identity+dept+outfittag),notgenericmouth/palwhencdmaterialsmultisearch. No suchfiximplementedbeforeuserstop. Existingv35stemfunctionstripsprefixes,thisisbrokenforVMTresolution;VTFpathsfullyqualifiedmayremainshortroles. Must preserve resolvedidentity,skinfamilies,geometry.
Latest publishedGitmainstill28115e28e03245abf3f7daac9390a1d43f6fac37(V34); userreportednativecompilefailure, notacceptedcompiledmodel. LastacceptedindividualgeopatchV32. Previoussourcearchivesremainimmutable. UserhadaskedshortSMD/VTF/VMTnamesbeforelog;pendingnotcancelledbutlatestmessageasksrecordcorrectiononly. Keep promisehonestly. Workspace~8.7MiBfree,/tmp~557MiBfree(containsV34~227MB+failedV35~226MB);nevereditimmutablehardlinksfromcompile/v34inplace. Allbackgroundprocessesfinished (V35buildexit0,verifyexit1), noongoingtask.


## LATEST: USER REQUESTED ONE NORMAL COMPLETE V34 — BUILT AND PUBLISHED
User «А ты не хочешь сделать просто версию без отдельных замудрений допустим V34 и просто поменять стандартный набор файлов, а не городить огород?» Authorized consolidation. CompletedonefullV34archive,NOolderbase/patchkitsneeded. GitHubmainNOW **28115e28e03245abf3f7daac9390a1d43f6fac37**,previous87066... Sourcesstillknown-defective notnewgeometryacceptance. LastacceptedgeofixesV32;V34isconsolidatedcompilationtest.
**CANONICAL ARCHIVE** https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/28115e28e03245abf3f7daac9390a1d43f6fac37/compile/v34/compile_sources_v34.zip .226911952bytes,SHA25675be4bec298ba2a6971877cef2032c0b5ca9ff0b47802bbf03ad106d7c03f269,1350members,1687560839unpackedbytes,allmemberhashesandremoteLFSstreamhashverified. Rootv34/modelsrc,addon/materials,16QC,index/manifest/README/KNOWN_ISSUESandoptionaloriginalcompilehelpers. NO nestedpatchZIPsorpatchinstalleror separateV33experimenttree. Allruntime model/material namespacesrenamed v30_rc1→v34 (QC,VMTpaths,materialdirs,index,helpers); SMDmaterialnamesremainoriginalmatchingpalettenames. Oldversionspreserved. CrowbaruserdownloadsoneZIP,unzip,copyaddon/materialstogamematerials,choosenormalQC.NoPythonrequiredforCrowbar.
Local fullsource tree compile/v34/. scripts/assemble_v34.py done1shot,16baseQCs+73V32replacementsbyteexact. Newkneeoriginalaliasstandardpart_knee.smd=V33proceduralshoes,additionalpart_knee_jackboots/combatboots.smdnearby,VRDrenamedknee_helpers.vrdandconnectedinstockmale04armyfieldQC. Newbodygroup4choices0shoes(lower0..2),1jack(3..5),2combat(6..8),3off;manualmatchingunchangedmechanics.Noauto.V33onlymale04field,other2fieldidentitiesoldgeometryunchanged. Stock58bones+4helpersonlynewknees;defaultrestfiles58unchanged.Sourcecollecthelperindex nowlocal_inputs_completeTruefor16solegacycollectbugavoided. 
IMPORTANTnewcompile/v34/rawSMD/VTA/VTF mostly HARDLINKS to immutablebase/payloadtoavoidmasscopy. NEVEReditinplace;atomicreplaceorindependentcopybeforegeometryedits,orelsecorruptbase/publishedpayloads. QC/VMTtextindependentlywritten.
QA: compile/v34/validate_inputs.py --hashes→16/16PASS,errors0; normalizesONLY4explicitallowedhelpersONLYon3male04fieldkneemeshesbeforecorebone-setcompare,requireshelperspresent,othermesh/identitychecksunchanged. V34helperrig enginecompatibilitystillUNVERIFIED. scripts/test_v34_integrity.py verifies73acceptedreplacementsand3newkneebytes,allothernonQCmodelsourcespreserved,oldruntime namespacerefs0,compileplan16. Tests reports/v33/V34_INPUT_VALIDATION.log,V34_INTEGRATION_TESTS.log,V34_COMPILE_PLAN.json; qa filesinsideZIP. Allreadmesexplicitnativecompiler/gameNOTRUN,backing/strapdefectsremain(212/387assemblyprobeetc),notfixedmerelybyV34number.
Packagingdoneprocessv34-b210e625 via scripts/package_v34.py;DO NOTRERUN. Workspacefree9.3MiBso largeZIP stored **/tmp/groennerland-v34-delivery/compile_sources_v34.zip** (transientnotpersisted!). /tmp has~773MiBfree. Localcompile/v34/PACKAGE_VERIFICATION.jsonpointstotmparchive; GitHubcanonicalcompleteverified.TemporaryGitLFSstorage /tmp/groennerland-v34-lfs/objectshardlinkssametmparchive. Publisherper-command -c lfs.storage=/tmp/...;defaultrepoLFSstorageunchanged. Don'tassume transientzipcache survivesfutureturn;canfetchfromverifiedGitHubifneeded. Repositoryworktreecompile/v34/compile_sources_v34.zipisLFSPOINTER,NOTdownloadabledeliverableworkspacezip.
Publication scripts/publish_v34.py completedprocessv34-github-f366e424 exit0 commit28115e28...+pushremoteheadverified+streamdownload226911952bytesSHAexact. Receipt backup/V34_PUBLICATION.jsonphasecomplete,publishedtrue,remote_archive_verifiedtrue. logsreports/v33/V34_PUBLISH.log. Repoworktreeclean. Publishedcompile/v34/metadata/README/QAreports/helpers+ZIPpointer; fullSMD/VTFtreeINSIDEsingleZIP(notduplicatedasGitplaintexttree). RootGitREADMEreplacedfrontwithsimpleV34oneZIP3steps,previousREADMEpreservedinsidecollapsibledetailshistory.Nochangeoldarchivesorcredentials. No nativecompile/game. Finalusershortsinglearchive+readmelink3stepsnotnewpatchinstructions.


## LATEST USER REQUEST: PUBLISHED NORMAL SMD + ZIPs TO GITHUB — COMPLETE
User «нормально положи и упакуй на гитхабе. Не надо ничего изобретатью» authorized actualGitHubpush. Repo DrStrasse/GroennerlandBackUpRepo main now **87066ccb5d1588df43211f639b734921287de2bd** (previous4e703bc6V32), clean. This is SOURCE DISTRIBUTION publication, NOT acceptedV33repair/nativecompile/game. LastacceptedgeometrypatchstillV32.
Plain ordinary Gittext SMD(noLFSfilter) paths sources/v32/modelsrc/... (ALL73changedSMD exactnormalnames), sources/v33_experimental/modelsrc/humans/male_04/army/field/ (3kneeSMD+VRD+model.qc, separatev33_experimentalmodelname). IncludesREADMEs/hashlistsknownissues. ScopeCHANGEDPARTSnotfullcharacters; baseV30stillrequired. Namedarchivespublishedbyteexactatcompile/direct_smd_sources/{V32_CHANGED_SMD_named_paths.zip,V33_EXPERIMENT_SMD_QC_VRD.zip}, SHAfiles. Optionalexistingcompilekitpublishedcompile/user_compile_kit_v1_bundle/{groennerland_user_compile_kit_v1.zip,README_RU.md,SHA256SUMS.txt,PACKAGE_VERIFICATION.json}. RootREADMEprependedsimple2rowtableSMDbrowse+ZIPdownload,baseV30link,explicitV33defects. No newgeometry/noinstallersinvented/noacceptedarchivechanges.
One-shot scripts/publish_named_sources_v32_v33.py ranprocesssmd-v32-v33-github-169acbfa: commit+pushSUCCESSandall3LFSarchivesdownloadedstreamSHAverified;thenanonymousrawHTTPS404duringextraverification. DONOTRERUNPUBLISHER(alreadycommitted/pushed). ResumeREADBACKONLYscripts/verify_named_sources_remote_v32_v33.py ranprocesssmd-github-80cac6cb completed0: independentSSHshallowpartialclonefetchedactualremoteGitblobdata,treeall78SMD/QC/VRDpathsidentical,all12distinctblobcontentsbytecompared. Tempreadbackcloneremoved. Final receipt backup/NAMED_SMD_V32_V33_PUBLICATION.json phasecomplete,publishedtrue,remote_archives_verifiedtrue,78paths,12distinctobjects. Logs reports/v33/NAMED_SMD_{GITHUB_PUBLICATION,REMOTE_READBACK}.log. FirstpublisherlogfailedONLYanonymousrawcheck,notpush;receiptfinaliscomplete. No rawHTTPavailabilityclaim; SSHauthenticatedreadbackverified. GitHubconnectorlookupunsupportedbutexistinggitSSHworkedauthorized.
AllnewZIPLFSobjectscachepreseededviahardlink toimmutablelocalarchives(savesdisk),worktreeZIPsLFSPOINTERS(normal). NewordinarySMDworktreefilesHARDLINKEDtopublishedpayload/stagedV33sourcesforlowdisk: NEVEReditinplace,atomicreplaceonly;avoidaccidentalpayloadmutation. CurrentGitclean,free13MiB. No credentialcontentcopied.
URLs use https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/87066ccb5d1588df43211f639b734921287de2bd/sources/v32/modelsrc and analogoussources/v33_experimental/modelsrc/humans/male_04/army/field. ZIPblobURLsamecommitcompile/direct_smd_sources/... GitHubDownloadrawfile. Finalusershorttable2rows+oneclarificationV33experimental;publicationactualcomplete.


## DIRECT NAMED SMD DELIVERY — latest user clarification
User asked «Так, а где файлы V33 /V32? Где их SMD?» Clarified previous kit nested V32 hash-named payload and V33 nestedZIP were inconvenient. Created direct named source archives WITHOUTinstallerdependency, originals unchanged:
- compile/direct_smd_sources/V32_CHANGED_SMD_named_paths.zip 34500561bytes SHA256004be16d6a34eccfba27ebab0420981f43587a671110cb8123fe4b28e4b7c518. RootV32_CHANGED_SMD/modelsrc/... has ALL73changedSMDwithordinaryexactfilenames(72humanservicebootlowerpaths+V31cyborgantennahelmet includedcumulativeV32),README_RU.txt,SMD_SHA256.json. Sixidenticalpayloadsetsserializedseparatelytoall72pathsintentionallyforuserconvenience. NOTfullbase.
- compile/direct_smd_sources/V33_EXPERIMENT_SMD_QC_VRD.zip 1614377bytes SHA256b6f3ee553bd7fd21aa5af394a40efaa221bd06ae72836e86e5c5a27623417268. RootV33_EXPERIMENT/modelsrc/humans/male_04/army/field:part_knee_shoes/jackboots/combatboots.smd +field_knees_experimental.vrd +model.qc(actualsamekitisolatednamespace/manual4kneechoices),READMEandhashes. MustcopyV30/V32fielddependenciesintoSEPARATEtreefirstandthenoverlaythese5files. Notwholecharacter; knownbacking/strapdefectsremain; nativecompileunrun.
BothZIPCRC+allSMDpayloadhashesverifiedagainstpublishedV32/stagedV33byteexact. AdjacentFILES_VERIFIED.json/SHA256SUMS.txt. NoGitHubpush. Sourcekit8.8MBpreviousdeliveryunchanged. Disk~20MiBfreeAFTERdirectarchives; donotcreatehugefullbinarypackagesordeletehistory. DirectSMDlinksavailablefrom staging/v33_knees_procedural/ andstaging/v32_cuffs_weightfit/modelsrc/.... WillpresentV32zipandlinkbothfinal.


## LATEST USER REQUEST COMPLETED — USER COMPILE KIT V1 (NOT PUBLISHED)
User: «Подготавливай к публикации и компиляции, чтобы я мог скомпилировать сам уже.» ask_user resolved BOTH: stableV32 + separate clearly experimentalV33. No further geometry edits requested/performed this turn. Last PUBLISHED still V32 4e703bc6..., originalsunchanged. No compiler/game run; no GitHub/Workshop upload.
DELIVERABLE compile/user_compile_kit_v1_bundle/groennerland_user_compile_kit_v1.zip,8810569bytes,SHA256bb924e7a8a54195863090a2ad0a74ec04ff7409a3522d1bf7670c620529d5f21,20members,allhashes/nestedpayloadverified. Adjacent SHA256SUMS.txt,README_RU.md,PACKAGE_VERIFICATION.json. Sourcekitdir compile/user_compile_kit_v1/. User must ALSO download originalV30baseZIP213249166bytesSHA18430ed6b822b8f2661f3dbd18b486520093ad6ae751972f1d198343f8589f88 from fixedca3f586bcommitURLinREADME. BaseNOTbundled(space/dedup);V32ZIPalreadyincluded,V31includedthroughV32. OfflinePython3.11stdlibonly,WindowsnativeStudioMDLfromuserlegitGModinstallation,3GBsourcefreespace+gamematerialsoutputs.
Kitprepare.py --base-zip PATH --destination NEWPATH creates independentextractedstable_v32(16originalQCs+73V32replacements) andv33_experimental(onlymale04armyfield),hashguardedfreshdest,noeditingacceptedtrees. Preparerrequiresdestnotexist; .preparing-* retainedonfailure. V32installerusesdedupidenticalINSTALLEDSMDs(writeownchangesviaindependentcopies/atomicreplace). Experimental sourcescopyactualstablefieldlocaldependencies,replaceonlykneeQCblockandmodelname,removeoldpart_knee,add3candidates+VRD. QCmodelnamegroennerland/v33_experimental/humans/male_04/army/field.mdl,materialsstillV30namespace,VRDconnectedvia$proceduralbones. knee0shoesforlower0..2,1jackfor3..5,2combatfor6..8,3off;NOautobodygroupswitch. Existing58bonespreserved4helpersaddedinnewkneeassets;otherreferenceassetsoldrigallowed(nativecompilercompatibilityUNVERIFIED). Noidentityextension/fakeanimation.
kitlib.py supplieshashes/extractionguard/experimentalQC/newindex/manifest/buildplan. verify.py hashesstable1403fileswV32overrides+16dependencyvalidator,experimental27filesreceipt/includedpayload4hashes/VRDandbodygroupnames/namespace. build.py --workspace PATH --target stable-service|stable-all|v33 --studiomdl EXE --game DIR --install-materials --collect --acknowledge-diagnostic (can--variant one). --dry-run nowritesgame/nocompiler. target12/16/1sets. Nativeoutputsbackedupinbuild_logs beforecompiler,calls shell=False,cwdQCfolder,checks exit0/lognonempty/noERRORFATAL/freshcompanions/Sourcechecksumchecker;v33additionallyrejectunusedquatinterpboneandinspectMDLv48/v49fouractualproctype2bones(stdSDKboneheaderoffsetsconfirmedofficialstudio.h). Optionalcollectioncopymodelsonlyworkspace/collected/target/models;useradds stableaddonmaterials separately. MaterialinstallwritesonlyV30namespaceandmayreplaceusereditedmaterials(explicitREADMEwarning). Oncompilefailnoautomaticgamerollback;backupsprovided. DoesNOTcalllegacycollect_compiled.py(itexpectsnonexistentindexlocal_inputs_completefield);allnewinstructionsusebuild.py.
QA:9unitsoftwaretestsPASS(in-memorysyntheticheaderfixtureonly,NOsyntheticMDLfilewritten),archiveSHAcheckonlyPASS;actualintegrationusingreadonlyhardlinkteststable+existingacceptedV32overlay ->1403sourcehashesPASS,16/16validatorPASS,experiment27filesPASS,builddryrun12/16/1PASS,mutatedexperimentalQCcorrectlyrejected,58stocknodeprefixpreserved,nestedZIPCRCpass. Fullfresh1.5GBunzipNOTrepeatedinsandboxbecausefreespace;explicitqa/PUBLICATION_CHECKLIST saysso.Userprepareextractsindependentfilesnotsharedtesthardlinks. ActualzipdeliveryextractedtotemporarynewpathWITHSPACES,unit9+preparecheckonlyPASS;destunchanged,tempdeleted. Reports reports/v33/USER_COMPILE_KIT_{UNIT_TESTS_FINAL.log,INTEGRATION.json,INTEGRATION.log,PACKAGE.json,ARCHIVE_SMOKE.json}. No false nativecompileclaim.
One-shot scripts/package_user_compile_kit_v1.py completed;DO NOTRERUNunchanged(archiveexistsguard). Changes requirev2/versionednotoverwritealreadydeliverablearchive. Kit19hashedfiles+manifest=20archiveentries. NoEXE/DLL/credential/modelbinary. qa/{V33_KNOWN_ISSUES,V32_PATCH_README,BASE_V30_KNOWN_ISSUES} plusgeometrytestJSON/VRDnumericfailincluded. PUBLICATION_CHECKLIST listsnativechecksUNEXECUTED. PresentmainarchiveandlinkREADME+fixedbaseURLinfinal. UseraskedprepareNOTactualpush; kituploaded_or_published=False.
Remaining geometryissuesunchanged: V33backingstretch.00263..1.82868,strapsmin−.14301,VRDroundtrip117/129at.0001limitmax.000182,completeassembly212/387failsdespitecup774/774contacts/rigidity129/129. NoSourceenginevalidation. Elbowsinventoryonly. Free~55MiBnow,preserveallacceptedhistory.


## LATEST V33 CHECKPOINT — PROCEDURAL RIG EXPERIMENT, STILL UNACCEPTED
User latest «Дальше». Read reports/v33/REPAIR_STATUS.md new TOP SECTION. V32 unchanged/latestpublished; no install/QC/package/commit/push. ALL processes done.
1)scripts/sweep_rigid_knee_v33.py completed process-45b85f07, reports/v33/RIGID_PLACEMENT_SWEEP.json:60shape/offsetcases(2foot2sides5dz3rz),43DESIGNposes: simplyloweringsmallrigidCalfpadfailscoverageorcontact. No acceptedgeometry.
2)Bandfit experiment scripts/build_knee_bandfit_v33.py/test_knee_bandfit_v33.py completedprocess-619c97e1,staging/v33_knees_bandfit,reports/v33/bandfit; static3PASSbutstrap482/774vs657prior, min−.27521/maxdist.53885(overall228/387). Tangenthalfspaceoutwardcorrectionfailsconflicting/deformednearestsurfaces;REJECTgeometry. ItDIDfixnonmanifoldseamsbysplittingdisconnectedtrianglefansatpointtouchboundaryverticesbeforerimextrusion.
3)Separatedgoodtopologyfixonly: scripts/build_knee_topofix_v33.py/test_knee_topofix_v33.py,process-461b3724done,stage/reportstopofix. Sourcepointpositionscontactunchanged,static3PASS,overall246/387. No cupstrainfixforflexbranch.
4)ResearchrealSourcehelperbones: fetched https://developer.valvesoftware.com/wiki/$proceduralbones chunks0..3: specificallymentionsEngineerTF2kneepadsusingproceduralhelpersroughlyhalfrotatingkneeflex. VRDhelpernames,parentconstraints,32triggerlimit,anglesDEGREESXYZ,basepos+triggerpos. PublicofficialSDK source https://raw.githubusercontent.com/ValveSoftware/source-sdk-2013/master/src/public/bone_setup.cpp decodedcp1252 downloadedinmemory(notinstalled) extractDoQuatInterpBone saved reports/v33/SOURCE_QUATINTERP_REFERENCE.txt. Formula w=max(0,1-2acos(abs(qdriverdotqtrigger))/tolerance),normalizeweights,alignandaccumquatthenQuaternionNormalize. DO NOTuseleakedsourcewebresult.
5)Oracle feasibility scripts/probe_rigid_helper_v33.py completedprocess-c6d8458b, reports/v33/RIGID_HELPER_FEASIBILITY.json: bestproperrigidKabschfitactualgarmentbarycentrictrajectories,surfacequadricrx1.58rz1.5center−.5. Perposeoutwardcorrectionmax.25;172/172surfaceprobepass(2foot2sides43poses). OracleisNOTengineimplementationsodonotclaimacceptance.
6)Standalonetriggerinterpolation scripts/test_helper_driver_v33.py learned14uniqueactualkneerelativequaterniontriggersfrom37trainingstatesonly,25degreeconeFIXEDbeforeeval; old6heldoutsnotincludedintable. JSON reports/v33/HELPER_DRIVER_TEST.json:172/172 incl24/24heldout. Expandedall3lampass via scripts/test_helper_driver_lampass_v33.py reports/v33/HELPER_DRIVER_LAMPASS_TEST.json:516/516 incl72/72heldout. Onlysurfaceprobesnotmesh/Game. Bugcaughtandfixed: mathutilsVector4.normalized()doesNOTnormalizequaternioncorrectlyhere;MUSTq=Quaternion(acc);q.normalize(),notQuaternion(acc.normalized()). Prior169/172hadnonorthog.177andinvalid;latestallpassorthog~8e−7.
7)Actual local proceduralsourcebranchcreated: scripts/procedural_knee_v33.py adds4helpersnamesGroenKnee_Shoes_L/R,GroenKnee_Jack_L/R,parentsoriginalThighs,driveroriginalCalfs;shoes+combatsharepair. 58stocknodes/framesEXACTPRESERVED,62total; noexistingbonechanges. helpersdefaultworldorientationIatCalfjoints. ActualVRDexportfilewrittennotQCconnected. ProceduralFKhelpermatricesstandaloneformula. scripts/build_knee_procedural_v33.py ->staging/v33_knees_procedural/{part_knee_shoes,part_knee_jackboots,part_knee_combatboots}.smd andfield_knees_experimental.vrd. 13060/13260/13060tri,40closedparts. cupall100%onehelperbone,lugsfollowhelper,tabendblendstoband. quadricmatchesoracle+.02outwardextra,foamfronthelper/rearclothUNACCEPTABLEdeformationstill. SourceoriginalV30andacceptedpatchesunmodified.
8)process-050b8d30donebuild+scripts/test_knee_procedural_v33.py: reports/v33/procedural/KNEE_TESTS.json static3/3PASS,BST3/3exact0error;densecupback774/774PASSmin+.00333859,maxdistance.93573958;foam726/774min−.0313056,maxdistance.215216;strap657/774min−.14301,maxdist.254062;foamEuclideanthickness.002632..1.828682->FAIL;overall212/387NOTaccepted. Compositecountlowerthanpreviousbecausefrontfoamrigidnowshowsrealcontactslippage. Original37+6heldoutFKposes,noactualgameanimations/compile/fullvolumecollision.
9)Independent scripts/check_procedural_rig_v33.py readsactualVRDtextbacktriggersandcomparesFKtoJSON,stock62nodebindpreservationandrigidedges. reports/v33/procedural/RIGIDITY_AND_VRD_TEST.json: cupedge ratios.99988166..1.00011305 -> rigidity129/129within1%;matrixroundtripmax.00018215>fixed.0001limit -> only117/129combinedPASS. DoNOTsilentlywidentolerance;exportparser/floatnearalignedquaternionnumericsneedinvestigation. ActualSDKcompile/runtimeunverified.
10)Renderer scripts/render_knees_procedural_v33.py process-8f02603ddone;design/v33/procedural_qa/rigid_helper_rest.png +rigid_helper_crouch.png,actualSMDUV/VTFpaletteandstandaloneproceduralFK,notSource. Crouchviewed:cuppreservesroundshapeunlikeoldstretch;backinghasuglyextendedblackflapsandremainsREJECTED. Willpresentdiagnosticcrouchonlynotrelease. Disk~65MiBfree. Don'tdeleteoriginals/history;allnewbranchreportsretained.
Next:fixbackingconstructionnotstretchwholethicknessbetweenrigidcupandcloth(slip-mountedthinclothbackingvsseparaterigidfoamreturnmaybeconsider),strapcontactindependently,VRDroundtripnumericalerror;thenproperintegrationwithonefieldQC9lowerstates,Sourcecompiler/gamevalidationandallidentities. No fakeboneanimations. Elbowsstillinventoryonly,notrepaired. No V33 packager/publisheryet.


## V33 CHECKPOINT — completed tests, ALL CANDIDATES UNACCEPTED
Read reports/v33/REPAIR_STATUS.md FIRST. All processes completed. V32 remains last accepted/published, no V33 install/QC change/package/commit/push. Rigid branch stage v33_knees_final got 0/387 motion composite PASS and static3FAIL; cup rigid maintainsedge lengths but detaches2.633u. Flexbranch completed process-bfa51c65, tests152/387 PASS static3PASS (but NOT accepted). Render process-31c2ff72 completed five images design/v33/flex_qa/; rest/crouch images viewed. Visually fits but cup elongates drastically. Important NEW independent scriptmeasure_knee_strain_v33.py / reports/v33/SHELL_EDGE_STRAIN.json: flex/contactcupedge lengthratios .6425767..2.3403716, rigidcriteria only27/129cases. Rigidfinal ratios .9999458..1.0000468,129/129. Thus flexible cup is NOT replacement rigid protective cup; do not publish basedoncontactpassalone.
New branch scripts/build_knee_contact_v33.py/test_knee_contact_v33.py completedprocess-c1914878, stage staging/v33_knees_contact/,reports/v33/contact/. Cuts actualgarmenttriangleszslabs±.30with2xsubdivision, radialinner/outeroffset .085/.145, bandanchorsmatchactualgeneratedvertices; foamoffset .065. Outputs13060/13260/13060tri. Test246/387contactcomposites PASS but static3FAIL(onebadedge in2shoebands/1jackband; no blanket patch); cup774/774,foam726/774min−.031306,maxdistance.215216;strap657/774min−.143010,maxdist.254062. Also same fatalcupstrain. No Sourceactualanimations/compile/fulltrianglevolumecollision. Do NOTcalllatestbranchfinalorfixorinstall. 
Next work must solve rigidcupplacementvsjointwithoutfakebone or acceptably boundedcompliance; fix conformbandbadedgeandposecontact. Existingcontacttestsallow maxgap1.0cup/.22foam/.30strap;−.02/−.03/−.03min; do notloosenjusttoPASS. Cupstrainnowadditionalmandatorycheck. Could explore centerlowerandsmallerrigidcup within Calf-supported zone, checkcoverage/appearanceandmotion. Adding Sourceproceduralbones notimplemented. Need identifyactualelbowcomponentsbeforechanges. Renderer images flex are DIAGNOSTIC ONLY, notaccepted. Main statusdocument explicit.
# Грённерланд — единая память проекта

**Обновлено:** 14 декабря 2026 года.  
**Назначение:** основной справочник для продолжения работы над авторскими Source/GMod-моделями, дизайном униформы, снаряжением и технической доводкой.  
**Полевой человек:** `design/v04/human_mounts_v04.blend`.  
**Текущие ведомственные офисные/парадные копии V11:** `design/v11/{fg,orpo,army,sec}_{office,parade}.blend`. Основа V10 и предыдущие версии сохранены отдельно.  
**Парадное исследование киборга V05:** `design/v05/cyborg_parade.blend`.  
**Передача инструментов/структуры V12:** `toolchain/NEXT_AGENT.md`, `toolchain/LOCK.json`, `source/`, `release/`, `reports/`. Инструменты архивированы; готовых новых скомпилированных моделей пока нет.  
**Текущий статус:** полевой человек V04, восемь ведомственных офисных/парадных копий V11 (форма от V06, фуражки V07–V08, погоны V10), отдельный диагностический экспорт Source и парадное исследование киборга V05. **V09 автор в целом оценил положительно, но потребовал довести объём и размещение. V10 ещё не утверждена. Не финальные подтверждённые GMod-сборки.**

> Начинать продолжение работы с разделов 1–4 и 9–11. Не повторять уже завершённую подготовку архивов. Не терять замечания автора при переходе к другой модели. Этот документ — проектная память в файле, а не переобучение модели и не гарантия автоматической памяти в другой беседе. Для переноса проекта в новый чат передать этот MD вместе с нужными ассетами.


## Актуальные замечания автора и обязательные проверки — 14.12.2026

Этот блок — актуальное дополнение к общей истории ниже. Старые записи «в работе», «только локально» и «не выгружено» описывают состояние на момент записи; для последней загрузки смотреть самый новый раздел резервирования и его отчёт.

### Погоны: замечание к V08, которое нельзя потерять

> «Погоны сравни. У тебя плетение никакое. Тонкая слишком.»

- **Что отвергнуто:** плетение V08 выглядит как тонкий одиночный проволочный шнур с большими пустотами, а не как плотная плетёная основа погона. Это замечание относится именно к плетению, а не является отказом от всей формы или схемы званий.
- **Визуальный ориентир:** плотная широкая объёмная коса из многожильных жгутов с читаемым чередованием «сверху/снизу», занимающая большую часть ширины погона. Недостаточно просто утолстить прежние две петли. Не оставлять свободно обрезанные концы; концы должны быть конструктивно убраны/закреплены.
- **Настоящий референс плетения:** `uploads/Screenshot_20261214-175939.png`. `Screenshot_20261214-175919.png` и `Screenshot_20261214-175844.png` показывают старый рендер V08 для сравнения, а не образец желаемой косы.
- Референс используется для формы и плотности плетения. Он **не разрешает менять авторские звания, ведомства, знаки или переносить историческую символику**.
- Сохранить подтверждённую систему: плетение с №9; серебристое №9–12; золотое №13–16; №13–15 с 1/2/3 крупными золотыми ромбами; №16 с авторской эмблемой. На обоих плечах одинаковые знаки. №0–8 не переделывать без отдельной причины.
- **Что сделано в V09:** новая коса из трёх широких переплетённых жгутов, по семь геометрических шнуров в каждом; концы убраны в подложку. Знаки приподняты целиком на креплениях, чтобы не прорезать косу. Это техническое решение ассистента по референсу, **не отдельное требование автора о точном количестве жил**.
- **Статус приёмки:** показана новая V09 и сравнение в одинаковом ракурсе. Автор поручил выгрузить версию, но явного утверждения качества нового плетения ещё не дал. Поручение сохранить/выгрузить не считать утверждением внешнего вида.
- **Что проверять дальше:** плотность и силуэт в сравнении с референсом; настоящие проходы жгутов сверху/снизу; отсутствие заметных самопересечений и свободных концов; посадку на обоих плечах; читаемость звёзд/ромбов/эмблемы; приемлемость детализации после bake/LOD в игровом масштабе. Тесты весов и отсутствие нулевых треугольников не доказывают отсутствие коллизий.

### Остальные недавние замечания остаются обязательными

- Ромб фуражки ниже на 2–3 мм, цельный и жёсткий; верхний угол не должен повторять складку или перегиб ткани. В V08 сделан сдвиг 2,5 мм в принятом масштабе модели. В V09 фуражку не меняли.
- Единая форма фуражек на основе понравившейся парадной; ровная лента; козырёк целиком чёрный, без захода зелёного материала. Не возвращать старую ошибочную окраску по высоте/центроиду.
- Цвет полос с №1 ведомственный: пехота жёлтый, жандармерия красный, полиция голубой, Комитет/Гестапо тёмно-синий. Не подменять авторский канон исторической схемой.
- Названия специальных званий №5–15 не заданы: не выдумывать. Точная авторская эмблема №16 всё ещё не воспроизведена: используется явно обозначенная приближённая реконструкция, нужен настоящий исходник.
- **Важно об именах файлов:** новый `uploads/image-4.png` сейчас является скриншотом GitHub Deploy key, а не ранее отсутствовавшим исходником эмблемы. Совпадение имени не означает, что логотип получен.
- Сохранять отдельные версии и реальные Blender-рендеры; исходники не перезаписывать. Единый Markdown обновлять вместе с изменениями. Новые модели не объявлять проверенными в Source/GMod без соответствующей игровой проверки.

### Сохранение на GitHub

Автор отдельно напомнил: «Не забудь замечания мои дополнить и дописать в Markdown». Этот блок добавлен до выгрузки V09; он должен попасть на GitHub вместе с моделями, рендерами, скриптами и исходными скриншотами замечаний. Ссылки и фактический результат загрузки фиксировать после успешного push и проверки. Пароли, токены и приватные SSH-ключи в проект/репозиторий не включать.

## Содержание
1. Актуальное состояние и ближайшие задачи
2. Требования автора и предоставленная свобода
3. Авторский мир и ограничения интерпретации
4. Дизайн ведомств, людей и киборгов
5. Инвентаризация исходных наборов
6. Аудит армии и ORPO до изменений
7. История разработки V01–V04
8. Шлем, глаза, VTA и физика: техническая память
9. Нерешённые вопросы и критерии готовности
10. Карта файлов и надёжная выдача рендеров
11. Ошибки, которые нельзя повторять
12. Среда, инструменты и воспроизведение
13. Ссылки на ранее сохранённые рабочие сцены
14. Протокол обновления этого документа
15. Полная спецификация дизайна V01 — предложение, не утверждённый канон
16. Постоянный рабочий QA-чек-лист

---

## 1. Актуальное состояние и ближайшие задачи

### Последнее решение автора — переход к офисным и парадным комплектам
V04 в целом нравится, фонарь нравится. **Вопросы к расположению передней плиты остаются; плита не утверждена.** Не останавливать на этом дальнейшую работу. Новый приоритет: люди и киборги, офисные/парадные варианты, фуражки и прочее для людей. Начать на авторской офицерской основе, не копировать личный образ Грённера целиком; киборгу отдельный офисный комплект не нужен. CWTC используется только как исследовательская база, принадлежность к армии не установлена.


### Новая группа V05 — изготовлена 14 декабря 2026 года
Три самостоятельные рабочие копии, а не 25 готовых комплектов. Оригиналы авторских сцен и V04 не изменялись.

**Человек, офисный** — `design/v05/human_office.blend`. Основа `output/Groenner_SMD_workbench.blend`, male_04: авторский стоячий воротник, китель, брюки, обувь, голова, руки, фуражка и нейтральные погоны. Укорочен низ кителя ниже талии, убраны старые печатные/исторические знаки за счёт замены материалов, добавлены поддержанные поверхностью прорези карманов/центральная застёжка, предложенный нейтральный нагрудный идентификатор. Руки оставлены с исходной кожей, не окрашены под ткань. Фуражка получила более низкую/узкую тулью и нейтральный геометрический значок.

**Человек, парадный** — `design/v05/human_parade.blend`. Сохранён длинный авторский китель, более тёмная ткань, узкая металлическая отделка, отдельный плоский кожаный пояс с пряжкой, перчатки, парадная отделка фуражки. Это сдержанное первое предложение, не утверждённый комплект рангов/наград. Личный двубортный образ Грённера не копировался.

**Киборг, парадное исследование** — `design/v05/cyborg_parade.blend`, исходник `forces_output/cwtc/cwtc_workbench.blend`. CWTC — только база для исследования формы, **принадлежность к регулярной армии не установлена**. Сняты полевые подсумки/кобура/паховый щиток/радио/рюкзак/каска/ведомственные бейджи. Исходная цельная форма/ботинки/механическая голова/оптика сохранены и перекрашены. Новые нагрудный и спинной кожухи, уплотнители, центральный технический шов и три небольшие статусные вставки. Никаких человеческих погон, наград, фуражки или обязательной повязки. Это начальное исследование парадного технического корпуса, не финальная утверждённая переработка всей анатомии киборга.

**Важные исправления в процессе:**
- Первый радиальный пояс ошибочно захватывал A-позные рукава. Переделан: лучи из центра туловища наружу, настоящая плоская лента с толщиной, не трубка.
- Первая обводка воротника киборга попала на плечи; узел удалён, неподдержанной проволоки нет.
- Попытка аналитически выровнять исходную грудь CWTC создала пересечения у краёв. Полностью отменена. Финальный исходный торс не деформирован этим приёмом; новый гладкий кожух имеет возврат периметра к реальной поверхности.
- Небольшие вырожденные грани декоративной вставки фуражки удалены отдельной очисткой; проверка после неё — ноль.
- Первоначальная inverse-distance интерполяция весов швов давала скачки при повороте туловища. Заменена **барицентрической интерполяцией на ближайшем исходном треугольнике**. Мягкие детали наследуют реальные веса кителя, максимум три влияния, сумма нормализована.
- Жёсткие новые кожухи/уплотнители/статусные вставки киборга привязаны как единый жёсткий узел к `NPCMedium-Spine2`, а не растягиваются как ткань. Посадка в больших позах пока не принята.

**Фактическая статическая проверка после очистки/перевзвешивания:**

| Сцена | Меши / новые | Треугольники | Кости | Невзвешенные / плохие суммы | Макс. влияний | Нулевые грани | Меши без UV |
|---|---:|---:|---:|---:|---:|---:|---:|
| Человек — офисный | 24 / 18 | 15606 | 58 | 0 / 0 | 3 | 0 | 0 |
| Человек — парадный | 28 / 22 | 18274 | 58 | 0 / 0 | 3 | 0 | 1 |
| Киборг — парадный | 11 / 8 | 35869 | 75 | 0 / 0 | 3 | 0 | 2 |

У всех трёх исходные rest-матрицы костей и иерархия **сравнены с соответствующей авторской сценой: совпадают**. Человеческий ValveBiped — 58 костей; CWTC NPCMedium — 75, это не тот же риг. UV присутствует у большинства деталей, но **наличие UV не означает финальный атлас**: пояс человека и два кожуха киборга пока без UV; Source-материалы/бэйк не подготовлены.

**Небольшие синтетические позные тесты новых деталей** (`*_pose.json`): локальный поворот головы 35°, туловища 15°, плечевых костей 25°. Порог флага: ребро длиной >0.03, растяжение >1.6 либо сжатие <0.55. После исправления весов флагов нет; максимальные отношения длин: офисный человек 1.2748, парадный человек 1.2551, жёсткие новые узлы киборга 1.0001. Это **не проверка коллизий/касания**, не полный набор анимаций, не Source-runtime; отсутствие флагов не означает финальную посадку.

**Не сделано:** финальная развёртка/атлас/бэйк/VMT/VTF/LOD; Source export/compile/GMod; полная анимационная проверка посадки; перенос и проверка лицевых flex/VTA для новых офицерских комплектов; физика для этих трёх сцен. Глаза/лицо здесь унаследованы от исходных workbench, не выданы за V03-решение полевой модели. Прежние проблемы V04 — плита, глубокий сгиб колена, AU12/AU18 и Source-runtime — остаются отдельными открытыми задачами.

**Выдача:** `design/v05/Renders_V05.jpg`, `Preview.html` со встроенными PNG без JS, девять прямых `*_front/detail/back.png`, `Renders_V05_PNG.zip`, `V05_Working_models.zip`. Оценки автора по V05 ещё нет. Геометрические значки — только предложенный дизайн без утверждения ранга/ведомства.

**Воспроизведение V05:** `scripts/build_service_v05.py` (офисный; `-- --parade` для парадного) и `scripts/build_cyborg_parade_v05.py` от исходников; затем `finish_service_v05.py` → `clean_service_v05.py` → `refine_service_weights_v05.py` → `check_service_v05.py` → `pose_service_v05.py`. Позные тесты ничего не сохраняют. Финальные изображения строятся из сохранённых нейтральных копий `render_service_v05.py`, упаковка `package_service_v05.py`. Одного исходного build для воспроизведения финала недостаточно. Пакованные материалы компактированы, ненужные текстуры/исторические bodygroups и устаревшие UI-скрипты удалены только из новых копий.

### Что действительно сделано
- Подготовлены исходные офицеры/учёные, Александр фон Грённер, наборы ORPO, регулярной армии и CWTC: материалы, отдельные Blender-сцены, инвентаризация и настоящие рендеры.
- Выполнен первоначальный статический аудит армии/ORPO.
- Создан дизайн-проект пяти ведомств: **25 базовых комплектов в спецификации** — у людей по три, у киборгов по два.
- Реально изготовлены два первых полевых объёмных макета V01: человек армии и исследование киборга на базе CWTC. Это не означает, что все 25 комплектов смоделированы.
- V02–V04 развивают **только человеческий полевой комплект army_male_04**. Киборг остался на V01. На момент V04 офисные/парадные комплекты существовали как спецификация; теперь первые три рабочие сцены V05 изготовлены (см. ниже). Остальные ведомства не смоделированы автоматически.
- В V03 новое снаряжение привязано к исходному ValveBiped-ригу, восстановлены кадровые лицевые shape keys с оговорками, созданы синтетические позные тесты и пробный атлас снаряжения.
- В V04 исправлялись посадка, крепления, углы установки, форма подсумков, нашивка, надписи, швы, пряжки и касочный модуль.
- После жалобы на рендеры исправлена **выдача изображений**, а не модель: создана статическая HTML-галерея, JPG-лист, прямые PNG и ZIP. В этой последней операции новые Blender-рендеры не выполнялись.

### Последняя рабочая версия
`design/v04/human_mounts_v04.blend` — 1 832 795 байт на момент записи.

По `design/v04/mounts_after.json`:

| Проверка | Результат |
|---|---:|
| Видимых мешей, включая отдельную фурнитуру и текст | 379 |
| Треугольников визуальной геометрии | 63 760 |
| Неназначенных вершин | 0 |
| Сумм весов вне допуска 1e-5 | 0 |
| Максимум влияний на вершину | 3 |
| Треугольников площади < 1e-10 | 0 |
| Объектов без UV-слоя | 73 |

Это показатели **текущей рабочей детализированной сцены**, не согласованный игровой бюджет и не доказательство отсутствия всех пересечений.

### Приоритет следующего технического этапа
1. Довести **анатомическое движение наколенников и контакт с одеждой при глубоком сгибе**, а не только посадку в стойке. Текущий rigid-Calf вариант не принят для всех углов.
2. Локально разобраться с деформацией исходной одежды в коленях и плечевом поясе.
3. Разрешить неоднозначные записи исходного VTA в AU12/AU18; оформить ременные лицевые корректоры для Source, а не оставить только Blender-драйверы.
4. После стабилизации геометрии подготовить игровую топологию/LOD, UV и финальное запекание. **Атлас V03 устарел после V04.**
5. Подготовить и проверить экспорт/компиляцию Source, затем реальную работу в GMod: анимации, взгляд, мимика, bodygroups, ragdoll и physgun.
6. Затем развивать остальные комплекты, сохраняя различия ведомств и людей/киборгов. При новом прямом задании автора приоритеты можно менять, но открытые проблемы не считать закрытыми автоматически.

---

## 2. Требования автора и предоставленная свобода

### Основная задача
Разработать концептуальный дизайн и реальные модели униформы/снаряжения солдат и офицеров Регулярной Армии, Полевой Жандармерии, Полиции Порядка, Комитета и Гестапо. Облик Грённера — отдельный командный образ того же киберпанкового мира.

### Главные формулировки автора
- «Киберпанк должен ощущаться, порядок, строгость, стиль».
- «Форма для солдат людей и киборгов должна быть разная».
- «Разрабатывай концепт, моделируй, делай».
- «Концепт в целом мне нравится, но больше деталей, креплений, ремней и прочего».
- «Все мелочи, недочёты в старых моделях ты можешь править свободно. У тебя полная свобода».
- «Мне главное чтобы оно выглядело нормально, детализировано, а не просто как что-то висящее в воздухе».
- «Всё должно быть логично, строго, официально, по киберпанковски, в немецком стиле».
- «Относись более детально и внимательно к работе с моделями».
- «Рендеры сделай рабочие».

### Свобода и ограничения
- Не запрашивать отдельное разрешение на каждую мелкую техническую правку, перепосадку, необходимое соединение/переименование или исправление недочёта: автор предоставил свободу.
- **Не перезаписывать исходники.** Делать новые рабочие версии. Свобода правок относится к рабочим копиям.
- Раннее правило «одна согласованная правка за раз» относилось к начальному этапу. Последующее разрешение на самостоятельную техническую доводку шире. Сохранение исходников и честное обозначение статуса остаются обязательными.
- Свобода моделирования не означает свободу придумывать неизвестные функции ведомств, сюжетную принадлежность или менять авторский лор без основания.
- Не подменять реальные модели генеративными картинками. Показывать настоящие рендеры Blender и явно различать концепт, статический макет, привязанную сцену и готовую игровую модель.
- Не выдавать отсутствие NaN и нормальные суммы весов за доказательство безупречной деформации/посадки.
- Не давать обещание «всё идеально» без проверки в целевом движке.
- Автор хочет опираться на его модели, старые работы и исправления, а не получать случайный «нейрослоп». Файл фиксирует проектные решения; это не переобучение нейросети.

### Замечания к деталям и геометрии
- Проверять шлемы, подбородочные ремни, фонари/датчики/камеры, наушники, очки, подсумки, пояса, кобуры, пряжки, надписи и их носители.
- Искать висящие квадраты, необоснованные зазоры, пересечения, неверные углы поворота, неподходящие наложения и форму примитивов.
- Проверять весь узел: **предмет → крепление → несущая часть → тело**. Присвоенная кость не заменяет геометрическую опору.
- Ткань, жёсткая защита, металлическая рамка и оптический прибор не должны выглядеть как одинаковые масштабированные кубы.
- Реальный прямоугольный прибор допустим, если у него осмысленная конструкция, толщина и крепление; запрета на любую прямоугольную форму автор не вводил.
- Проверять надписи: поверхность, угол, носитель, отсутствие отрыва, пересечения и срезания фаской.
- Проверять боковые/нижние/задние ракурсы, не прятать дефекты удачной камерой.

### Требования к ригу и движению
- Жёсткие веса там, где деталь должна сохранять форму; контролируемые переходы на ткани/суставах. Не размазывать всё автоматическими мягкими весами и не делать весь персонаж статуей.
- Меши не должны разлетаться или отрываться при спавне/анимации в GMod.
- Отдельно проверять глаза, VTA/мимику, анимации и физику.
- Физическая оболочка упрощённая, достаточная для ragdoll/хватания. Не плодить физические тела для всей мелкой фурнитуры.
- После изменения геометрии проверять веса снова; после изменения геометрии/UV признавать старое запекание устаревшим.

---

## 3. Авторский мир и ограничения интерпретации

По словам автора:
- Александр фон Грённер сверг нацистскую верхушку.
- Грённерландский Рейх — денацифицированная военно-научная технократическая диктатура с приоритетом армии и науки.
- СС распущено и запрещено после судебного разбирательства.
- Гестапо реформировано; часть функций передана Комитету.
- Регулярная Армия и Feldgendarmerie — отдельные структуры.
- Ранее `male_09` обозначался для Комитета.

**Не выводить канон из технических имён файлов.** Например `Rank_SS.smd`, `SSRank_Reichfuhrer`, `waffenss` и имена CWTC — данные исходных ассетов, а не автоматическое утверждение о современной сюжетной принадлежности. Не возвращать запрещённую в лоре символику через исторические шаблоны.

### Предоставленные визуальные ориентиры
- Образ чёрного офицера с K на головном уборе.
- Изображение промышленных рабочих и тяжёлой охраны с красными световыми элементами.
- Схема четырёх ведомственных эмблем с заголовком «Правоохранительные и специальные службы Грённерландского Рейха».

Принадлежность чёрного офицера и тяжёлой охраны не установлена автором однозначно. Не объявлять их произвольно конкретными службами.

На схеме: FG — жёлтая гамма; ORPO — голубая окантовка/зелёные буквы; KOMITET — серая; GESTAPO — тёмно-синяя/красная/серая. Точное размещение всех новых эмблем на форме не утверждено. Не заменять авторские эмблемы выдуманными.

---

## 4. Дизайн ведомств, людей и киборгов

### Задано автором

| Ведомство/персонаж | Заданные цвета и признаки |
|---|---|
| Комитет | Предпочтительно чёрная униформа; тёмно-голубые лампасы, окантовки и подобная отделка |
| Гестапо | Предпочтительно чёрная униформа; тёмно-голубые лампасы и окантовки |
| Полевая Жандармерия | Красная длинная `MP_Armband`; соответствующие знаки Feldgendarmerie / Military Police |
| Полиция Порядка | Тёмно-зелёный и голубой |
| Регулярная Армия | Конкретная палитра прямо не установлена; серо-зелёная V01 — предложение ассистента |
| Грённер | Индивидуальный киберпанковый образ; тот же характер нужен ведомствам |

### Гардеробы
- **Люди:** полевой, офисный, парадный.
- **Киборги:** полевой и парадный. Отдельный офисный вариант не запрошен.
- Киборги по сути биороботы. Им не нужна обязательная человеческая система погон, медалей и наградных рядов. Допустимы отметки на воротнике/рукаве, узкая повязка, знак или значок; не обязательно всё сразу.
- Разница людей и киборгов — конструктивная, не одна форма с заменёнными головой/руками.
- Кибернетическая парадность предлагается через чистый силуэт, закрытые трассы, аккуратные кожухи и единообразие, а не через человеческие ордена. Это направление предложения, не готовый утверждённый комплект.

### MP_Armband — нельзя забывать
Это **длинная нарукавная повязка нового образца**, обычно крепящаяся к погону. Не старая короткая лента вокруг рукава. Автор ссылался на военную комендатуру Беларуси, военную полицию РФ и США как ориентиры конструкции; независимая историческая проверка не проводилась.

Для Жандармерии красная длинная повязка остаётся заданным маркером. Допустимость узких повязок киборгов не означает автоматического укорочения `MP_Armband`. Кибернетический вариант крепления к плечевому узлу без декоративного погона — предложение, не уже изготовленная система.

### Предложения V01, которые не считать утверждённым каноном
- Строгий технологичный язык: функциональные модули, защищённые разъёмы, интегрированная связь; не неоновые контуры на всём теле.
- Армия: серо-зелёный/графитовый, компактная броня, узнаваемая каска.
- Комитет: закрытая симметрия, прямой борт, прямоугольные вставки.
- Гестапо: смещённый борт, диагональные линии, более вытянутый верх.
- ORPO: тёмно-зелёная основа, локализованный голубой, более гладкая грудная защита.
- Цвет, эмблема и характер линий связывают людей/киборгов внутри службы, но гардероб и корпус не должны быть одинаковыми.
- Грённера не копировать на всех офицеров: ведомствам передаётся общий технологический характер, не точная личная одежда.

Автор в целом одобрил первый концепт, но потребовал нормальные наколенники, более развитые плиты, детали, ремни и логичные крепления. Это не означает утверждения каждого пункта полного дизайн-документа или всех ещё не созданных комплектов.

Полный первоначальный дизайн V01 включён ниже в раздел 15.

---

## 5. Инвентаризация исходных наборов

### Офицеры/учёные
- `GroennerOfficersUndScientists.zip`: исходные скомпилированные male_04..male_09 и текстуры.
- `males_dec.zip`: пять уникальных декомпилов 04/05/07/08/09. Каталог male06_dec фактически содержит male_07; основной SMD совпадает с male07_dec.
- Сцена: `output/Groenner_SMD_workbench.blend`.
- В первом архиве отсутствовал `models/body/mp_arm.vtf`. У Грённера есть `models/suit/mp_arm`; одинаковый basename **не доказывает совместимость**.
- Материалы глаз/повязки, отсутствовавшие в этом архиве, не объявлять отсутствующими во всех других наборах.

### Александр фон Грённер
- Источник: `groenner_source/Groenner`; QC `groenner_dec/AGroenner.qc`.
- 136 файлов: 41 VMT, 72 VTF, 1 MDL, 2 VTX, 1 VVD, 1 PHY, 16 SMD, 1 QC, 1 VTA.
- 14 мешей, 81 кость; 37 053 треугольника по всем альтернативам, 18 701 в выбранной просмотрной сборке.
- 10 bodygroup: Headwear, Headset, Collar Piping, Shirt, Tunic, Trousers, Gloves, Ranks, MP_Badge, MP_Armband.
- Голова — базовый `$model`, не bodygroup.
- 20 используемых VMT; все diffuse/normal этих материалов найдены. Ещё 21 VMT не назначен импортированной геометрии; не подменять ими фуражку произвольно.
- В QC нет `$texturegroup`: дополнительные текстуры не равны готовым скинам.
- Iris/cornea присутствуют; глаза первоначально адаптированы приблизительно. VTA/анимация ragdoll/физика есть в источнике, но в начальную сцену не импортированы.
- Сцена: `groenner_output/AGroenner_workbench.blend`; структура `groenner_output/structure.json`.

### ORPO / армия / CWTC

| Набор | Персонажи | Меши с альтернативами | Кости | Bodygroup | Skins QC |
|---|---|---:|---:|---:|---:|
| ORPO | 04/07/08/09 | 60, по 15 | 58 | 10 | `$texturegroup` нет |
| Армия | 04/07/08/09 | 99: 25/25/24/25 | 58 | 9 | 4 семейства |
| CWTC | 1 модель | 14 | 75 | 7 | 2 семейства |

Исходники: `forces_source/{orpo,army,cwtc}/`. Начальные packed-сцены: `forces_output/{key}/{key}_workbench.blend`. Отчёты: `structure.json`, `textures/`, `renders/` в соответствующих каталогах.

- Армия/ORPO — ValveBiped; CWTC использует NPCMedium. Не переносить анимации и оснастку напрямую без проверки.
- Армейские skins меняют top/lower/patrolcap: base/bdu/dcu/od.
- CWTC использован для исследования кибернетического вида, **но его принадлежность регулярной армии или статус универсального биоробота автором не установлен**.
- В базовых сценах `MODEL_CONTROLS.py`: `show_model`, `set_bodygroup`, `set_skin`. Пример запуска: `exec(bpy.data.texts['MODEL_CONTROLS.py'].as_string())`. Индексы нулевые. В очищенных дизайн-сценах V01 этот общий контроллер был удалён; не ожидать его там.

### Стороны и веса повязок в исходниках
- ORPO `mp_armband`: 576 вершин, все веса L_UpperArm.
- Армия `MP_Armband` и `Medic_Armband`: по 576, все веса R_UpperArm.
- Грённер: 576, R_UpperArm.
- CWTC: 504, NPCMedium-R-UpperArm.

Не унифицировать сторону автоматически. Полная привязка к одной UpperArm сама по себе не доказывает корректность или ошибку крепления верха: нужны позные тесты.

---

## 6. Аудит армии и ORPO до изменений

Файлы: `audit_output/Audit_report.md`, `Audit_preview.html`, `army/checks.json`, `orpo/checks.json`, 8 диагностических PNG. Проверены все 159 импортированных мешей; крупные планы — male_04 обоих наборов. Исходники и начальные workbench-сцены не менялись.

### Подтверждённые замечания
- Пожарный шлем army male_07 запрашивает `waffen_gear_fuerwehr`, а в том же архиве есть `waffen_gear_feuerwehr.vmt/.vtf`. Вероятная опечатка затрагивает альтернативный шлем 1020 треугольников / 516 вершин. На этапе аудита не исправлялась. Текущий V04 — другой персонаж/шлем; это не означает, что опечатка уже устранена во всех исходных сборках.
- `citizen_sheet` не найден в переданных архивах, но используется лишь на 2 треугольниках ORPO_07 и по одному ORPO_08/army_08 у основания головы/шеи, а **не на всей голове**. Может быть зависимостью базовых ресурсов игры; эти ресурсы не проверялись.
- Каждая из трёх версий армейской рации `radio_onvest`, `radio_onuniform_1`, `radio_onuniform_2_razgruz` содержит 21 треугольник нулевой площади в `radio_plastic`. Подтверждено в исходных SMD. Повтор на четырёх персонажах даёт 252 в общей статистике, а не 252 независимых дефекта.
- В исходном CWTC Helmet_Metal normal-путь содержит `helmetT_...` без разделителя. В начальной Blender-сцене подключён имеющийся `models/cwtcss/helmet/t_imperial_deathtrooper_01_helmet_n.vtf`; исходный VMT не изменён.

### Бюджет выбранных male_04
- Армия: 22 118 треугольников, из них рация 12 031 = 54,4%.
- ORPO: 21 989, из них шлем 10 592 = 48,2%.
- В исследованных QC нет `$lod`. Состав LOD непосредственно compiled MDL и реальный FPS не проверены. Не выдавать эти цифры за автоматический приговор производительности.

### Что статический аудит не выявил
Во всех 159 мешах не найдены нечисловые координаты, неназначенные вершины, группы без соответствующей кости; UV-слои присутствовали, суммы весов укладывались в допуск 0,002. Это **не** полная проверка деформаций, UV, bodygroup-совместимости и пересечений.

Затемнение низа армейской формы присутствует в исходной diffuse. Не объявлять все тёмные зоны ошибкой нормалей или освещения.

---

## 7. История разработки V01–V04

### V01 — концепт и первая пара
- `design/Uniform_design_v01.md`, `design/Design_V01.html`.
- Человек: `design/v01/human_field.blend`; исходный army_male04, новые концепт-материалы и простая геометрия носителя/плиты/терминала/касочного датчика/контейнеров/наколенных блоков.
- Киборг: `design/v01/cyborg_field.blend`; существующая CWTC-база, новые грудные/брюшные панели и оптический узел. Без погон и наград. Не каноническое назначение CWTC в армию.
- У человека крой исходной рубашки/брюк не был переделан полностью. Новые части ещё не были привязаны к костям.
- Автор заметил **квадраты на ногах**. Ассистент признал грубые заготовки наколенников недоработкой, а не частью исходной модели.
- Неудачно посаженные заготовки щитков конечностей киборга удалены после рендера. Не возвращать их как готовые элементы.

### V02 — объёмные наколенники и более развитый носитель
- `design/v02/human_field_v02.blend`, README, `new_geometry.json`, четыре PNG.
- Старые квадраты заменены выпуклыми чашками, подложками, прокладкой, проушинами, ремнями, пряжками/хвостами. Ремни подгонялись к поверхности брюк через BVH.
- Изогнутая передняя вставка, тканевый конверт и кант, задний пакет, плечевые стропы/подушки, боковые секции, модульные петли, подсумки, терминал с деталями и кабелем.
- Плечевые пути сглаживались. Однако последующие ракурсы выявили высокие арки, висящие элементы/рамки, ошибки опоры. Не считать V02 эталоном без дальнейших поправок.
- Новая геометрия V02 всё ещё статическая, без весов. Киборг не менялся.

### V03 — риг, шлем, VTA, проверки и пробный bake
- `design/v03/human_engineering_v03.blend` — основная инженерная версия этого этапа.
- `design/v03/human_atlas_proof_v03.blend` — отдельная ветка для пробы UV/запекания; не подменяет инженерную сцену.
- Жёсткая привязка шлема Head1, плитного оснащения Spine2; переходные веса плечевых лямок Spine2/Spine4/Clavicle.
- Убраны висящие перед шеей застёжка, лишние плечевые рамки и свободный конец кабеля; плечевые арки опущены.
- Шлем получил четырёхточечную подвеску и подбородочную опору.
- Восстановлены 25 кадровых shape keys головы с оговорками по AU12/AU18; добавлены ременные корректоры AU26/AU27/AU26Z/AU27Z через Blender-драйверы.
- Созданы 6 сохранённых позных состояний и helper-текст, импортирована упрощённая исходная физика как скрытая wireframe-коллекция.
- Пробный bake: Base Color, normal OpenGL, roughness, metallic 2048² на текущей детализированной геометрии оборудования, 32 836 вершин / 59 196 треугольников. **Не финальный high-to-low.**
- Атласная ветка не сохраняет ременные лицевые корректоры. Для мимики использовать инженерную сцену.

#### Отвергнутая схема наколенника и оставшаяся проблема
Короткие перемычки между верхним ремнём на бедре и жёсткой чашкой на голени растягивались до 7,78 раза при 90°. Эта схема отвергнута.

В V03 чашки смещены вниз на 1,30 единицы; две несущие ленты перенесены ниже шарнира (Z=20,0/17,4 при Calf pivot ≈20,743). Защита целиком следует Calf. Это устранило растяжение жёсткой чашки/перемычки, **но не доказало правильное следование защиты коленной чашечке при глубоком сгибе**. Визуальный результат на 90° не принят как финальный. Не скрывать эту проблему за хорошей стойкой.

### V04 — посадка, геометрические связи и внимательная проверка
Актуальный файл: `design/v04/human_mounts_v04.blend`.

Основные исправления:
- Подсумки подведены к носителю; сдвиг опорных центров по Y ≈+1,2815. Корпуса построены по сечениям, с мягкими дном/боковинами и складчатыми клапанами. Добавлены две крепёжные ленты на каждый, подогнаны замыкающие стропы, застёжки и швы.
- Боковые пряжки повёрнуты на ±79°; регуляторы наколенников — примерно ±55,1°, вместе с хвостами и язычками, по фактическому сечению ноги.
- Плоская нашивка заменена плотной двухслойной криволинейной сеткой 20×8 с закруглённым контуром. Однослойная окрашенная RA / 04 вместо схлопнутой экструзии букв.
- Текст терминала уменьшен и посажен на ободок; K-02 перепосажен на чашки. Все принятые проекции нашли целевую поверхность.
- Периферийные строчки убраны со старой плоскости построения и перенесены на носитель; модульные петли имеют закреплённые концы и небольшой функциональный просвет; закрепки следуют новым петлям.
- Касочный модуль: основание по кривизне шлема, две перемычки, сужающийся овальный корпус, **открытый кольцевой ободок**, линза за передней кромкой.
- В промежуточной сцене найдены 634 вырожденных треугольника: 440 в схлопнувшейся экструзии надписи, 24 в тонком bevel экрана, мелкие закрепки и 2 в старой ручке. Исправлено локально; итог 0. Исходная голова с VTA не сваривалась.
- Повторные проверки весов и strain не выявили новых флагов у оснащения по выбранному порогу. Старые флаги исходной одежды остались.

### Исправление доступа к рендерам
После «Рендеры сделай рабочие»:
- `design/v04/Preview.html` теперь **статическая галерея с явными встроенными img**, без зависимости от JavaScript.
- Тот же вариант: `design/v04/Renders_static.html`.
- Прежний интерактивный вариант сохранён как `Preview_interactive.html`.
- `Renders_V04.jpg` — общий лист шести ракурсов.
- `Renders_V04_PNG.zip` — шесть оригинальных PNG и общий лист.
- Прямые PNG: `design/v04/renders/{chest_front,chest_low,belt_side,helmet_side,knees,back}.png`.
- Точная причина проблем старого viewer у пользователя не установлена. Не утверждать, что она была диагностирована. Последняя операция исправляла упаковку/доступ, не делала модель заново.

---

## 8. Шлем, глаза, VTA и физика: техническая память

### Шлем
- У исходного helmet-меша V03 удалены отдельный старый ремень/боковая деталь: 159 вершин; корпус — 357 исходных вершин.
- Новая подвеска имеет по переднему и заднему креплению с обеих сторон, Y-ветви, боковые пряжки и опору снизу подбородка; посадка вычислялась по геометрии головы/корпуса шлема.
- Шлем, прибор и твёрдая фурнитура следуют Head1. Новые кости декора не добавлены; исходные имена, иерархия и rest pose не заменялись.
- Для ремней под челюстью нужны facial correctives: исходный риг не имеет отдельной jaw-кости.

### Глаза
- Исходная текстура радужки сохранена.
- Для глазных полигонов создан `Eye_Stable_UV`: вместо Object-проекции, которая не должна служить надёжным способом привязки радужки к деформируемому мешу.
- Уменьшение насыщенности/настройка блика сделаны в Blender-шейдере, не исходном VTF.
- Определения Source eyeball в оригинальном QC сохранены. Взгляд/веки в движке не проверены. Principled не равно точному EyeRefract.

### VTA — подтверждённые данные и неоднозначности
- В исходном frame 0 — 54 372 записи по исходной сборке.
- Уникальных движущихся индексов 664; все 664 точно сопоставлены с вершинами головы по принятым координатам.
- Созданы 25 кадровых shape keys, **не вся система QC flex-controller**.
- Frame 1 / AU12: 233 повторные записи, 219 с различающимися позициями.
- Frame 8 / AU18: 191 повторная запись, 157 с различающимися позициями.
- Для этих двух ключей в Blender временно использована последняя запись индекса. Они **не считаются безусловно восстановленными**. Нужна сверка с оригинальным MDL/редактором и исправление новой копии VTA.
- AU26/AU27/AU26Z/AU27Z используются для ременных корректоров. Blender SINGLE_PROP-драйверы не являются Source-экспортом: ременные flex должны попасть в экспортные VTA/DMX/QC отдельно.

### Позные тесты
В инженерных V03/V04 сохранены действия:
- `V03_TEST_neutral`;
- `V03_TEST_head_turn`;
- `V03_TEST_knee_flex`;
- `V03_TEST_arms_up`;
- `V03_TEST_torso_twist`;
- `V03_TEST_jaw_open`.

Выполнить встроенный текст `V03_POSE_TESTS.py`, затем `test_pose('knee_flex')`, `test_pose('head_turn')`, `test_pose('jaw_open')`, `test_pose('neutral')`.

Это синтетические Blender-позы, не полный игровой анимационный набор. Actions должны иметь fake user, иначе после сохранения неиспользуемые тесты могут исчезнуть.

Численный strain-screen: отношение длины ребра >1,6 или <0,55 при исходной длине >=0,03 — флаг осмотра, не автоматический приговор. У исходной одежды: knee 0,254–1,905; arms_up максимум 2,929. Поворот головы/twist не получили таких флагов. Нормальные веса не доказывают отсутствие контактных ошибок.

### Физическая оболочка
- Исходный `Male_04_physics.smd`: 762 треугольника, 15 групп по костям. **Не называть их автоматически 15 выпуклыми hull.**
- Восстановленные групповые меши не имеют неманифолдных рёбер, но выпуклость/работа суставов этим полностью не проверены.
- Коллекция `SOURCE_PHYSICS_REFERENCE_DO_NOT_RENDER` скрыта, wireframe.
- Отдельная физика пряжек, ремней и мелких приборов не добавлялась.
- В QC `$mass 0`, а в `collisiontext totalmass 90`. Расхождение отмечено, не переписано вслепую без компиляции/движка.
- Physgun, падение и ragdoll в игре не тестировались.
- QC ссылается на `m_anm.mdl`, `m_gst.mdl`, `m_pst.mdl`, `m_shd.mdl`, `m_ss.mdl`. Проверить эти зависимости в целевой установке игры; не выдавать их за уже проверенные.

---

## 9. Нерешённые вопросы и критерии готовности

### Открыто сейчас
- [ ] Движение и контакт наколенника на глубоком сгибе.
- [ ] Локальная топология/веса исходной одежды в проблемных позах.
- [ ] Полный набор контактных проверок всех навесных деталей на реальных анимациях и нужных bodygroup-комбинациях.
- [ ] Однозначный AU12/AU18, корректный экспорт ременной мимики.
- [ ] Финальная игровая сетка/LOD и целевой бюджет.
- [ ] UV новых/изменённых деталей: в V04 73 объекта без UV.
- [ ] Финальное high-to-low запекание и актуальный атлас.
- [ ] Материалы Source VMT/VTF: PBR roughness/metallic не являются универсальными прямыми аналогами Source-параметров; normal OpenGL требует проверки конвенции/зелёного канала.
- [ ] Согласованный экспорт SMD/DMX/QC и сборка MDL/VVD/VTX/PHY.
- [ ] Тест в GMod: спавн, анимации, тело/крепления, взгляд, мимика, ragdoll/physgun.
- [ ] Остальные 23 базовых комплекта из матрицы пока не смоделированы как готовые наборы.

### Нельзя объявлять готовностью
- Рендер исходной позы — не тест анимаций.
- 0 неназначенных вершин — не доказательство правильного крепления/деформации.
- Жёсткая привязка чашки к Calf — не готовая анатомическая траектория коленного протектора.
- Self-bake на детализированной геометрии — не финальное high-to-low.
- Замкнутая упрощённая оболочка — не проверенный игровой ragdoll.
- Один исправленный male_04 — не исправленные автоматически все наборы/скины/ведомства.
- Успешный Blender-процесс — не успешная компиляция Source.

---

## 10. Карта файлов и надёжная выдача рендеров

Все пути относительно `/home/user`, если не оговорено иное.

### Актуальное
| Файл/каталог | Назначение |
|---|---|
| `GROENNERLAND_MEMORY.md` | Этот основной файл памяти |
| `design/v04/human_mounts_v04.blend` | Последняя рабочая геометрия/крепления |
| `design/v04/README.md` | Подробности V04 |
| `design/v04/mounts_after.json` | Финальные численные проверки и журнал правок |
| `design/v04/mounts_before.json` | Исходные измерения до V04 |
| `design/v04/Preview.html` | Статическая галерея, работает без JS/сети |
| `design/v04/Renders_static.html` | Та же надёжная галерея |
| `design/v04/Renders_V04.jpg` | Общий лист шести ракурсов |
| `design/v04/Renders_V04_PNG.zip` | Архив оригинальных рендеров |
| `design/v04/renders/*.png` | Прямые полноразмерные изображения |

Рендеры: `chest_front`, `chest_low`, `belt_side`, `helmet_side`, `knees`, `back`. Прямые PNG предпочтительны при проблемах HTML-viewer. Не делать изображения доступными только после исполнения JS. Не приписывать viewer подтверждённую причину сбоя, если её не установили.

### История/основа
- `design/v01/` — человек/киборг, первые концепты.
- `design/v02/` — детализированный статический человеческий комплект.
- `design/v03/` — инженерная привязка, глаза/VTA/физика, позы, пробные карты.
- `design/Uniform_design_v01.md` — первоначальный документ дизайна.
- `audit_output/` — исходный аудит армии/ORPO.
- `forces_source/`, `groenner_source/`, `models_source/`, `decompiled/` — источники.
- `forces_output/`, `groenner_output/`, `output/` — подготовленные исходные workbench-сцены/первые рендеры.
- `scripts/` — скрипты сборки, импорта, QA, геометрии, рендеров и упаковки.
- `uploads/` — авторские изображения/референсы.

Исходные три новых референса в uploads:
- `1VWP3LyelDAxpAQXWRQ6EzlvBFARReeCM0z9PmMfjfP8j2lbDJsGh759Rq3buPuIsRJBYA9LbcoJDSeqySMxdQn5jafvpw.jpg`;
- `YoaQtpAiMzCt4803Q0wyh2DkofpiZ9NLNIv1ZQotkeyuSuVTEuIrmhXwuMg5gFFfqfRPM2pyjmna18NfYAkDvxMA.jpg`;
- `la1jgzgaf-aInQiM4g_QxWuxRSveUTBGnWb57ki_uQGrMrieS3JXlHNGWpMrRvuPaSN5c4I9qby4xuraZiiPrY1x.jpg`.

---

## 11. Ошибки, которые нельзя повторять

1. **Квадратные наколенники V01:** не выдавать грубый блок за законченную защиту; нужны форма, подложка, крепёж и позная проверка.
2. **Висящая застёжка/рамки/провод:** прикрепить к кости недостаточно; проверить физический путь к опоре.
3. **Высокие плечевые арки:** опираться на фактическую поверхность тела, не на условное представление о высоте плеча.
4. **7,78x растяжение перемычки колена:** не лечить анатомически неверную конструкцию одной нормализацией весов.
5. **Плоская нашивка на кривой плите:** не гнуть только углы большого полигона. Нужна достаточная сетка, иначе поверхность прорезает нашивку.
6. **Текст и швы на старых координатах:** после перепосадки основного узла обновить всю связанную мелочь.
7. **Боковые пряжки лицом к камере:** выставлять по плоскости ремня и его направлению.
8. **Линза перед сплошным цилиндром:** утопленная линза требует настоящего открытого ободка.
9. **Чрезмерный bevel тонкой детали:** не делать фаску шире её толщины; это давало нулевые грани экрана/закрепок.
10. **Схлопнутая экструзия букв:** для краски допустима однослойная геометрия/декаль, не обязательно объём.
11. **Смешение пространств BVH:** `BVHTree.FromObject` работает в локальном пространстве объекта. Для межобъектных измерений строить BVH из evaluated-вершин, преобразованных в единое мировое пространство. Иначе получались ложные расстояния 47/57 единиц. Финальные V04 JSON пересчитаны корректно.
12. **Массовое сваривание:** не применять общий Merge by Distance к голове с VTA. Локально удалять подтверждённые вырожденные грани; хранить исходник.
13. **Неиспользуемые Actions:** ставить fake user сохранённым позным тестам.
14. **Материалы разных архивов:** не разрешать глобально по совпадающему basename; отдельно учитывать пакет и фактический путь.
15. **Старые баги материалов:** отсутствие cornea/mp_arm в одном архиве не переносить автоматически на Грённера/другие наборы.
16. **Неверная ориентация PNG:** ранний officers PIL flip уже исправлялся. Для Groenner/forces используется корректный SourceIO encode_png; не переворачивать всё повторно.
17. **Тяжёлые рендеры:** ранее Cycles был убит по памяти. Не возвращать тяжёлые настройки без оценки ресурсов.
18. **JS-only галерея:** обеспечить прямой PNG/JPG и статический fallback; корректность скрипта не гарантирует работу конкретного viewer.
19. **Перезапуск завершённых задач:** три набора подготовлены и загружены, не скачивать/собирать/загружать их заново без причины.
20. **Слишком общие выводы:** не говорить «вся голова без текстуры», «всё идеально», «все модели готовы», когда проверен один участок или одна поза.

---

## 12. Среда, инструменты и воспроизведение

### Blender и импорт
- Blender: `/home/user/.local/opt/blender-4.5.9-linux-x64/blender`.
- `.local` может не сохраняться в снимках рабочей области; при продолжении сначала проверить наличие бинарника. Не считать установку гарантированно вечной.
- SourceIO: `tools/SourceIO/`, ранее использован commit `2e7a2294c182bb764549f3c0163da7f56faeeee8`.
- BlenderSourceTools: `tools/BlenderSourceTools/`, commit `3d5fd9bf681547d86fa369715a0e8dd6013edcb7`.
- SourceIO MDL operator требует `directory=str(path.parent)+'/'`.
- SMD import через зарегистрированный `io_scene_valvesource`, `bpy.ops.import_scene.smd(doAnim=False, append='NEW_ARMATURE'/'APPEND', createCollections=False, boneMode='NONE')`; при APPEND активен нужный armature.

### Ограничения и рабочие настройки
- Ранее среда имела около 1982 MB RAM без swap; тяжёлый Cycles завершался exit 137.
- Рабочий подход: 2 потока, умеренные samples, denoising=False, simplify, texture_limit 1024 для рендеров; исходные packed-карты не обязаны уменьшаться.
- Original Source normal green инвертировался для Blender. Для итогового Source-материала проверить целевую конвенцию отдельно.
- Crowbar/studiomdl и игровой Source/GMod roundtrip на этом этапе не выполнены. Не подменять их Blender-экспортом.
- Скачивание старого KGB-архива 204 MB ранее упёрлось в лимит конкретного Drive download-инструмента ~100 MB. Не повторять тот же запрос без нового способа. Это не утверждение о недоступности всех больших файлов вообще.
- CWTC 150 MB успешно загружен resumable-способом; не считать его загрузку заблокированной.

### Скрипты этапов
- Подготовка: `build_forces.py`, `finalize_forces.py`, `render_forces.py`, `package_forces.py`; для прежних наборов — `build_groenner.py` и семейство preview/groenner.
- Аудит: `audit_forces.py`, `package_audit.py`.
- V01: `build_design_v01.py`, `finish_design_v01.py`, `compact_design.py`, `package_design_v01.py`.
- V02: `build_design_v02.py`, `fit_design_v02.py`, `refine_shoulders_v02.py`, `package_design_v02.py`.
- V03: `engineer_v03.py`, `check_strain_v03.py`, `finish_contacts_v03.py`, `render_engineering_v03.py`, `bake_engineering_v03.py`, `package_engineering_v03.py`.
- V04: `audit_mounts_v04.py`, `refine_mounts_v04.py`, `finish_mount_details_v04.py`, `conform_surface_details_v04.py`, `clean_degenerates_v04.py`, `final_measurements_v04.py`, `check_strain_v04.py`, `render_mounts_v04.py`, `package_mounts_v04.py`, `package_static_renders_v04.py`.

Некоторые скрипты запускаются последовательно поверх промежуточной сцены и не идемпотентны. Не запускать повторно вслепую поверх финального файла: сначала прочитать входной путь, операции удаления/добавления и сохранить копию.

---

## 13. Ссылки на ранее сохранённые рабочие сцены

Это **начальные подготовленные workbench-сцены**, а не последние V04 и не готовые GMod-модели.

| Набор | Drive |
|---|---|
| Офицеры/учёные | https://drive.google.com/file/d/1JT7b8VpRm0JIVhtUMuKqdqXaKgXtdj52/view |
| Александр фон Грённер | https://drive.google.com/file/d/1SE0Yvsl5xbDVsBFou9myZ9Dp9C246471/view |
| ORPO | https://drive.google.com/file/d/1Te77BlTzGrGvv1ndDj1rmHMTSda5Ipce/view |
| Армия | https://drive.google.com/file/d/1IAuVBxP25w4MgkWqFQQxzQPC8LOqFlQJ/view |
| CWTC | https://drive.google.com/file/d/1gqpgDWTAFPzEHXNCVMsrso5qUOHRzLqa/view |

Размеры ранее загруженных packed-сцен: ORPO 73 933 554; армия 64 520 965; CWTC 150 337 009 байт. CWTC загружен resumable, финальный статус/размер подтверждались.

Архивные исходные Drive ID: officers `1v91LIRtqt8bYHTA5KxRGKjUWv_gZatM0`; males_dec `1vPDK8M6sTqJUoH7eTIC2rKLPXo9excu0`; Groenner `1fRqEL2p0W9BHtleI-6P5DGZ3wgP312R4`; ORPO `1_j2Z8VhF5t-ecqFyuLj03_NYcjRA35WG`; армия `1MfL5UqAcTcP6IYpuuM-Bl9_VoMAGtKMK`; CWTC `1MoQsJBDjHRcLzCjIqCFsPtd0QKPjUT3N`; прежний KGB `1JQDwZ5J4M-wqVSn4FI77K6cs2Z7zN-Rc`.

При этой консолидации облачные файлы заново не проверялись и не обновлялись. V04 и единый MD в Drive не загружались автоматически.

---

## 14. Протокол обновления этого документа

### Перед продолжением
1. Прочитать актуальное состояние, требования автора и открытые вопросы.
2. Проверить, что выбран правильный пакет/персонаж/версия, а не просто знакомое имя материала.
3. Сверить файл сцены и машинный отчёт: при противоречии устаревший текст не считать доказательством текущего состояния.
4. Учитывать последнюю прямую правку автора: новые требования заменяют старые только в явно пересмотренной части.

### После существенного изменения
- Обновить дату, текущую версию и ближайшие задачи в начале.
- Добавить новое замечание автора; отдельно указать исправление, результат проверки и остающиеся ограничения.
- Обновить пути к актуальным сценам/рендерам, состояние UV/атласа и статус игрового теста.
- Не оставлять закрытую проблему в текущем списке без отметки и не стирать историю отвергнутых решений.
- Не смешивать авторский канон, предложение ассистента и технический факт.
- Не обновлять несколько конкурирующих «основных памятей». Этот файл — основной; старые заметки архивированы/снабжены указателями.

### Хранение и внешние сервисы
Автор разрешил при необходимости подключить GitHub. В этой среде проверка коннектора GitHub вернула `unsupported`; репозиторий не создан, внешняя публикация не выполнялась. Для текущей задачи достаточно сохраняемого MD. Если позже появится поддерживаемый доступ к репозиторию, согласовать место/видимость и не публиковать тяжёлые ассеты или исходные архивы произвольно; использовать репозиторий для документации/кода, а бинарные ресурсы — через подходящее отдельное хранение/LFS по необходимости.

---

## 15. Полная спецификация дизайна V01 — предложение, не утверждённый канон

Ниже сохранена исходная дизайн-спецификация. Её формулировки «что сделано» описывают **этап V01**, а не актуальное состояние V04. Текущие факты и новые разрешения автора выше имеют приоритет. Цвета и крой, помеченные предложениями, не становятся каноном от включения в этот файл.

### Грённерланд · униформа и снаряжение
#### Концепт V01 — строгий государственный киберпанк

**Статус:** первый авторский дизайн-проект для обсуждения. Утверждённые требования отделены от моих предложений. Это не комплект готовых игровых моделей.

#### 1. Заданные автором основания
- Разработать облик Регулярной Армии, Полевой Жандармерии, Полиции Порядка, Комитета и Гестапо; Грённер — отдельный киберпанковый командный образ.
- Общий характер: порядок, строгость, стиль и ощутимый киберпанк.
- У людей три гардероба: полевой, офисный, парадный. У киборгов два: полевой и парадный.
- Люди и киборги не должны выглядеть как одна форма с разной головой.
- Комитет и Гестапо: предпочтительно чёрная основа, тёмно-голубые лампасы и окантовки.
- Полиция Порядка: тёмно-зелёный и голубой.
- Полевая Жандармерия: красная длинная MP_armband нового образца, обычно закреплённая у погона; надписи Feldgendarmerie / Military Police на соответствующих знаках.
- Киборгам не нужна человеческая наградная система и обязательные погоны. Допустимы обозначения на воротнике, рукаве, узкая повязка, значок. Не обязательно всё одновременно.

**Всё ниже — предложение V01, а не уже утверждённый канон.** Дизайн не устанавливает новые функции ведомств, звания или их политическую иерархию.

#### 2. Единая конструктивная грамматика
##### Не неон, а устройство вещи
Киберпанк строится на функциональных деталях: защищённые разъёмы, компактные терминалы, интегрированная связь, сменные защитные панели, герметизируемые воротники. Свет — маленький статусный индикатор, который можно погасить; не декоративный контур всего тела.

##### Читаемость на трёх дистанциях
1. Издали — головной убор, длина верхней одежды, объём плеч/груди, расположение крупных контрастных участков.
2. На средней дистанции — воротник, нарукавный знак, характер нагрудной панели.
3. Вблизи — ведомственная надпись, индивидуальный идентификатор, звание человека.

Мелкий текст не должен быть единственным различием между двумя чёрными комплектами.

##### Материалы
- Матовая ткань, минимум случайного блеска.
- Технический трикотаж в зонах сгиба; не сплошной пластиковый комбинезон человека.
- Графитовые полимеры, окрашенная керамика, немного сатинированного металла на креплениях.
- Парадность — за счёт посадки, чистого контура, качества поверхности и аккуратной отделки, не золочения всех деталей.
- Палитры ниже — ориентиры sRGB для концепта, не точная колориметрия будущих текстур.

#### 3. Ведомственные системы

##### Регулярная Армия — «собранная полевая машина»
**Предлагаемая палитра:** серо-зелёный #526354, угольный #222B2B, светлый серо-зелёный знак #AAB7AA. Тусклый голубой — только интерфейс техники. Камуфляж остаётся возможным отдельным полевым вариантом, не отменяется навсегда.

**Человек / поле:** короткая полевая куртка до верхней части бедра, закрытая центральная застёжка, наклонные входы карманов; компактная бронепанель с вырезанными верхними углами; поясные подсумки вместо большой радиостанции у лица. Узнаваемая каска с существующей характерной геометрией, боковой узел связи, без большого светящегося забрала. Сохранять свободу локтя, плеча и приседа.

**Человек / офис:** серо-зелёный китель без бронеплиты, прямой центральный борт, небольшой стояче-отложной воротник, прямые брюки. Матовые погоны/знаки звания, компактный служебный знак. Терминал у пояса, не нагрудный бронекомпьютер.

**Человек / парад:** более длинный и приталенный китель, светлая узкая отделка воротника и манжет, строгая фуражка. Награды и звания только по будущей авторской системе, не придумывать орденский набор. Не использовать красную MP-повязку как обычный армейский декор.

**Киборг / поле:** отдельные жёсткие грудные и брюшные сегменты, открытые защищённые зоны сочленений; менее человеческий рисунок торса. Обозначение RA и номер на грудном модуле либо воротнике, без погон. Закрытые утопленные оптические узлы. Не цеплять тканевые карманы на каждый свободный участок корпуса.

**Киборг / парад:** закрыть внешние кабельные трассы съёмными кожухами, убрать полевые контейнеры, унифицировать панели по цвету. Светлая узкая регистрационная полоса на воротнике/рукаве, один ведомственный знак. Ни аксельбанта, ни рядов медалей.

##### Полевая Жандармерия — «командная ясность»
**Предлагаемая палитра:** графит #292E30, приглушённый серо-зелёный #465247, красный #A52D36. Красная повязка — задана автором; остальная палитра предложена.

**Главный маркер:** длинная красная MP_armband с понятным контрастным обозначением. Не заменять короткой лентой. Не переводить всю форму в красный.

**Человек / поле:** компактный армейский по происхождению комплект, но более чистый перед бронежилета: читаемая панель MILITARY POLICE; FELDGENDARMERIE на отдельной табличке либо спине. Повязка остаётся свободно читаемой сбоку, не перекрыта наплечником. Связь и служебные устройства размещены ниже ключиц. Избегать нагромождения одинаковых MP-надписей на каждом предмете.

**Человек / офис:** графитовый прямой китель, красный малый акцент воротника; нагрудный знак Feldgendarmerie. Длинная MP-повязка предусмотрена как съёмный служебный элемент. Ношение в каждом офисном случае требует отдельного авторского решения.

**Человек / парад:** более строгая версия кителя, малый красный кант, ясный ведомственный знак; при использовании повязки она та же по конструкции, а не декоративный короткий браслет. Размещение относительно наград проектировать после системы знаков.

**Киборг / поле:** графитовые панели, один крупный красный носитель MP на рукаве; именно для этого ведомства сохранить семейство длинной авторской повязки с креплением к плечевому узлу корпуса, без декоративного погона. Узкая полоса может быть дополнительной, не заменой MP_armband. Нужны испытания на зацепы и движения.

**Киборг / парад:** сглаженный набор кожухов, чистая красная повязка, небольшой Feldgendarmerie/Military Police знак. Не копировать человеческий офицерский мундир.

##### Полиция Порядка — «контролируемый городской силуэт»
**Палитра автора:** тёмно-зелёный и голубой. **Предлагаемые ориентиры:** #203E35 / #5C9CB5, графит #1E2928.

**Человек / поле:** тёмно-зелёная основа, более цельная и гладкая грудная защита, чем у армии; голубые участки локализованы на воротнике, верхнем рукаве и панели ведомственного знака. Существующая каска ORPO — исходная основа; большой голубой элемент не растягивать на весь жилет. Носимую камеру встроить в небольшой верхний модуль, не выдавать её за готовую работающую электронику.

**Человек / офис:** зелёный китель с чистым передом и голубым внутренним воротником/узким кантом. Меньше контрастных полос, чем в поле, знак ORPO один основной. Прямые брюки без массивных наружных подсумков.

**Человек / парад:** длиннее офисного кителя, чёткий поясной уровень, голубая узкая отделка и аккуратные манжеты. Головной убор — ведомственный, окончательная форма после примерки на исходной голове. Не подменять дизайн произвольной новой эмблемой: использовать авторскую схему.

**Киборг / поле:** зелёная гладкая грудная оболочка с вертикальным голубым идентификатором на одной стороне; более замкнутый торс, чем у армейского киборга. Малый ORPO-знак на рукаве/воротнике. Обязательность длинной синей повязки киборга пока не задана.

**Киборг / парад:** единые зелёные кожухи, чистая голубая шейная вставка и один знак. Без человеческих погон и наград.

##### Комитет — «закрытая геометрия»
**Палитра автора:** чёрный с тёмно-голубым. **Предлагаемые ориентиры:** #141A20 / #315B78; холодный металл #8796A0.

**Различие с Гестапо предлагаю строить на симметрии:** прямой закрытый перед, высокий узкий воротник, короткие горизонтальные вставки, минимальная видимая фурнитура. Это визуальное решение, не утверждение о функциях службы.

**Человек / поле:** короткая чёрная техническая куртка, плоская прямоугольная бронепанель, компактные подсумки по бокам. Тёмно-голубые прямоугольные отметки на воротнике и рукаве; не яркий голубой свет по краю брони.

**Человек / офис:** симметричный чёрный китель со скрытым бортом, два малых воротниковых знака. Тёмно-голубой кант по воротнику и малые манжеты; спокойная линия брюк. Никакой обязательной длинной кожаной шинели в кабинете.

**Человек / парад:** удлинённый симметричный китель, стоячий воротник, тёмно-голубой лампас и ограниченная металлическая фурнитура. Места наград обозначить только после авторского решения об их системе.

**Киборг / поле:** чёрные симметричные панели с прямоугольными сервисными крышками; парные короткие тёмно-голубые воротниковые вставки. Минимальный знак Комитета на одном носителе. Не человеческий офицерский ранг по умолчанию.

**Киборг / парад:** закрытая гладкая грудная оболочка, симметричные панели, один малый регистрационный знак. Короткое воротниковое обрамление вместо кителя и эполет.

##### Гестапо — «острый диагональный контур»
**Палитра автора:** чёрный и тёмно-голубой. **Предлагаемые ориентиры:** #10151B / #294F6D. Небольшой тёмно-красный участок допускается только внутри уже заданной авторской эмблемы; не делать его новым цветом всей формы.

**Отличие от Комитета предлагаю строить на диагонали:** смещённая линия борта, клиновидная нагрудная вставка, более вытянутый верхний силуэт. Не использовать запрещённую в авторском лоре символику СС и не возвращать её через исторические шаблоны.

**Человек / поле:** короткая асимметричная куртка, раздельные скошенные защитные панели, снаряжение компактно прижато к поясу. Тёмно-голубой акцент одной линии борта и воротника; отсутствие яркого неона.

**Человек / офис:** чёрный смещённый борт, умеренный стояче-отложной воротник, тонкая тёмно-голубая окантовка. Отличать от Комитета кроем, не количеством украшений.

**Человек / парад:** удлинённый вариант со скошенной линией застёжки и ясным воротником, тёмно-голубые лампасы. Отдельная верхняя одежда возможна позже, но не нужна для узнавания каждого персонажа.

**Киборг / поле:** скошенная нагрудная панель поверх функционально симметричного несущего корпуса; асимметрия не должна мешать суставам. Один ведомственный знак и тёмно-голубая вставка на воротнике/рукаве.

**Киборг / парад:** чистые вытянутые панели и одна диагональная линия в конструкции, без ткани до пола и декоративных медалей. Даже без цветового акцента должен отличаться от прямоугольного комплекта Комитета.

#### 4. Грённер — отдельный командный образ
Не размножать его личный комплект на всех офицеров. Предлагаю сохранить индивидуальность через более сложный воротниково-плечевой узел, персональную интеграцию кибернетики и один узнаваемый крупный элемент силуэта. Ведомства наследуют качество линий, материалы и технологичность, а не точную одежду. Конкретную переделку модели Грённера в этой итерации не выполнял.

#### 5. Матрица вариантов и этапы производства
Для пяти ведомств получается **25 базовых комплектов**: 15 человеческих и 10 кибернетических. Это число не включает различия званий, телосложения, погоды и альтернатив головных уборов.

Чтобы не делать 25 поверхностных перекрасок:
1. Утвердить общий язык на двух полевых макетах армии — человек/киборг.
2. Сделать человеческий офисный/парадный крой и отдельный парадный набор киборга; проверить, что разница не сводится к снятию брони.
3. Построить полевую ORPO и Жандармерию, проверить крупные носители знаков и длинную MP-повязку.
4. Развести Комитет/Гестапо именно формой, в том числе в чёрно-белом просмотре.
5. Перенести одобренные решения в остальные варианты. Материалы, элементы крепления и часть обуви можно переиспользовать; ключевые панели/крой должны различаться.
6. После утверждения: финальная топология, UV и текстуры, веса, bodygroups, позные тесты, компиляция и тест GMod. Концепт-рендер не заменяет эти этапы.

#### 6. Что реально сделано в V01
##### Человек / армия / поле
База — исходный army_male_04. Сохранены человеческое тело, лицо, перчатки, каска, пояс и кобура. Новая геометрия: отдельная скошенная плита и носитель, плечевые лямки, два плоских контейнера, компактный терминал вместо большой исходной рации, наколенные оболочки, касочный датчик, малая застёжка воротника, тестовые буквенные обозначения. Ткань представлена однотонным концепт-материалом; это не финальная текстура и не новый крой всей рубашки.

##### Киборг / армия / поле — исследование
База — существующая CWTC-модель: это удобная имеющаяся кибернетическая форма для проверки языка дизайна, **не авторское подтверждение, что CWTC принадлежит регулярной армии или представляет всех биороботов мира**. Сохранены базовое тело, голова, существующая каска и спинной блок. Новая геометрия: центральная оболочка груди, раздельные брюшные панели, компактный оптический блок и сервисные прорези. Нет погон, орденов и человеческого кителя.

##### Ограничения макетов
- После просмотра первой серии удалены неудачно посаженные макеты щитков конечностей; в финальную сцену они не включены.
- Новые детали статические, ещё не привязаны к костям; исходный риг сохранён, но это не делает новые части анимируемыми автоматически.
- Посадка проверяется на рендерах исходной позы. Все позы и пересечения не проверены.
- Буквенные таблички — рабочие обозначения, не новые утверждённые эмблемы. Авторские ведомственные эмблемы не заменены выдуманными.
- Исходные архивы и рабочие сцены в forces_output не изменены. Макеты сохранены отдельно в design/v01.
- Остальные 23 комплекта пока разработаны на уровне спецификации, не смоделированы.

---

## 16. Постоянный рабочий QA-чек-лист


Основан на прямых требованиях автора: внимательная геометрия, правильная посадка и повороты всех деталей, логичные крепления, отсутствие случайно висящих квадратов/надписей, проверенные веса и игровой результат. Это рабочий QA-порядок, не новые сведения о лоре.

### Перед представлением очередной версии
1. Работать в новой копии. Не объявлять исправленными модели/ведомства, которые фактически не затрагивались.
2. На каждый предмет определить несущий элемент: корпус, кронштейн/площадка, шов/петля/стропа, опора на шлем/носитель/тело. Bone assignment не заменяет крепление.
3. Проверять геометрию в локальной и мировой системах координат корректно. BVH для сравнений между разными объектами строить в едином мировом пространстве.
4. Проверять спереди, сзади, с обоих боков, сверху/снизу и крупным планом. Не ограничиваться удачным трёхчетвертным ракурсом.
5. Посадка и объём: нет случайных зазоров, пересечений, тонких просветов и непрерывно висящих швов. Преднамеренный воздушный канал должен иметь конструктивное объяснение и опоры; не вдавливать все предметы в тело.
6. Ориентация: пряжка лежит в плоскости ремня, ремень огибает реальную поверхность, прибор направлен по назначению. Не ориентировать боковые детали лицом к камере.
7. Форма: ткань отличается от литой защиты; подсумок имеет объём, дно, боковины и клапан. Реальный прямоугольный корпус допустим, но не беспричинный примитив без креплений. Фаски не должны быть шире толщины детали.
8. Оптика: корпус, основание, ободок и линза имеют реальные связи; утопленная линза действительно находится за кромкой открытого ободка, а не перед сплошным диском.
9. Надписи: задан носитель, текст не висит отдельной табличкой без опоры, не пересекает поверхность, не срезан фаской. Для криволинейной нашивки нужна достаточная сетка: деформация одних углов плоского n-гона недостаточна. Краска не обязана иметь объёмную экструзию букв.
10. После перепосадки перемещать весь узел, включая застёжку, хвост стропы, швы и надпись, либо перепроектировать их к новой поверхности. Старые вспомогательные плоскости не оставлять как висящие швы.
11. После геометрических операций повторять проверки: конечность координат, нулевая площадь, суммы и количество весов, цель Armature, неизвестные костные группы. Удалять подтверждённые вырожденные грани локально; не применять массовый Merge by Distance к исходной голове с VTA.
12. У жёстких деталей проверять сохранение формы, у ткани — деформацию. Нормализованные веса не доказывают хорошую посадку. Сгиб колена, подъём рук, поворот головы, скручивание и открывание рта — обязательные проверки текущей системы, но не замена игровым анимациям.
13. При изменении геометрии/UV помечать прежний атлас устаревшим. Не выдавать self-bake на детализированной сетке за финальный high-to-low и не выдавать PBR-карты за уже оформленные материалы Source.
14. Физика остаётся упрощённой; не добавлять физическое тело для каждой мелкой пряжки. Проверка замкнутости не заменяет проверку выпуклости, ограничений суставов и ragdoll в движке.
15. В отчёте разделять: исправлено, проверено в исходной позе, проверено на синтетических позах, требует дальнейшей работы, отсутствует в текущем комплекте, проверено в GMod. Не писать «всё идеально» без подтверждения.

### Распространение стандарта
Те же требования действуют для шлемов, ремней, фонарей/камер/датчиков, наушников, очков, кобур, подсумков, поясов, нагрудных и нарукавных знаков. Отсутствующий аксессуар не добавлять только для отчётности. Люди и киборги имеют разные конструкции; не переносить крепления механически между разными телами/скелетами.

---

## Контрольная отметка консолидации

Файл собран из прежних проектных заметок, QA-стандарта, дизайн-спецификации V01, отчётов V03/V04 и замечаний автора. Текущие численные показатели сверены с `design/v04/mounts_after.json`. Консолидация не меняла модели, рендеры или исходные архивы.

- Актуальная сцена: `design/v04/human_mounts_v04.blend`.
- Размер при консолидации: 1832795 байт.
- SHA-256 при консолидации: `60eb3348878cac2515ba494a22b9976d5d176b516f863363a13ac7eda38f7ad6`.
- Дата отметки: 2026-12-14. После изменения сцены хеш не считать актуальным до повторного вычисления.


## Резервирование GitHub — подготовка 14 декабря 2026
Автор поручил сохранить весь проект в аккаунте DrStrasse. **Удалённый репозиторий пока не создан и ни одного файла на GitHub не отправлено.** Штатный коннектор повторно вернул unsupported. Переданный в переписке PAT не использован, не сохранён; автору рекомендовано отозвать его как раскрытый. Сам секрет здесь не записывать.

Подготовлено SSH-подключение с временным ключом: в проекте только публичный `backup/github-backup.pub`; приватная часть находится вне workspace, может пропасть при смене среды. Пользователь должен создать Private-репозиторий, добавить публичный Deploy key с Allow write access и сообщить адрес. Подробная инструкция — `backup/GITHUB_SETUP.md`. После успешного резервирования временный Deploy key удалить.

`backup/project_inventory.json` — локальный инвентарь файлов на момент подготовки, не доказательство облачной копии. `scripts/prepare_github_backup.py` — подготовка отдельного Git LFS staging-репозитория из исходников, рабочих моделей/архивов/материалов/рендеров/заметок/скриптов и исходников сторонних инструментов. Пока не запускался. Git LFS ещё не установлен. Программа Blender, кэши и секреты исключены; Blender восстанавливается официальным дистрибутивом указанной версии. Файл CWTC workbench около 150 МБ требует LFS; до пуша проверить лимиты/возможную стоимость, платное не подключать автоматически. Успех фиксировать только после push и проверки удалённого коммита и LFS-объектов.


## Запрос автора после V05 — V06 (14 декабря 2026)
1. Офисную и парадную форму внимательнее проверить на размещение, геометрию и окраску отдельных деталей.
2. Наградные планки и прочее проверить по размещению; выдача предпочтительно HTML-набор картинок, как раньше (статический, встроенные изображения, прямые PNG).
3. Парадный пояс увеличить: прежний слишком узкий, похож на верёвочку.
Приложен скриншот V05 `uploads/image-1.png`. Начата отдельная ветка `design/v06/`; V05 и авторские исходники не изменять. Нейтральный V05-идентификатор не выдавать задним числом за утверждённые награды. Цветные V06-планки — образец компоновки без назначения конкретных наград/званий.

Автор прислал SSH remote: `git@github.com:DrStrasse/GroennerlandBackUp.git`. Проверка SSH на порту 443 с официальным ключом хоста GitHub дошла до сервера, но завершилась `Permission denied (publickey)`; чтение/запись репозитория не подтверждены, пуша не было. Приватность репозитория также не проверена. Попросить проверить Deploy key и Allow write access. GitHub API /meta дал 403 rate limit, коннектор unsupported. PAT не использовать. Работа над униформой от резервирования не зависит.


### V06 — фактически изготовленные исправления офисного и парадного человека
Отдельные `design/v06/human_office.blend` и `human_parade.blend`, из сохранённых V05, исходники и V05 нетронуты. Киборг в этом проходе не изменялся.

- Парадный пояс полностью перестроен: высота ленты вдоль Z **2.10 вместо 0.84 единиц, в 2.5 раза шире**, внутренняя/наружная поверхности с реальной толщиной, параметрический UV, сдержанная строчка, увеличенные шлёвки и пряжка 2.70×1.64. Лучи от центра туловища, не через A-позные руки. Отделка матовая кожаная, фурнитура сатинированная, без прежнего чрезмерного блеска.
- Поскольку широкий пояс оказался слишком близко к нижним карманам, **нижние прорезные карманы парадного кителя опущены на 1.05 единицы**, заново спроецированы на ткань с сохранением профиля шва и пересчитанными барицентрическими весами. Офисные нижние карманы не переносились.
- Цвета воротника/манжет/околыша разделены материалами. Первая попытка по центроидам крупных граней дала треугольную «рваную» границу. Финальная версия использует **реальные разрезы сетки по границам окраски**: околыш z71.5; воротник z61.7 и x±3.1; плоскости манжет по локальным осям предплечий. UV и веса на разрезах интерполированы, группы ограничены тремя и нормализованы. Нельзя возвращать первый неровный вариант.
- Исходные погоны и их фурнитура заменены прилегающими профильными усиленными погонами на реальной поверхности плеч. Тёмное тканевое поле, сдержанный кант (тональный офисный / металлический парадный) и отдельные пуговицы. Званий/звёзд без назначения не добавляли. Первичная мягкая привязка растягивала правый погон до 1.8022× в тесте плеча; **финальные усиленные погоны, кант и пуговицы жёстко привязаны к соответствующей Clavicle**, а не растянуты через плечевой сустав. Отсутствие растяжения не доказывает контакт во всех позах.
- Ромб фуражки заменён тонким многосегментным знаком, прилегающим к реальной тулье; прежний повёрнутый объёмный куб удалён. Лаковый козырёк сохранён по авторской геометрии, шероховатость представления увеличена.
- Старый V05 нейтральный идентификатор удалён. Добавлены **образцы размещения наградных планок**, одна строка×3 для офисного, две×3 для парадного. Они **не назначают конкретных канонических наград или звания**. Слева у носителя (+X), центр x3.70 совпадает с центром настоящего левого грудного кармана; ширина блока3.14, низ z55.00, верх55.33/55.75. Приблизительный зазор до верхнего края грудного кармана .845ед. Плоские тканевые цветные полосы лежат на плотном изогнутом основании, не висят отдельными кубиками. Основание и планки жёстко на Spine4.

Финальная статическая проверка после finish-pass:

| Сцена | Меши / изменённые V05+V06 | Треугольники | Кости | Невзвешенные / плохие суммы | Макс. влияний | Нулевые треугольники | Меши без UV |
|---|---:|---:|---:|---:|---:|---:|---:|
| Офисный | 29 / 24 | 22846 | 58 | 0 / 0 | 3 | 0 | 0 |
| Парадный | 42 / 37 | 35642 | 58 | 0 / 0 | 3 | 0 | 0 |

Rest-матрицы и иерархия сравнены с V05 и совпали; V05 ранее напрямую сравнена с авторской офицерской сценой. Во всех трёх небольших синтетических тестах **новых/изменённых деталей V05+V06** флагов >1.6× / <.55× для рёбер>.03 нет. Максимумы 1.2748 офисный /1.2551 парадный. Это не аудит всей исходной ткани в полном анимационном наборе и не проверка всех коллизий.

Проверены ближайшие расстояния в нейтральной позе до поддерживающего меша (`*_placement.json`), в единицах модели, **не миллиметрах**. Ни у образцов планок, ни у основания, ни у погон/значка/пояса отрицательных signed-дистанций ниже −.001 не найдено. Минимумы: основание планок ~.0264, сами полосы~.0730, погоны~.0487, ободок значка~.0197/.0214, широкий пояс~.0617. Это проверка вершин относительно поддержки, не доказательство отсутствия всех пересечений треугольников и не тест движений.

UV-слои есть у всех видимых мешей, но **финальный атлас и bake не выполнены**. Source/GMod compile/runtime, физика и лицевые flex/VTA по новым офицерам по-прежнему не проверены. Вопрос передней плиты V04, глубокого сгиба колена и AU12/AU18 отдельный, не закрыт парадной веткой.

Выдача V06: `design/v06/Preview.html` — статическая галерея 12 встроенных PNG без JS, `Renders_V06.jpg`, 12 прямых `human_{office,parade}_{front,upper,awards,waist,cap,back}.png`, `Renders_V06_PNG.zip`, `V06_Working_models.zip`. Оценки автора V06 пока нет.

Воспроизведение: на каждую V05-копию `scripts/refine_uniform_v06.py`, затем **один раз** `finish_uniform_v06.py` (он переносит парадные нижние карманы на −1.05, не повторять поверх уже finished-сцены), `check_uniform_v06.py`, `pose_uniform_v06.py`, `measure_uniform_v06.py`, `render_uniform_v06.py` из сохранённой нейтральной копии, `package_uniform_v06.py`. Рендерер явно сбрасывает повороты после синтетических тестов; не рендерить последний тестовый позинг вместо сохранённой нейтральной модели.

V06: полный финальный рендер из сохранённых нейтральных сцен завершился без Traceback (12 PNG), крупные планы планок/пояса/фуражки и задний вид осмотрены. Статическая галерея упакована `package_uniform_v06.py`; `Preview.html` содержит12 встроенных изображений, без JavaScript. GitHub всё ещё не отправлен: автору нужно проверить Deploy key.


## GitHub — ключ принят, подготовка реального резервирования
Автор показал DeployArena Read/write; SHA256 публичного ключа совпал. SSH-аутентификация успешна. Важное исправление адреса: ключ привязан к **DrStrasse/GroennerlandBackUpRepo**, а не прежнему GroennerlandBackUp. Реальный remote `git@github.com:DrStrasse/GroennerlandBackUpRepo.git`; `git ls-remote` подтвердил main/HEAD `12f41fdccc0f4c0ee8bbd634501d408cc97d898b` (Initial commit). Репозиторий клонирован в `.cache/groennerland-github-stage`; исходный README сохраняется в истории. Force-push запрещён, коммиты добавлять поверх исходного main. Анонимный HTTP вернул404; репозиторий доступен по Deploy key.

Установлен Git LFS3.8.1 из официального релиза в исключаемую `.local/bin/git-lfs`; SHA256 tar.gz совпал с официальным sha256sums.asc: e72cf723a4a660438862282e8aecf3885fc8123e88bfcad534cf6b941a354b75. Этот дистрибутив восстанавливаемый, не проектный исходник. Приватный SSH-ключ остаётся только вне workspace; токен из переписки не используется и в файлы не входит.

План: первым небольшим коммитом сохранить память, записи и скрипты, затем отдельным коммитом все модели/архивы/материалы/рендеры/исходники инструментов с LFS и полным SHA256-манифестом. До подтверждённых push/удалённой проверки **не считать полное резервирование завершённым**. Настройки оплаты/покупки LFS автоматически не включать; ошибки квоты фиксировать, не обходить.


## GitHub backup — verified completion
Full project backup uploaded to `DrStrasse/GroennerlandBackUpRepo`. Asset commit `9598c2bc99a0179c70d894db56ad771ba4fcd2be`; notes checkpoint `0bbd770b091ad06f5da22e805bc5a123e8e7397c`. 2468 source files / 2362705914 bytes inventoried with SHA256. 706 unique LFS objects confirmed downloadable via authenticated remote batch API. Local Git/LFS integrity checks passed; all manifest paths are committed. Full LFS payload redownload was not performed. See `backup/BACKUP_VERIFICATION.json` and root repository `BACKUP_MANIFEST.json`. Installed Blender, cache, credentials and nested tool Git metadata are excluded. Third-party tool sources/licenses included. Original remote history preserved; no force-push and no paid plans/settings changes. The exposed PAT was never used; revoke it. Remove the temporary Deploy key when ongoing backup is no longer needed.


### Проверка восстановления GitHub завершена
Все706 уникальных LFS-объектов доступны для скачивания по авторизованному download batch API, Git/LFS fsck прошли. Дополнительно реально скачаны и сверены SHA256 четырёх файлов: офисный V06, парадный V06, парадный киборг V05, исходный CWTC workbench150337009байт. Все4 совпали побайтно по длине/SHA256 с исходной инвентаризацией. Полная повторная загрузка всех706 объектов не выполнялась. См. `backup/RESTORE_SAMPLE_VERIFICATION.json`.

Особенность актуального LFS GitHub: авторизованный endpoint `https://lfs.github.com/DrStrasse/GroennerlandBackUpRepo`, а не только старый github.com/...git/info/lfs. Начальная строгая проверка адреса остановила только верификацию уже успешной загрузки; whitelist расширен ровно на подтверждённый GitHub SSH endpoint, секреты/заголовки не логировались. Проверка возобновлена отдельно без повторного копирования2.36ГБ. Скрипты исправлены и включены в заключительный служебный коммит.

Дальнейшее резервирование не является автоматическим фоновым сервисом: новые изменения сохранять отдельными последующими коммитами. Для нового окружения получать/добавлять SSH-ключ заново; старый приватный ключ остаётся только в /tmp и не гарантирован после перезапуска. Не публиковать исходный раскрытый PAT, рекомендовать отзыв. Настройки оплаты/видимости не менялись. Полный проектный манифест — корневой `BACKUP_MANIFEST.json` репозитория; его локальная копия `backup/FULL_BACKUP_MANIFEST.json`.


## Новый запрос — фуражки V07
Автор: офисная/парадная фуражки должны быть примерно одинаковы по размеру и высоте; нравится парадная V06, но полоса кривая и зелёная окраска заходит на козырёк. Референс дефекта — `uploads/image-3.png`.

Диагностика реального V06-меша: козырёк — отдельный связный компонент68вершин/132грани; **56 граней были зелёными**, 76чёрными. Тканевая часть —449вершин с ошибочными30чёрными гранями. Окраска по координатам/центроидам не является верным выделением козырька. Старые V05_cap_band_piping и parade_cap_strap проецировались на разные оболочки: фронт, тулью/свес, местами козырёк. Лучи снаружи на боках выбирали свес тульи x~4.3 вместо зоны околыша x~3.2.

В работе отдельные V07-копии от V06: единая геометрия парадной фуражки для обоих комплектов; настоящий компонент козырька изолирован в отдельный целиком чёрный меш; старые полосы заменяются одной плоской фронтальной лентой на околыше, с двумя концевыми креплениями. Размеры и высота проверяются по координатам/хешу, не только по масштабу камеры. Источники/V06 не трогать, прочую форму не менять.

GitHub: предыдущее резервирование доV06 проверено, но приватный ключ жил только в /tmp и в текущем окружении отсутствует. **V07 не считать автоматически сохранённой на GitHub.** Не использовать раскрытый PAT.


### V07 — результат исправления фуражек
Изготовлены `design/v07/human_office.blend` и `human_parade.blend`. Остальная форма (китель, погоны, образцы наградных планок, широкий пояс/карманы) перенесена из соответствующих V06 без нового изменения. Источники и V06 сохранены. **Автор ещё не оценивал V07.**

Обе фуражки используют точную геометрию понравившейся парадной V06: мировые габариты XYZ **8.780176 × 10.985014 × 5.664765** в единицах модели, общий диапазонZ68.893623..74.558388. Совпали не только размеры, но SHA256 последовательности мировых координат всех7деталей: `abf2a48a3db740dfa52e881bfb3483e303bbe51f854f390da508817d5718b8f7`. Тулья не уменьшалась и не раздувалась; офисная подогнана под парадную основу. Отделка ленты офисной чёрная, парадной сатинированная металлическая; геометрия одинакова.

Реальный связный компонент козырька выделен в отдельный `V07_CAP_VISOR_BLACK`, 68вершин/132грани, один чёрный материал. **Зелёных/нечёрных граней0**, вместо56ошибочных вV06. Тканевая часть в `V07_CAP_CROWN_AND_BAND` больше не получает случайные чёрные пятна по прежнему координатному отбору.

Две прежние конфликтующие полосы полностью убраны. Новая `V07_CAP_FLAT_FRONT_STRAP` — одна плоская фронтальная лента на околыше, z71.06..71.26, с двумя отдельными концевыми креплениями на углах±67°. Опора берётся **только по тканевой детали**, без козырька/головы/значков. Из двух близких слоёв фронта выбирается наружный; отдалённый свес тульи не считается околышем. Низ ленты выше максимальногоZкозырька на .096247ед.; эта проверка относится к нейтральной геометрии, не миллиметрам. У фуражки0вырожденных треугольников/0невзвешенных вершин, все7деталей жёстко на исходной `ValveBiped.Bip01_Head1`.

Общий аудит V07: офисный32меша/23042треугольника, парадный44/35262;58костей, rest/иерархия совпали с V06; невзвешенных/плохих сумм/нулевых треугольников/мешей без UV —0, максимум3влияния. Три прежних небольших синтетических теста V05+V06+V07-деталей без флагов: максимумы1.2748офисный/1.2551парадный (это прежние тканевые детали); отсутствие флагов не означает полную проверку анимационного контакта. Source/GMod, финальный атлас/bake/лицо/физика здесь не добавлялись.

Финальные8Blender-рендеров: оба комплекта × front/quarter/side/visor, одинаковые камеры и масштабы в каждой паре. Фронт, три четверти, профиль и вид снизу осмотрены после исправления. Выдача: `design/v07/Preview.html` (8встроенныхPNG, безJS), `Caps_V07.jpg`, `Caps_V07_PNG.zip`, `V07_Working_models.zip`, прямые `human_{office,parade}_cap_{front,quarter,side,visor}.png`.

Pipeline: `scripts/refine_caps_v07.py` запускать **от соответствующей V06-сцены**, не поверх уже собраннойV07. Парадная ветка сначала сохраняет отдельную рабочую копиюV07: Blender не разрешает append из текущего blend-файла, поэтому первоначальная попытка отV06парадной без этой копии дала ValueError и не создала результат. Затем `check_caps_v07.py`, `pose_caps_v07.py`, `render_caps_v07.py` (сам сбрасывает тестовые повороты), `package_caps_v07.py`. Сравнивать success-маркеры, а не только shell exit.

**Резервирование:** V07 пока только локально; предыдущее проверенное GitHub-резервирование доV06 остаётся действительным. Временный приватный ключ предыдущего окружения отсутствует, поэтому загрузкуV07 не заявлять. Не использовать раскрытый PAT.

## V08 — active: rigid cap diamond and rank catalog 0–16
User decisions: cap diamond lowered 2–3 mm, whole rigid plate, never conform individual vertices over cap fold. Braid begins at rank9 (Hauptmann), department stripe colors start rank1; generals13–15 use gold diamonds, not stars. Family colors Army yellow, FG red, ORPO light-blue, Committee/Gestapo dark-blue. Rank0 blank;1 one transverse stripe;2 two stripes 5–6mm wider than1;3 three;4–6 central broad longitudinal stripe+1/2/3 small silver stars;7 two small silver stars without stripe;8 three towards shoulder edge;9 four small stars+silver figure-eight braid;10 one large silver star;11 two near outer edge;12 three;13/14/15 gold braid+1/2/3 large gold diamonds;16 gold figure-eight braid+gold sword/globe/gear author emblem. Both shoulders identical. User canon overrides historical patterns.
Rank names:0 Soldier(Army)/Private(FG,ORPO)/Candidate(Committee/Gestapo);1 Gefreiter/JuniorAgent;2 Sergeant(Army)/Ober-Sergeant(FG,ORPO)/Agent(services);3 Staff-Sergeant/StateSecurityOfficer3;4 Oberhaupt-Sergeant/StateSecurityOfficer2;5 Feldwebel;6 Staff-Feldwebel;7 Lieutenant;8 Ober-Lieutenant;9 Hauptmann;10 Major;11 Oberst-Lieutenant(LtColonel);12 Oberst;13 General-Major;14 General-Lieutenant;15 General-Oberst;16 General-Feldmarshal(Army)/General-Feldgendarm(FG)/General-Oberpoliceman(ORPO)/General-Oberfeldkommando(Committee/Gestapo). Agency-specific names5–15 NOT supplied: no invented names.
V08 work files scripts/build_rank_library_v08.py and render_rank_catalog_v08.py; 68 unique geometry entries (4 colors ×17; same darkblue used by 2 agencies); models to originate only V07; V07 originals untouched. Approximate Source-inch convention 25.4mm/unit; shift target2.5mm=.0984252unit, not physical export certification.
IMPORTANT: announced user attachment image4/image5 NOT on filesystem. New logo is not imported/traced. Rank16 current work is a clearly disclosed manually reconstructed openwork RELIEF (gear, sword, simplified globe), not an exact reproduction of the missing file. Assistant proceeded with this provisional adaptation; user has NOT approved its accuracy. Must disclose on delivery, request original for exact match. No external images/genAI used; actual Blender geometry/render only.

### V08 — implemented and visually reviewed
- New separate `design/v08/human_office.blend`, `human_parade.blend`, `Rank_library_v08.blend`; V07 untouched. In each human scene136new shoulder objects =68pairs, all17ranks×4colorfamilies. Same SECgeometry used by Committee/Gestapo; this is NOT five finished department uniforms. Embedded `V08_SWITCH_RANK.py` changes both shoulders via FAMILY+RANK. DefaultARMY09demonstration only. Library opens with all17Armyboards visible; own `V08_CATALOG_SWITCH.py`.
- Cap badge rebuilt as two8-vertex rigid flat rhombus slabs, old dense bent mesh removed. Centerz72.1515748 =72.25−2.5/25.4. Single plane fit to support only for overallplacement, never pervertexprojection. Backclearance sampled min.020000/max.172552units; 2.5mm usesSource-inchscaleassumption, not independentmeasurement. V07crown/visor/band and all other nonshoulder/nonbadge meshvertices exactly unchanged in bothscenes.
- QA both:58bones, V07rest/hierarchyexactlyunchanged,136variants,0unweighted/0badweights/0zeroareatriangles/0missingUV/0pairmismatch. Capfrontplanarity max2.11e−7unit. Allvariantsrigid syntheticpose edgedistanceerrors head35°<3.73e−6, torso15°<6.13e−6, arms25°=0. No collision/Source/GModacceptance inferred.
- Geometric braid simplified as actual interlacing figure-eight cords, not baked textile texture. Flat field normals smoothed after close-up review; metalstar/diamond facets kept crisp.
- Actual Cyclesrenders:4catalogs `ranks_{ARMY,FG,ORPO,SEC}.png`3600×2200, `rank16_detail.png`1100sq;10uniformrenders1200×950 (`human_{office,parade}_{cap_front,cap_quarter,shoulders_09,shoulder_16,upper_09}.png`). Reviewed officefront, paradequart cap; bothshoulder09,rank16andupperviews. Cataloglabels/JPG,staticembeddedHTML,tableMD/CSV/JSON,modelsZIP produced by `scripts/package_uniform_v08.py`.
- Noexactrank16logoapproved: provisionalmanualreconstructionclearlyflaggedinpubliccommentary,README,HTMLandtable. Stillrequiresuserreuploadforfaithfulartwork. Newimage4/image5stillmissing. DoNOTclaimoriginaltraced/imported.
- Finalinitialrenderprocessv08-a3deadb1intentionallystoppedaftercapshots to smoothfieldnormals. Replacementv08-ac0470aefinishedexit0all6shoulder/upperrenders. catalogprocessv08-blender-c40f2218completedfullfourcolors+rank16. QAprocessv08-a5069a3eexit0. ReleasenotGitHubsynced; lastbackupstillV06main5f0694b.

### V07–V08 GitHub sync requested — blocked on renewed SSH authorization
User explicitly requested immediate upload of everything and repository link. GitHub connector reports unsupported; existing local staging clone remains clean at verifiedV06commit5f0694bf0da9e55f84e4d62517f2ef1f96f96845. Previous temporaryprivatekey absent, noSSHagent, ~/.ssh has nofiles. No newpushperformed. Generated replacement temporary deploykey `/tmp/groennerland-github-backup-v08-key` (private, NEVER copy to workspace/repository) and public `backup/github-backup-v08.pub`. User needs addthispublickey under repositorySettings/Deploykeys withwriteaccess. Old temporarykeymustnotbe assumed recoverable. Afterauthorization: sync ALLnew/modifiedprojectfilesincrementally includingV07/V08,scripts,canonicalMD,QA/renders/logs; preserveexistinghistory, useLFS,verifyremoteHEADandnewLFSavailability. DoNOT rerun full2.3GBbackupblindly. Keyavailabilitymustberecheckednextturn; /tmpnotpersistent. Existingrepohttps://github.com/DrStrasse/GroennerlandBackUpRepo . NoV07/V08uploadclaim untilverified.


### V07–V08 GitHub sync — verified uploaded assets
User authorized replacement SSH deploykey. All current project changes through V08 uploaded incrementally, preserving prior history. Asset commit `d40183cc6f71294e2e7be88cc6e1a279ea6af78a`; 97 new/changed files copied, 743 current unique LFS objects confirmed remotely downloadable, 37 new unique objects. Full inventory hashes checked against Git blobs/LFS pointers; local Git fsck, canonical LFS pointers and new LFS payload SHA256 checks passed. Unchanged source hashes reused from verified inventory after size/mtime comparison. Final receipt commit follows this asset commit; exact final SHA is in local `backup/V08_SYNC_STATUS.json` and user reply. See `backup/V08_SYNC_VERIFICATION.json`. Full remote payload redownload not performed. No game/runtime acceptance implied. Private deploykey remains temporary under /tmp and is NOT backed up.

## V09 — user rejected thin braid, replacement in progress
User attached three real screenshots `uploads/Screenshot_20261214-175919.png`, `Screenshot_20261214-175939.png` (reference dense gold plait), `Screenshot_20261214-175844.png`. Criticism: V08braid too thin, inadequate. Agreed: not merely thicken old two wires; replace with dense broad volumetric multi-cord plait across most shoulder width. User reference controls braid geometry only; no imported historical/SS insignia or rank changes.
New independent `design/v09`: read-only V08bases retained. `scripts/refine_braid_v09.py` replaces ONLY unanchored metal wire components of ranks9–16 in flatlibrary. 3interlaced bundles ×7parallel geometric cords; diameter.064unit; seven-cord bundlewidth.364unit vsV08singlewire.090 (~4x). Lateral envelope1.344/board1.64 (~82% width, NOT projected area coverage). Centerline cos(theta) lateral and sin(2theta) height creates alternating over/under. 2cycles along3.82units. Ends tucked under backing over.30unit, no exposed cut cord ends. New braid material copies with fine Bump; original stars/rank0–8materials unaffected.
New braid maxheight~.367; rigid stars/emblem lifted.11unit as complete pieces to clear braid; mount stems extended from original backing. Rank16logo still provisional old reconstruction, not fixed/exact. Colors/rankcounts preserved. No changes to cap,uniform,belt,ribbons.
`scripts/fit_braid_v09.py`: fits library to V08actual shoulder field only, not to existing braid/stars; shares identical fitted meshes across fourfamilies for9–16;64rankobjectsmodified perhuman,16unique fittedmeshes. Allnonrank meshvertices exactly unchanged; originalrigs retained. `V09_SWITCH_RANK.py` switches bothshoulders0–16. New files alreadysaved (office/parade/library); renders/QA/package still pending at this note.
Initialpreview showed dense much-improved braid but exposed cut ends; rejected internally, builderpatched to bury ends, finalpipeline `v09-b5160b38` rerunningallrenders. Earlier`v09-eeedd840`stopped intentionally. DirectV09renders and staticcomparisonHTML expected. Need visually inspect finalbeforeclaimcomplete.
GitHubpreviousV08backup verified546d1e0f3ae635aa082f7ce95d1d94118866877f. CurrenttemporarySSHkey `/tmp/groennerland-github-backup-v08-key` ABSENT again thisturn; doNOT claimV09uploaded. ExistingremoteV08safe. Publickeydoesnotrestoreprivatekey; renewedwriteauthorization required ifpushrequested.

### V09 — completed local correction / verified results
Finalpipelinev09-b5160b38exit0: rebuiltlibrary,twofittedforms,9actualPNG renders(3librarydetails/catalog+3perhuman). Actualsame-cameracomparisonusesV08paradeshoulder16 andV09paradeshoulder16. Reviewednewgoldflatoblique andofficefittedgold16: dense3×7cordplait, no oldwireframe, cordends tucked into backing. Densebraidfullwidth envelope1.344units; referenceonlybraidstructure, nothistoricalrankdevices.
QAprocessv09-5c4329acexit0bothmodels:58bones,V08rest/hierarchyunchanged,136rankobjects,0badweights/0unweighted/0zeroareatriangles,0missingUV,0pairmismatch. Rigidposeedgedistanceerrorhead35<3.73e−6,torso15<6.58e−6,arms25=0. Syntheticrigidityonly,notcollision/runtime. Non-rankgeometryexactlyunchanged checkedwhilebuilding. Sharedmesh9–16reducesmemory; detailedmastermeshesstillneedbake/LODoptimizationbeforegame.
Deliverables `design/v09/Preview.html` staticembeddedcomparisonwith9figures, `ranks09_16_labeled.jpg`,9rawPNGs,3blends,`V09_Working_models.zip`,READMEandQAJSON. Packagegeneratedby`scripts/package_braid_v09.py`; UIshouldopenPreview. V08unchangedandbackedup; V09localonly. PriorV08GitHubSSHprivatekeyabsent: doNOTclaimpushorautosync.

### V09 GitHub upload requested — authorization blocked
User said «выгружай». GitHub connector unsupported. Rechecked keys: neither prior /tmpprivatekey exists, noSSHagent, ~/.ssh empty. No upload claim. Generated temporary replacement `/tmp/groennerland-github-backup-v09-key`, public `backup/github-backup-v09.pub`; private never inprojectbackup. Need user addpublicdeploykeywithwriteaccess. V09readyzipandfilespresent. On userconfirmation immediately checkkeyexists and authenticate, then incrementalsyncpreservingremote546d1e0history; includeV09,screenshots,allnewnotes/scripts and receipts. Adapt sync_github_v08.py to currentkey/newstage/status without rereading oldcoldstageGitpack that hung; use freshshallowclone+GIT_LFS_SKIP_SMUDGE ifnecessary; verifynewpayloads andremoteLFSavailability. CurrentremoteverifiedthroughV08only.


### V09 — повторная авторизация подтверждена, выгрузка возобновлена
Автор показал Deploy key KeyDep22 с Read/write. SHA256 публичного ключа совпал с новым служебным V09ключом; SSH ls-remote успешно подтвердил main `546d1e0f3ae635aa082f7ce95d1d94118866877f`. Прерывание ответа произошло после проверки доступа, до начала выгрузки; поэтому не считать прерванную попытку загрузкой. Перед новым push дополнен актуальный русскоязычный раздел замечаний и обновлена шапка до V09. Итог ниже дописывается только после проверки GitHub.


### V09 GitHub sync — verified uploaded assets
User authorized replacement SSH deploykey. All current project changes through V09 uploaded incrementally, preserving prior history. Asset commit `621c3dd977c5d276b2d09890207a8690380bebb8`; 44 new/changed files copied, 761 current unique LFS objects confirmed remotely downloadable, 18 new unique objects. Full inventory hashes checked against Git blobs/LFS pointers; local Git fsck, canonical LFS pointers and new LFS payload SHA256 checks passed. Unchanged source hashes reused from verified inventory after size/mtime comparison. Final receipt commit follows this asset commit; exact final SHA is in local `backup/V09_SYNC_STATUS.json` and user reply. See `backup/V09_SYNC_VERIFICATION.json`. Full remote payload redownload not performed. No game/runtime acceptance implied. Private deploykey remains temporary under /tmp and is NOT backed up.

## V10 — новая правка автора: расположение, объём и историческая конструктивная основа
Автор о V09: «В целом уже хорошо, но нужно ещё всё правильно расположить на погонах, по объёму, по размещению и т.д. Изучи в открытых источниках немецкие погоны Вермахта и возьми их за основу». Это положительная общая оценка плетения V09, но НЕфинальнаяприёмка: требуетсядоводка.
Начато исследование открытых источников: David A.Suter, Officer Shoulder Boards / Rank-Branch-Unit; коллекционныйразборTheMarshal’sBaton; немецкийобзорSchulterstück. Прочитаныстатьи,просмотреныFig24/25/26/26b/27/28. Выводы,источники,границыдостоверности иконкретныедизайнрешения — `design/v10/RESEARCH_AND_DECISIONS.md`. Это вторичные/коллекционныеисточники, не изученныйпервичныйустав; точныеуставныемиллиметрынеутверждать.
ЦельV10: тканеваятоникаяскруглённаяподложкавместотолстойзолотойпластины; полноценнаяпуговичнаяпетля; согласованныйобъёмкосыизнаков; композиционныеотступыисимметрия; меньшаядоминирующаяэмблема№16свидимымплетениемвокруг. Накладкидолжныбытьжёсткими, опиратьсянакосу/крепёжибезпрорезания, нележатьнауниверсальнойвысокойподставке.
ИсторическаяосноваконструкцииНЕменяетавторскийканон:плетениес№9,серебро9–12,золото13–16,ромбы13–15,эмблема16;всецвета,звания,количествасохранить. Незаменятьзвёздыисторическимичетырёхконечнымиавтоматически, недобавлятьорлов/свастики/жезлы/шифровки. Ведомственныйузкийкант—дизайнадаптация,неприписыватьисторическойтаблицецветов. V09/источникинеперезаписывать; новаякопияV10.


### V10 — реализовано, проверено в Blender; новая версия ещё не принята автором
- Независимые `design/v10/human_office.blend`, `human_parade.blend`, `Rank_library_v10.blend`. №0–8 и все не-погонные вершины формы сохранены; не менять фуражки/ремни/планки под видом исправления погон.
- Тканевая основа.065ед.вместо.12, не золотойметаллическийлист; скруглённыйконтур, замкнутыйведомственныйкант, вшивнойязычок. Ведомственныйкант — адаптация, не историческаянорма. Пуговицадиаметром.504ед. внастоящейU-петле, концыпетлиубранывподложку. Скрытыеопоры/крепёжвоснове — намеренные конструктивныеконтакты.
- №9–12двеширокиеполосыпо11шнуров, №13–16трижгутапо7. Числошнуров — техническоерешение, неканонпользователя. Пяти/четырёхисторическихбоковыхпетельточноневоспроизводит: адаптацияподисходнуюдлину. Внутренняяпробадвухслишкомузкихсеребристыхполосбылаотброшенаиз-запустот; финальныйсеребристыйвариантрасширен, отверстиясильноуменьшены. №9парызвёздвыровнены; №10однапоцентрурабочегополя; №11двепродольноближекплечу; №12компактныйтреугольник; №13–15ромбывпродольномряду.
- №16эмблема78%прежнегогабарита, металлическиеслоитоньше,сатинированные; по-прежнемуприближённыйрисунок, неимпортточногооригинала. Новый `uploads/image-5.png` — скриншотV09погона, НЕотсутствовавшийраньшелоготипссовпадающимименем.
- Посадкакаждойжёсткойнакладки/головкипуговицыиндивидуальноопределяетсяпосэмпламнастоящейкосы. Сначалаплоскаябиблиотека, затемотдельнаяпроверкавобоихизогнутыхплечах. Коррекция—цельныйсдвигметалла, безподгонкивершинзнакапошнурам; ножкиудлиняются/укорачиваются.
- QA обеихсцен:58костей,rest/иерархияV09совпадают;136погонныхобъектов;0плохихвесов/0невзвешенных/0нулевыхтреугольников/0мешейбезUV/0несовпаденийпар. Синтетическаяжёсткость: head35ошибка<3.73e−6, torso15<6.38e−6, arms25=0. Это НЕигроваяпроверка.
- Выборочнаяконтактнаяпроверка:25группвплоскойбиблиотеке, по50группвкаждойчеловеческойсцене(накладки+пуговицы,16уникальныхмешей;четыресемействаделятгеометрию,цветазаданыOBJECTmaterialoverrides). Итоговыеминимальныезазорыввыборках.008419..010384ед.дляизогнутыхплеч, .009дляплоских. Необъявлятьэтополнойнепрерывнойпроверкойвсехсамопересеченийкосы/крепежа. Данные `*_v10_seating.json`.
- Финальныйпроцессv10-70c6ea16завершилсяexit0,V10_PIPELINE_COMPLETE:сборка,контакт,12PNG,QAобоихмоделей. Осмотреныпрофиль,видсверху,серебро09,золото15/16,парадныеоба-плеча09и16крупно. ПервоначальнаяпопыткаbuilderошибласьграницейизвлеченияклассаMesh(исправленоnewlineoutline); промежуточныеpipelineпрерваныдляисправлениязамкнутостиканта/укладкиконцов/плотностисеребрянойкосы. Онинефинальныйрезультат.
- Выдача:статический `Preview.html` со сравнениемV09/V10,профилеми12фигурами;12прямыхBlenderPNG,подписанныйкаталог,3blend,README,исследование,QAJSON,ZIPмоделей. Финальнаяоптимизация/bake/LOD/Source/GMod/flex/physicsнеприняты. АвторещёнеоценивалV10.
- ПродолжитьранееавторизованноерезервированиевтотжерепозиторийвсеминовымифайламииMarkdown,еслиключещёдоступен. ПриватныйV09ключприэтойпроверкедоступенв/tmp; не включатьеговпроект/архивы. Результатpushзаписыватьтолькопослеверификации.


### V10 GitHub sync — verified uploaded assets
User authorized replacement SSH deploykey. All current project changes through V10 uploaded incrementally, preserving prior history. Asset commit `de3ed3a29974f1c1f6cc79cacab8bd87b4f877ff`; 54 new/changed files copied, 779 current unique LFS objects confirmed remotely downloadable, 18 new unique objects. Full inventory hashes checked against Git blobs/LFS pointers; local Git fsck, canonical LFS pointers and new LFS payload SHA256 checks passed. Unchanged source hashes reused from verified inventory after size/mtime comparison. Final receipt commit follows this asset commit; exact final SHA is in local `backup/V10_SYNC_STATUS.json` and user reply. See `backup/V10_SYNC_VERIFICATION.json`. Full remote payload redownload not performed. No game/runtime acceptance implied. Private deploykey remains temporary under /tmp and is NOT backed up.

## V11 — замечания автора: шея/горло, ведомственная форма, бодигруппы и компиляция
- Автор приложил `uploads/image-6.png`: аномальные мелкие тёмные детали под подбородком, в области шеи/горла и внутреннего воротника. Внимательно осмотреть реальный меш, материалы, нормали и веса. Лишнего не должно быть; не скрывать дефект только ракурсом.
- Дословное требование: «погоны — это отдельные бодигруппы. Начиная от 0 до 16 — каждый вид погон отдельные бодигруппы». Не считать Blender hide-переключатель реализацией Source bodygroups. Подготовить отдельные парные меши для №0–16. В Source 17 независимых включаемых групп допускают наложение: технически безопасный альтернативный selector с 17 состояниями описывать отдельно, не подменять им требование без согласования.
- Автор ждёт настоящие Blender-рендеры ведомственной униформы Жандармерии, Полиции Порядка, пехоты, а также ранее запрошенных Гестапо/Комитета. Цвета по сохранённому канону: FG красные отличия/длинная MP; ORPO тёмно-зелёная основа/голубые отличия; пехота жёлтые полосы; SEC чёрная основа/тёмно-голубые окантовки, тёмно-синие полосы погон.
- Работать в отдельных копиях V11, исходники/V10 не изменять. Проверить доступность Crowbar/studiomdl, подготовить QC/SMD/материалы для компиляции; подготовка не равна успешной компиляции/GMod acceptance.
- Предыдущий ответ был заблокирован не запускавшейся рабочей средой: тогда MD не записан, правки/рендеры не выполнены. Сейчас среда восстановилась; запись внесена, запущен осмотр V10 в Blender. V10 remote main c8da064f4e8458a7ee3b0310cbe0ead7c0073d04.

### V11 — выполненная геометрия, ведомственная покраска и 19 новых Blender-кадров
- Восемь отдельных копий `design/v11/{fg,orpo,army,sec}_{office,parade}.blend`. Исходники/V10 не перезаписывались. Полевая модель и киборги в этой итерации не менялись.
- Причина аномалии у шеи подтверждена сравнением: два объекта `V05_collar_edge` по126вершин имели выступающие наконечники у внутренней кромки воротника. Они полностью удалены из всех8копий. `neck_close_before.png`, `neck_close_no_edges.png`, `army_office_neck_clean.png` показывают реальную разницу, без замены ракурса.
- FG: приглушённый серо-зелёный текстиль, красные отличия/околыш, авторская длинная MP_Armband из `groenner_output/AGroenner_workbench.blend` (576вершин), сохранены рисунок/UV, заново подогнана к рукаву, веса интерполированы по одежде. Первая проба радиальной посадки схлопнула толщину и дала муар: отвергнута, финальная посадка сохраняет отдельные внутреннюю/наружную поверхности, смещение.07–.16ед. Это не полный collision proof.
- ORPO: тёмно-зелёная основа, голубые ведомственные детали. ARMY: зелёная основа, жёлтая узкая отделка. SEC: чёрная основа, тёмно-голубая отделка/околыш; канонические тёмно-синие полосы погон сохранены. Новые канты брюк и манжет построены по фактической поверхности, не прямыми висящими стержнями. Кожа/козырьки/рисунок фуражки/планки и широкий парадный ремень сохранены.
- 19новыхPNG: поfull/upperна8сцен, 2дополнительныхFGmp_side, 1armyofficeшея. Офисные рендеры №6, парадные №9; все136вариантныхпогонныхобъектов остаются в каждом blend. `V11_SWITCH_RANK.py` — только Blenderпереключатель; Sourceотдельно.
- `build_departments_v11.py` завершился `V11_DEPARTMENTS_COMPLETE`. Все8отчётов:0невзвешенных,0весов>3,0плохихсумм,0нулевыхновыхтреугольников,0новыхмешейбезUV.
- `audit_masters_v11.py` / `MASTER_VERIFICATION.json`:58костей, rest+иерархия и все вершины головы точно совпали с соответствующейV10, удалённыхшнуровнет,136rankobjects;8/8pass. Сцены пересохранены с камерой полного роста.
- **Существенное уточнение о лице:** аудит нашёл **0 shape keys в головах исходных V10 и новых V11**. Геометрия головы сохранена, но нельзя говорить «все лицевые формы готовы/сохранены» как о функционирующих flex. Исходные decompiledVTA сохранены в проекте; их перенос/исправление AU12/AU18 ещё необходим. Это отдельный production blocker.

### V11 — настоящий экспорт Source, не завершённая компиляция
- Установленный BlenderSourceTools реально экспортировал8наборов:body.smd,rank_00..16.smd(обаплеча),однофреймовыйidle.smd,QC. ОсновнойQC содержит **17отдельныхбодигрупп** по прямому требованию автора. №0:studio/blank, №1–16:blank/studio, defaultstate0 у всех означает только№0видим. Подготовлен Luahelper по именам групп для включения ровнооднойпары, но не тестирован в игре. SelectorQCсоднойгруппой/17состояниями — только обозначенная альтернатива, не подмена требования.
- Детальные мастер-blend не переписаны экспортом. Экспортные погоны9–16упрощены~2400tri/плечо, старые трубчатые деталиV05/V06до40%,нормали0–8сглажены. Это диагностическаяоптимизация, НЕфинальныйLOD/normalbake; прежние контактные гарантии не переносятся на упрощённые меши.
- Первый экспорт превысил консервативный бюджет65536splitвершин (до111677), обнаруженоQA, исправлено экспортной оптимизацией. Финально51656..57296расчётныхsplitвершин на8сцен;5–7материалов/модель. Числа из собственногоSMDпарсера, не изstudiomdl.
- При упрощении мягких кривых возникли дополнительные4-евлияния костей (в мастерах их не было): экспорт повторно ограничен top3 и нормализован. `weight_normalization.json` фиксирует фактические отбрасывания/округления. SMDфинально:0плохихвесов/0невалидныхboneID/0нулевыхгеометрическихtri/0NaN;скелеты всех19SMDвнутрикаждоговариантасовпадают;всеQC→SMDиVMT→VTFзависимостинайдены.
- Однотонные материалы собраны в атлас; текстуры лица/рта/рук/MPотдельные. Реальные RGBA8888VTF7.2 сформированы изPNG. ПростейшийVertexLitGenericнеравенBlenderPBR.
- Исходные Sourceeyes не имели пригодныхirisUV. Первая bakeпроба далаоднотонные/чёрные карты, отвергнута; исправлено отдельной планарнойX/Zразвёрткой глаз с сохранением полногоbboxголовы приbake. Просмотрена настоящаякарта срадужкой/зрачком/склерой; применена ко всем8экспортам,UVвbodySMDобновлены. Это статические диагностические глаза, неSourceEyeRefract/eyeballtracking. Мастера не изменены.
- Финальная статическаяпроверка `source/VERIFICATION.json`:8/8 `STATIC_DEPENDENCIES_CHECKED_NOT_COMPILED`,errors[]. Обратный импортSMD и независимыйVTFdecodeзапущеныотдельно; результат фиксировать только по `source/ROUNDTRIP.json`.
- Crowbar0.74скачан из официального https://github.com/ZeqMacaw/Crowbar/releases/tag/v0.74 и распакованвtools/Crowbar_0.74/app/Crowbar.exe. SHA256архиваa33d16ea4894ec01686e53d01c6a2b8f816f4abdaead7ece41262e03ffa9c13f. НетWine/Mono/.NET/studiomdl:EXEнеисполнялся,Sourceкомпиляции/новогоMDL/PHYнет. Подготовлены инструкцияCrowbar,compile_all.ps1иSOURCE_STATUS.md. Не подменять подготовку успешнойкомпиляцией.
- Остаютсяproductionblockers:реальныйstudiomdl/MDLroundtrip,финальныеbake/LOD/повторнаяпосадкапогон,flex/VTA/движущиесяглаза,игровыеанимации/attachments/hitboxes,простые проверенныеconvexhulls/physgun,визуальнаяприёмкаавтораиоригиналэмблемы16.

### V11 — финальная локальная проверка обмена
`roundtrip_source_v11.py` завершился `V11_SMD_ROUNDTRIP_COMPLETE`:8/8вариантовpass, вкаждомреальноимпортированыbody.smdиrank_16.smdнаодин58костныйскелет, максимальнаядистанциявершинимпортадоэкспортныхкоординат0,0плохихвесов. ЧерезнезависимыйSourceIOдекодерпрочитанывсе46VTF. Это НЕобратныйимпортMDLиНЕпроверкаигры.
Автономнаягалереяготовитсяс20фигурами(19новыхкадров+контроль«до»),ZIP8Blender-мастеровиотдельныйSourceworkbenchсCrowbar.exe;хеши/размерыпослеупаковкив`design/v11/RELEASE_VERIFICATION.json`. MDвZIP—копиянамоментупаковки. GitHubV11публиковатьтолькопослефинальнойупаковкиипроверки;предыдущийverifiedremoteV10c8da064.

### V11 — дополнительное ограничение UV экспортной копии
Контрольпередвыдачей:вFGbody.smdимеются128треугольниковснулевойUVплощадью(при0нулевыхгеометрическихtri),унаследованныхоторигинальнойтолстойMPповязки;востальных6вариантах0. Оничислятсявstatic_verification.json,не скрыты. ДиагностическийVertexLitGenericбезbump/phongихнеиспользуетдляфинальногоnormalbake,ноэтиUVкромокнеобходиморазвернутьдоproductionnormal/tangentbake. СтатусSTATIC_DEPENDENCIES_CHECKEDНЕозначаетзавершённыйUV/bake. ПакетысодержатточныйJSON,MDвархивах—состояниенамоментупаковки.


### V11 GitHub sync — verified uploaded assets
User authorized replacement SSH deploykey. All current project changes through V11 uploaded incrementally, preserving prior history. Asset commit `a931027f0050b6883b172ad51dc8111fd7d8399a`; 425 new/changed files copied, 841 current unique LFS objects confirmed remotely downloadable, 62 new unique objects. Full inventory hashes checked against Git blobs/LFS pointers; local Git fsck, canonical LFS pointers and new LFS payload SHA256 checks passed. Unchanged source hashes reused from verified inventory after size/mtime comparison. Final receipt commit follows this asset commit; exact final SHA is in local `backup/V11_SYNC_STATUS.json` and user reply. See `backup/V11_SYNC_VERIFICATION.json`. Full remote payload redownload not performed. No game/runtime acceptance implied. Private deploykey remains temporary under /tmp and is NOT backed up.

## V12 HANDOFF — постоянное поручение: инструменты, структура Source и вся линейка male

Автор потребовал передать следующему агенту Blender, инструменты, компиляторы и среду исполнения через GitHub. Обязательны лимиты Source, бодигруппы, бронежилеты, налокотники/наколенники, отдельные части на общем скелете, корректные анимации для male04 и далее, заполненные QC, VMT/VTF, пути, UV и bake. Новые папки — короткие английские имена по структуре Source. Нужны ссылки именно на реальные скомпилированные результаты, а не только рендеры. Все замечания сохранять здесь и на GitHub.

### Что это означает для сборки

- Части экспортировать отдельными weighted SMD на согласованном skeleton/rest pose. Сохраняются **17 отдельных парных бодигрупп погон №0–16**, контроллер включает ровно одну пару. Не заменять их одним selector без согласования.
- Если нужны отдельные accessory MDL с bonemerge, проверить bind pose, ориентацию и сохранение нужных костей. Совпадения имён костей недостаточно. Bodygroups не переключают скелет или collision model.
- Плиты — жёсткие, ткань/ремни — мягкие. Проверять контакт в движении плеч, локтей и коленей, крепления фонарей/шлемов/очков/подсумков/пояса. Не возвращаться к кубикам на суставах. Нужна простая проверенная физика и удобный physgun-захват.
- Финальные UV, high→low normal/tangent bake, LOD, mipmaps и корректная конвенция normal map обязательны. Диагностический цветовой атлас V11 — не финальный bake.
- Форматы: `.mdl` + `.vvd` + `.dx90.vtx`; `.phy` при физике, `.ani` при отдельных анимациях. VMT/VTF — материалы и текстуры. QC/SMD/DMX/VTA — исходники; VTA не текстура и не обязательный runtime-файл. Пользовательские «vte/x90» не превращать в выдуманные расширения: объяснять VTF и `.dx90.vtx`.
- `release/ready/` — только реальные новые проверенные сборки. Не переименовывать файлы в MDL, не выдавать старые исходные MDL за результат новой работы, не представлять пустую папку как готовую модель.

### Реально сохранённые инструменты

- `tools/packages/` содержит настоящий архив **Blender 4.5.9 Linux x64** (377929956 bytes), официальный SHA256-список и соответствующий исходный код Blender (85102724 bytes). SHA256 бинарного архива проверен: `dcdc3eca6c9825bb35a8033b689c053f3cb5a9b0cd2a61b2eac2a49436b4ad3d`. Для исходного архива записан наблюдаемый хеш, но он не проверен по бинарному официальному списку.
- Сохранены архивы точных коммитов SourceIO/BST, Git LFS 3.8.1 с проверенным официальным хешем, CPython 3.13 Linux x64 wheels и зависимости. Crowbar 0.74 EXE/7z дополнены исходниками официального тега и лицензией с авторством ZeqMacaw (CC BY-SA 3.0). Оригинальный EXE не изменялся.
- Сохранены **78 Debian trixie amd64 DEB**: Wine 10, PRoot и недостающие на этой базе зависимости; подписанные метаданные apt; Wine Mono 9.4 MSI. Это не полный образ ОС и не 32-битный Windows-стек.
- Wine реально исполнил `--version`: `wine-10.0 (Debian 10.0~repack-6)`. PRoot также исполнил проверку версии. Rootless-инициализация Windows-среды не удалась из-за перемещённых NLS/DLL-путей (`cannot get path to ntdll.so`). **Crowbar GUI и компиляция не проверены.** Неуспешный эксперимент явно назван `wine_rootless_experimental.sh`, это не готовый launcher.
- Dockerfile — только рецепт: Docker здесь отсутствует, образ не собран/не тестирован. Основной путь компиляции — native Windows с SDK установленной игры. Для x86-компилятора могут понадобиться Wine32/i386; эти пакеты не кэшированы.
- `toolchain/LOCK.json`: **107 файлов / 765054981 bytes**. `restore.py --verify --blender` успешно проверил все пакеты и выполнил Blender `--version`. Установленные `.local/.cache/.venv` могут исчезнуть; восстанавливать из настоящих архивов в `tools/packages`, сохранённых через Git LFS.
- Matching game **studiomdl и DLL игры не найдены**. Crowbar не заменяет studiomdl. В публичном Valve Source SDK (commit `80092f45d567dd680e798f1f9245e719f5fe2155`) среди `src/utils` studiomdl отсутствует. Сохранённые `studio.h`, LICENSE и README — справочные, не компилятор. В `compiler_paths.example.json` честные `null`, не фиктивные пути.
- Нужен компилятор из законно установленной целевой игры/SDK; записать версию, SHA256, game path и полные логи. Не предполагать автоматически право публичного распространения проприетарных DLL. Не архивировать пароли, Steam-токены, private SSH keys и пользовательский Wine prefix. Происхождение/лицензии пакетов описаны в `toolchain/SOURCES.md`.

### Новая структура и проверки

Старые версии не перемещались и не перезаписывались. Добавлены:

```text
source/modelsrc/humans/male_04/<army|fg|orpo|sec>/<office|parade>/
  uniform.qc
  mesh/body.smd, rank_00.smd ... rank_16.smd
  anim/idle.smd
  status.json
source/materialsrc/humans/male_04/<department>/<role>/
release/candidate_addon/materials/models/groennerland/humans/male_04/...
release/ready/
toolchain/
reports/
```

Это восемь реальных диагностических кандидатов V11 в упорядоченной структуре, не восемь новых визуальных моделей. В materialsrc лежат PNG, в candidate_addon — настоящие VMT/VTF; `$cdmaterials` и `$basetexture` согласованы. Новые runtime-пути — ASCII, нижний регистр. Авторские исходные имена сохранены.

**`release/ready/index.json`: `NO_VERIFIED_COMPILED_RELEASE`, `models: []`.** Новых MDL/VVD/VTX/PHY нет. Ссылка на эту папку обозначает статус ожидания, не наличие сборок.

`check_source_project.py` прошёл на восьми наборах без ошибок зависимостей, скелетов, весов, per-SMD бюджетов и путей. Каждый: 18 bodyparts (основное тело + 17 погон), 131072 комбинации, 5–7 материалов, 58 экспортированных костей (оценка с implicit root: 59). Статус: **`STATIC_INPUTS_VALID_NOT_RELEASE_READY`**.

Полигональные числа разделены явно:
- Тело + одна активная пара погон: **19498–25730 tri**.
- Сумма всех 17 вариантов, включая скрытые: **82374–88606 tri**.
- Отдельные SMD меньше 65536 tri; aggregate split-вершины: **51656–57296**.
- All-state цель 65536 tri — **консервативный проектный review target**, а не доказанный универсальный лимит одного MDL любой ветки. Эта цель превышена; перед production и добавлением брони нужна дополнительная оптимизация/проверка компилятора.
- Остаются single-mip текстуры и 128 FG UV-degenerate треугольников: финальные UV/bake ещё не приняты.

PC Source SDK `studio.h` содержит определения 65536 tri/verts, 32 materials, 128 bones, 3 weights/vertex, 10000 flexverts/mesh. Применение предела зависит от объекта/стадии/ветки: не объявлять готовность только по цифрам. `source/policy.json` отделяет SDK definitions от project budgets, учитывает implicit root, product bodygroup states и будущие материалы защиты. Цель 32 bodyparts — проектная консервативная проверка, не доказательство общего ограничения любой игры.

`check_compiled_set.py` проверяет IDST/IDSV, длину MDL, build checksums MDL/VVD/DX90.VTX/PHY и наличие лога. Негативный тест отсутствующей сборки корректно отклонён; фиктивных бинарников не создавалось. Даже положительная проверка companion-файлов не равна runtime/визуальной приёмке.

### male04–09: фактическая совместимость

`audit_male_sources.py` прочитал настоящие QC/reference SMD, результат — `reports/male_sources.json`.

- У всех шести исходников 58 костей и одинаковая иерархия. male05/07/08 отличаются только погрешностями порядка 1e−5…2e−5, в пределах теста 1e−4. **Не называть округление сломанным ригом и не навязывать ненужный retarget.** Анимацию, контакт, глаза и лицо всё равно проверять на каждом.
- В `decompiled/male06_dec` QC объявляет **male_07.mdl**, дублируя male07. Идентичность заблокирована: найти правильный male06 или уточнить исходник, не изобретать его переименованием.
- male09 имеет значимые bind-отличия кистей, около 0.0679 rad (~3.9° одной Euler-компоненты). Требуется осознанный review/retarget/test; нельзя слепо назначать общую анимацию. Это сравнение локальных reference-значений, не непрерывный тест анимации.
- Новые офисные/парадные экспорты есть только для male04. male05–09 готовыми не объявлены.

### Броня и защита: наличие не равно готовой сборке

Read-only Blender-аудит V04: 58 костей, **268 именованных component-объектов** категорий vest/knee/helmet/belt/pouch/holster; в проверенных base-мешах нет плохих весов/невзвешенных вершин. Это 268 деталей, включая мелкий крепёж, **не 268 отдельных скомпилированных моделей**. Список, armature targets, UV-флаги и распределение весов — `reports/field_parts.json`.

Именованного налокотника name-based аудит не выявил. Осмотреть/идентифицировать или смоделировать; не заявлять его готовым. Полевая армейская V04 и офицерская V11 — отдельные основы, их bind-совместимость не следует автоматически из одинакового количества костей. Впереди согласование common rest, отдельные экспорты частей, контакт в движении, UV/bake/LOD, простая физика и реальная компиляция.

### Продолжение и GitHub

Точка входа для следующего агента: **`toolchain/NEXT_AGENT.md`**. Каноническая память — этот MD. Восстановить архивы, проверить source/project.json и reports; устранить male06 identity / male09 bind; выполнить UV/bake/LOD, перенос VTA и движущиеся глаза, крепления/защиту, анимации и физику. Получить matching compiler, компилировать с настоящими логами, выполнить MDL roundtrip и проверку в игре. Только затем наполнять `release/ready/` реальными файлами и ссылками.

Архивы и новая структура должны быть выгружены в тот же GitHub через LFS. Private key в `/tmp` сейчас доступен, но намеренно не передаётся в GitHub; при утрате потребуется новая авторизация. До результата проверки push не заявлять. Предыдущий подтверждённый main: V11 `c61495886ab29d696293994e57fee05d0ee0ee2a`; результат V12 — в новом sync receipt.


### V12 GitHub sync — verified uploaded assets
User authorized replacement SSH deploykey. All current project changes through V12 uploaded incrementally, preserving prior history. Asset commit `fe772e9439e142870157d51526b8702f094c652b`; 460 new/changed files copied, 943 current unique LFS objects confirmed remotely downloadable, 102 new unique objects. Full inventory hashes checked against Git blobs/LFS pointers; local Git fsck, canonical LFS pointers and new LFS payload SHA256 checks passed. Unchanged source hashes reused from verified inventory after size/mtime comparison. Final receipt commit follows this asset commit; exact final SHA is in local `backup/V12_SYNC_STATUS.json` and user reply. See `backup/V12_SYNC_VERIFICATION.json`. Full remote payload redownload not performed. No game/runtime acceptance implied. Private deploykey remains temporary under /tmp and is NOT backed up.

## V13 — новая претензия автора: фуражка и низ брюк
Автор отверг покраску/расположение деталей на фуражке V11 и ломаные цветовые пятна у обуви. Приложены четыре файла «Снимок экрана 2026-12-14 213221.png», «213225.png», «201747.png», «201753.png»: первые два — дефекты собственных рендеров, последние два — конструктивные фото-образцы фуражек. Требуется сравнить ремешки над козырьком, крепления, околыш, границы тульи/козырька, исправить покраску низа штанов. Предыдущий QA весов/рига не является проверкой правильности покраски/силуэта.
Работать в новых V13-копиях всех ведомственных office/parade; оригиналы/V11 не переписывать. Сохранить цельный опущенный ромб V08 и канон погон. Фото — основа конструкции, не разрешение автоматически добавлять исторические эмблемы или менять ведомственные цвета. Тулья, околыш, козырёк, ремень/двойной шнур должны быть логично разделены; шнур крепится у висков, а не тонкая полоса вокруг случайного среза тульи. У брюк/обуви проверить реальные connected components и UV/material границу, не красить случайные треугольники по высоте центра.

### V13 — ход исправления и отбракованный прототип
Первый пробный rebuild тульи дал неправильный купол и плоский горизонтальный околыш. Он **отбракован**, сохранён только для истории в `design/v13/rejected_prototype/`; не путать с актуальными master. Скрипт этого эксперимента: `scripts/fix_cap_pants_v13_rejected_prototype.py`.

В актуальной правке исходная геометрия тульи/околыша V11 сохранена. Обнаружены четыре UV-острова: 267 и 210 полигонов тканевой части, 183 наружного околыша и 119 внутренней поверхности. Это позволяет назначить чёрный околыш по конструктивным границам, а не случайному глобальному Z-срезу. Полный rebuild силуэта оказался не нужен. Новый ремень/жгут следует наклонной нижней кромке исходного околыша; точки крепления по бокам, плотный двойной серебристый многожильный жгут на парадной и толстый чёрный кожаный ремень с держателями на офисной. Тонкий ведомственный кант идёт по верхней кромке околыша. Козырёк и геометрия ромба сохранены; допускается только единый Y-сдвиг пары ромба для контакта, не высота/сгиб.

Брюки: настоящий связный тканевый компонент 389 вершин и два компонента обуви по 114. Исправляется material assignment (у FG 75 полигонов), геометрия/UV/веса базовых брюк не меняются. Пробный лампас с ray sampling прерывался на складках — заменён точным отсечением полоски на исходных cloth-треугольниках; на повторном крупном рендере FG парадной непрерывность восстановлена.

Повторные реальные Blender-рендеры FG parade просмотрены спереди/сбоку/3-4 и низ брюк: купол удалён, исходная тулья сохранена, широкой красной окраски ткани/обуви больше нет, жгут объёмный и проходит над козырьком по околышу. Это визуальная проверка агента, **не авторская приёмка**. Остальные семь копий создаются тем же скриптом; окончательные результаты — в QA/галерее после завершения.

V13 — детальные Blender master: жгут содержит геометрию плетения и требует bake/LOD перед Source. **V11 QC/SMD/VMT/VTF в `source/` и `release/candidate_addon/` не обновлялись до V13**, результаты старых Source-аудитов нельзя приписывать новым мешам. Скомпилированных V13 MDL/VVD/VTX/PHY нет. Веса/нулевые площади не доказывают правильность посадки и окраски; визуальная проверка выполняется отдельно.

### V13 — все восемь конструктивных вариантов сохранены
`batch.log` завершился маркером `V13_PIPELINE_COMPLETE`, семь новых вариантов + FG parade из повторного прототипа сохранены в корне `design/v13/`. Просмотрены сравнительные листы всех восьми фуражек и низа брюк; дополнительно крупные FG фронт/бок/3-4, офисный ремень и ORPO парадная. У всех сохранены ведомственные цвета: FG красный, ORPO голубой, ARMY жёлтый, SEC тёмно-голубой. Видимые широкие красные пятна и разрывы полос на проверенных видах устранены. Низкоугольная исходная геометрия ботинок/складок не переделывалась: это правка окраски/лампаса, не новая обувь.

Новые детали: office 1762 vertices / 2902 tri; parade 11434 vertices / 22194 tri. Это только новые детали детального master, **не полный или активный Source-бюджет**. `scene_mesh_triangles_including_hidden_reference_not_source_budget` в аудите считает всю сцену, включая скрытые reference/high-detail объекты; её нельзя выдавать за размер экспортируемого игрового меша. Нужны оптимизация геометрического плетения, bake/LOD и новый экспорт. Статические проверки новоделов: 0 unweighted, 0 bad weights, 0 zero-area, UV присутствуют; они не заменяют motion/contact/runtime и визуальную приёмку автора.

### V13 — финальная локальная проверка
`audit_render.log` завершён `V13_ALL_AUDITS_RENDERS_COMPLETE`: все 8 сохранённых master повторно открыты и сравнены с V11. Скелет/rest matrices неизменны; у 158–171 сохранённых мешей на вариант совпали геометрия, object matrices, UV и веса. 136 rank-объектов на вариант сохранены. В новых деталях 0 unweighted/bad weights/zero-area. Это статическая сохранность, не тест деформации/анимаций в игре.

В корне V13 29 новых полноразмерных PNG + 3 контрольных V11 «до». Подготовлена автономная статическая `gallery.html` (32 изображения, встроенные JPEG-превью в исходном разрешении; полноразмерные PNG лежат отдельно), архив `v13_masters.zip` с 8 Blender-файлами и QA. Просмотрены общий сравнительный лист всех 8 вариантов, листы фуражек/низа брюк, дополнительно крупные SEC/FG и общие ARMY/ORPO. Все изменения/отбраковка записаны; окончательная художественная приёмка остаётся за автором. GitHub-публикация подтверждается только новым V13 sync receipt после push.


### V13 GitHub sync — verified uploaded assets
User authorized replacement SSH deploykey. All current project changes through V13 uploaded incrementally, preserving prior history. Asset commit `457f418b0b7f02a7fd2c13afc185de069c4b5201`; 93 new/changed files copied, 997 current unique LFS objects confirmed remotely downloadable, 54 new unique objects. Full inventory hashes checked against Git blobs/LFS pointers; local Git fsck, canonical LFS pointers and new LFS payload SHA256 checks passed. Unchanged source hashes reused from verified inventory after size/mtime comparison. Final receipt commit follows this asset commit; exact final SHA is in local `backup/V13_SYNC_STATUS.json` and user reply. See `backup/V13_SYNC_VERIFICATION.json`. Full remote payload redownload not performed. No game/runtime acceptance implied. Private deploykey remains temporary under /tmp and is NOT backed up.

## V14 — замечания автора после V13
Автор: «В целом выглядит неплохо», фуражка исправлена, результат виден и положительно оценён. **Конструкцию фуражки V13 сохранить**, не перезапускать её переработку. Это не общая Source/runtime-приёмка проекта.
Остались дефекты покраски воротника. Четыре подобия карманов кителя/туники отвергнуты: сделать полноценные конструктивные карманы либо убрать вовсе. Для V14 выбран разрешённый чистый вариант без карманов: убрать имитации и восстановить ткань без прорезей/теневых остатков; проверить, не встроены ли они в основной меш/текстуру. Воротник: проверить наружную/внутреннюю поверхности и конструктивные границы материалов, не повторять покраску по случайному глобальному Z-срезу. Новые отдельные копии V14, V13/оригиналы сохранить. Крупные фронтальные/косые рендеры шеи и торса, сохранность рига/весов, общий MD и GitHub обязательны. Старые Source-кандидаты остаются V11 до явного нового экспорта.

### V14 — диагностика и выбранное исполнение
У кителя `04_tunic` 1437 вершин / 2575 полигонов, один связный компонент. Старый V06 алгоритм красил шею условием `z > 61.7 && abs(x) < 3.1`; поэтому граница была прямоугольной и попадала на соседние участки наружной ткани/плеч. Внутренние панели шеи оставались частично другого цвета. UV-аудит нашёл 17 островов; внутренние neck/facing-панели отделяются по связности UV и их компактному положению в шее. Внешний воротник интегрирован в основную панель ткани, **не объявлять его отдельным UV-островом**.

Выбрано спокойное исполнение: **наружный воротник полностью в цвет ткани кителя; внутренняя обтачка/подкладка горловины тёмная**, манжеты не менять. Так убирается неестественный прямоугольный тёмный лоскут без выдуманной границы на груди/спине. FG office: 163 изменённых material indices; геометрия/UV/веса кителя неизменны. Крупные передний, косой и задний рендеры прототипа просмотрены: резкого прямоугольного пятна нет, внутри окраска цельная. Это выбранный вариант на оценку автора, не его заочная приёмка V14.

Карманы — отдельные наложенные линии `V05_welt_pocket*` и `V05_welt_lower*` (по четыре объекта), не конструктивные мешки/клапаны/прорези. Они удалены из новых копий. Основа кителя под ними **уже была цельной**: зашивать отверстия, менять топологию и перерисовывать текстуру не потребовалось. Нельзя писать, что смоделированы полноценные карманы: выбран разрешённый вариант без них. Естественные складки исходной ткани сохранены. Плечи, погоны, планки, MP-повязка, пояс, брюки и положительно оценённая фуражка V13 не перерабатываются.

### V14 — дополнительный дефект в горловине, замеченный на крупном рендере
После исправления окраски на парадном ракурсе стали хорошо видны старые концы `V05_center_fly` и `V05_parade_fly_edge`: они доходили до z≈60, заходили внутрь V-выреза и выглядели лишними стержнями у горла. Одна перекраска не решает это. Выполнена дополнительная геометрическая правка **только этих накладных линий застёжки**: bisect на z58.20, выше не продолжаются, торцы закрыты; UV и интерполированные веса обработаны, максимум 3 веса. На FG parade: 486→456 vertices у каждой линии, нет нулевых треугольников; повторный крупный рендер просмотрен — горловина чистая. Основная геометрия туники/воротника по-прежнему не менялась; говорить «все меши неизменны» нельзя, застёжка — явное исключение.

Реконструкция V14 требует двух шагов: `fix_tunic_v14.py` (от V13, покраска/удаление ложных карманов), **затем** `trim_closure_v14.py` (укоротить/закрыть верх застёжки и перерендерить целевые виды), затем `audit_tunic_v14.py` и `package_v14.py`. Предварительные картинки до второго шага не являются окончательным видом горловины. `internal_collar_before_closure_fix.png` — внутренний контроль обнаруженного дефекта, не актуальный результат.

Техническое замечание аудита V14: первый post-trim checker ошибочно сравнил массив material_index застёжки целиком после намеренного изменения числа её полигонов и выдал `unexpected_material_changes`. Материал сам не менялся. Для этих двух явно редактируемых объектов проверка исправлена на совпадение имён material slots и используемых индексов; для всех остальных мешей остаётся полный массив. Негативный лог сохранён как `audit_checker_material_count_failure.log`. Окончательное подтверждение — только повторный `audit_final.log` с маркером `V14_SAVED_AUDIT_COMPLETE` и восемью pass в `audit.json`, не ранний аудит до обрезки.

### V14 — окончательный локальный результат
Оба этапа моделирования завершены (`V14_PIPELINE_COMPLETE` и `V14_ALL_CLOSURES_COMPLETE`). Финальный сохранённый QA повторно открыл все восемь master, маркер `V14_SAVED_AUDIT_COMPLETE`, восемь `pass: true`. Скелет/rest, геометрия/UV/веса выбранных видимых мешей и всех деталей фуражки сохранены; исключение — намеренно укороченная накладная застёжка. Материалы всех остальных объектов неизменны. Манжеты сохранены, 136 rank-объектов на вариант. У кителя/обрезанных линий нет невзвешенных вершин, более трёх весов или плохой нормализации; у изменённых линий нет нулевых треугольников, UV есть, торцы закрыты. Скрытая reference-геометрия проверялась инвентарём/количествами/слотами, не полным хешированием; статический QA не означает деформационную/runtime-приёмку.

Во всех восьми копиях убраны 8 накладных объектов ложных карманов = 1200 vertices / 2304 tri на вариант, без добавления новых карманов. 163 material indices воротника/внутренней горловины/соседней ткани изменены; основная геометрия кителя не менялась. У office укорочена 1 линия застёжки, у parade — 2. Положительно оценённая фуражка V13 сохранена без изменений геометрии, UV, весов и материалов; правка низа брюк V13 также сохранена.

Проверены повторные сравнительные листы переда и воротника всех восьми вариантов после обрезки застёжки; крупные FG/ORPO/SEC и задний воротник FG. Подготовлены 20 актуальных PNG + 1 контрольный V13 «до» (всего 21 изображение в автономной статической `design/v14/gallery.html`), архив `v14_masters.zip` с 8 Blender-копиями и QA. Внутренний `internal_collar_before_closure_fix.png` содержит старый обнаруженный дефект и не включён в актуальную галерею. V14 готова к оценке автора как визуальная итерация, не принята им заранее. Source-кандидаты всё ещё V11, нового V14 экспорта/MDL нет. GitHub-публикацию подтверждать новым receipt после push.


### V14 GitHub sync — verified uploaded assets
User authorized replacement SSH deploykey. All current project changes through V14 uploaded incrementally, preserving prior history. Asset commit `57ee0b8878c9dc064abdc300cd9ff26d2620f824`; 69 new/changed files copied, 1030 current unique LFS objects confirmed remotely downloadable, 33 new unique objects. Full inventory hashes checked against Git blobs/LFS pointers; local Git fsck, canonical LFS pointers and new LFS payload SHA256 checks passed. Unchanged source hashes reused from verified inventory after size/mtime comparison. Final receipt commit follows this asset commit; exact final SHA is in local `backup/V14_SYNC_STATUS.json` and user reply. See `backup/V14_SYNC_VERIFICATION.json`. Full remote payload redownload not performed. No game/runtime acceptance implied. Private deploykey remains temporary under /tmp and is NOT backed up.

## V15 — ромб, новые человеческие лица и ручная компиляция
Автор подтвердил посадку/наклон ромба на фуражке: «нормально лежит, всё ок». **Не менять принятую переднюю поверхность/положение/наклон**. Добавить толщину и конструктивную заднюю опору до ткани, чтобы был видимый/реальный контакт с фуражкой; применить ко всем моделям с этим ромбом, включая новые male-варианты. Приложен `uploads/image-6.png`. Принятый V13 силуэт/жгут и V14 воротник/отсутствие ложных карманов сохранить.

Начать настоящие рендеры male07/male09 и других доступных male, не выдавать переименованный male04 за новое лицо. Для male09 учесть ранее найденное отличие bind кистей; male06 заблокирован несоответствием identity. В начале — новые лица/проверки, а не фиктивное размножение всех готовых моделей.

Автор просит затем собрать **все действительно готовые** человеческие/киборг модели с парадной/боевой и прочей формой в дерево SMD/QC и текстур/VMT/VTF с точным совпадением путей, для ручной компиляции на его компьютере. Цель — после компиляции перенести companion-файлы моделей и готовые materials в указанные runtime-папки. Разделять ready-to-compile / диагностические кандидаты / незавершённые исходники; не объявлять один статический idle полноценными анимациями или отсутствие VTA/physics готовой моделью. Существующие V11 QC/SMD устарели относительно V14 и будущей V15; не подменять ими новые результаты. Нужен явный комплект/индекс статусов для людей/киборгов/ролей, а не 25 фиктивных моделей из спецификаций.

### V15 — выполнено моделирование ромба и первые новые лица
В новых master `design/v15/male04_<department>_<role>.blend` (8) и `male07_fg_parade.blend` / `male09_fg_parade.blend` (2) **передние четыре вершины обеих деталей ромба совпадают с принятым V14 в точности**. Утолщены только задние вершины: серебристый корпус в направлении Y на 0.2475518 Source units, эмаль на 0.065. Это заполняет прежний реальный зазор 0.0700…0.22255; задняя часть имеет минимум 0.025 пересечения с поддерживающей тканью по 169 пробам в площади ромба. Новых вершин не добавлено, жёсткость/веса/UV сохранены. Крупный профиль и фронт просмотрены — цельная толщина до ткани, не подвешенная плоская пластинка. Избыточные исторические ромбы на старых архивных версиях не переписывались; правка действует на все **актуальные варианты с этим ромбом**. На поле/киборгах без фуражки/ромба он не добавлялся искусственно.

Новые головы — реальные `07_male_07` и `09_male_09` из авторского `output/Groenner_SMD_workbench.blend`, исходные пути `decompiled/male07_dec/male_07.smd` и `decompiled/male09_dec/male_09.smd`. Не переименование male04. Выполнен явный per-vertex weighted native-bind → common garment-bind перевод через матрицы исходных/целевых костей. Максимальное смещение головы: male07 ≈0.0000385, male09 ≈0.034135 Source units. У male09 отличаются не только кисти, но и некоторые torso/neck bind; это учтено конверсией, не объявлять весь bind идентичным. Используется общий риг/тело/перчатки формы male04; **нативные male09 кисти/риг не подставлялись**. Это общая одежда с настоящими разными головами, а не весь оригинальный male09 костюм/анимационный комплект. Процедурные preview-глаза перецентрированы после bind-конверсии, face UV и оригинальные карты сохранены. Это по-прежнему не Source eyeball tracking и не интеграция VTA.

Сделаны и просмотрены настоящие верхние и ростовые рендеры male07/male09 FG parade; заметно разные лица, проверены видимая посадка фуражки/воротника/шеи. Новые лица пока только в этой форме, не все ведомства/роли. Остальные male05/08 в очереди; male06 identity по-прежнему заблокирован.

### V15 — сборка дерева ручной компиляции (в процессе)
Новая отдельная папка `compile/v15/`, не перезапись старого `source/` V11. План текущего фактического инвентаря: 8 male04 office/parade V15 + 2 новых лица FG parade + 1 male04 ARMY field V04 + 2 core cyborg field V01/parade V05 = **13 существующих диагностических наборов**, не 25 готовых production-моделей. Экспорт выполняется заново настоящим Blender Source Tools; источники полевой/киборговой формы указаны явно, они не переименованы в новые художественные версии. В них ромба нет.

Пути: `modelsrc/<humans|cyborgs>/.../{mesh,anim,uniform_diagnostic.qc}`, редактируемые `materialsrc`, runtime `addon/materials/models/groennerland/...`, индекс/CSV точных `$modelname/$cdmaterials`. QC имеют только reference sequence; face/VTA/tracking/locomotion/PHY/final bake/LOD не завершены. Полевая броня/снаряжение в первом диагностическом экспорте объединены для fit-check, не финальные отдельные bodygroups; это явный blocker. У office/parade сохраняются 17 независимых парных rank bodygroups. Экспортное геометрическое плетение decimate — только диагностический, не финальный bake. ВТФ планируется полная mip-цепочка, не старые single-mip V11. Native helpers `compile_all.py` и `collect_compiled.py` не запускают выдуманный compiler здесь; пользователь указывает настоящий studiomdl/game. Сборщик проверяет реальные MDL/VVD/VTX build checksums и при наличии PHY, не создаёт фиктивных бинарников. Текущий статус экспортов/проверки/архива подтверждать только логами и `index.json` после завершения.

### V15 — блокировка полевого киборга на реальном экспорте
11 человеческих наборов экспортированы. Первая попытка cyborg field V01 **корректно остановилась** на невзвешенной детали `cyborg_split_abdominal_-1`; наличие исходного weighted suit не означало, что все старые V01 добавленные панели имели риг. Полный лог сохранён, не выдавать эту попытку за успешный export. Выполняется отдельная V15-копия: только отсутствующие/плохие веса новых панелей переносятся barycentric с ближайших треугольников исходного weighted suit, нормализуются до max3, добавляется Armature modifier к исходному NPCMedium rig. Геометрия/материалы сохраняются, V01 не переписывается. Это исправление привязки в rest, **не проверка деформации/контакта в движении**. После сохранения и проверочного рендера — повторный экспорт, не фиктивная готовность.

Уточнение хранения ошибок V15: retry использует тот же per-variant Blender log и заменяет его новым запуском. Поэтому полный первоначальный Blender traceback cyborg field в отдельном `.log` после retry не сохраняется; родительский `EXPORT_RUN.log` и `reports/V15_CYBORG_EXPORT_INITIAL_FAILURE.md` сохраняют факт/наблюдённую строку ошибки и происхождение. Не выдавать excerpt за полный оригинальный лог.

### V15 — фактическое завершение Source-экспортов и статической сборки
- Исправление `design/v15/cyborg_core_field.blend` выполнено: 86 вершин в 10 деталях; 0 оставшихся отсутствующих/плохих весов. Геометрия/материалы не изменены, V01 сохранён. Проверочный настоящий Blender-рендер `cyborg_core_field_full.png` просмотрен. Это не проверка движения; nearest-suit transfer требует артикуляционной проверки, максимальные дистанции в QA.
- Успешно экспортированы все **13 реальных** наборов: 10 актуальных human office/parade (8 male04 + male07/09 FG parade), human ARMY field на V04, cyborg core field/parade. Не 25 ведомственных моделей и не 13 законченных runtime-моделей.
- Первая полная валидация выявила 48 zero-area треугольников cyborg field и 32 human field, а у human field — 108001 split-vertex upper bound в едином body. Сохранено `reports/V15_FIRST_VALIDATION.{json,log}`. Экспортные нулевые площади удаляются без изменения master. Повторный экспорт field защитил исходное тело (`6516` треугольников), упростил только аксессуары в экспортной копии (ratio ~0.3578366), разделил belt/gear/helmet/knee/vest в отдельные weighted SMD/bodygroups общего скелета. Это первичная name-based классификация, не финальный разбор и не приёмка посадки. Ранний пробный split ошибочно классифицировал `wehrmachtbody` в gear; до итоговой сборки правило исправлено, полевая копия переэкспортирована с защищённым телом. Master не перезаписан ни в одной попытке.
- Итоговая статическая проверка `compile/v15/VALIDATION_RUN.log`: **13/13 pass** путей, скелета, весов, материалов, per-SMD review budgets. Human field aggregate 28920 triangles / 43264 split-vertex upper bound. Офисные/парадные all-rank totals всё ещё имеют aggregate triangle warnings; это не универсальный hard cap движка. В FG остаются 128 UV-degenerate rim triangles; финальные UV/bake/LOD не завершены.
- Реальные PNG/VMT/VTF с полной mip-цепочкой, пути в `paths.csv`/`index.json`, native `compile_all.py`/`collect_compiled.py`, архив `compile/v15/manual_sources_v15.zip`. **Только диагностическая ручная компиляция**. В QC reference-idle, не весь NPC/анимационный набор. 17 независимых парных rank bodygroups сохранены office/parade; полевому пока не перенесены. Физика/face/VTA/движущиеся глаза/движения/финальный bake/LOD/runtime остаются незавершёнными. Новых MDL/VVD/VTX/PHY нет.
- Повторный SMD import/SourceIO VTF decode запущен отдельно; его успешность фиксировать только по `ROUNDTRIP.json` и финальному маркеру, не по самому факту запуска.

### V15 — повторный импорт проверен
`compile/v15/ROUNDTRIP_RUN.log` завершён маркером `V15_SMD_ROUNDTRIP_COMPLETE`: **13/13 наборов pass**, импорт body + rank16 (где есть), а у field дополнительно все пять gear-category SMD. **72 реальные VTF** декодированы независимым SourceIO. Геометрическое расхождение экспортированных/реимпортированных позиций 0, плохих весов 0. Это проверка SMD roundtrip и декодирования текстур, **не compiled MDL/игровая проверка**. Фактические результаты `compile/v15/ROUNDTRIP.json` и `smd_roundtrip.json` возле QC.

### V15 — существенная корректировка экспортных преобразований (после первого roundtrip)
Контрольный рендер reimported human field выявил детали у начала координат. Ранний `13/13 SMD roundtrip` означал только SMD→Blender совпадение с самим SMD, **не совпадение с master**, и не выявил эту проблему. Предыдущий архив до этой правки НЕ считать итоговым. Blender Source Tools вычитает location top-parent; у отдельно созданных unparented аксессуаров это оказывалась собственная location, из-за чего часть крепежа съезжала к 0. Исходные Blender masters сохраняют правильную посадку.
Исправление в export-only сцене: все weighted mesh parent к общему rig с сохранением matrix_world и Armature modifier. Добавлены двусторонние nearest-coordinate проверки каждого SMD относительно соответствующей evaluated Blender-геометрии после диагностической редукции. Это контроль transform, а не подмена проверки рендером. Нужно переэкспортировать все 13 и заново выполнить валидацию/roundtrip/архивирование; готовность фиксировать только после этого. Ошибочный контрольный рендер сохранён как `male04_army_field_smd_before_transform_fix.png`, не как итоговый вид.

### V15 — все экспортные трансформации исправлены и сверены
Все **13** наборов повторно экспортированы с общей rig-parent и сохранением world transforms. **188 SMD** проверены в обе стороны против evaluated export-сцены: максимальное координатное расхождение **0.0000095367431640625 Source units** (<1e-4). `export_scene_coordinate_checks` сохранены для каждого набора. Полевая human SMD-сборка повторно отрендерена и просмотрена: прежний прямоугольник у ног исчез, терминал/крепления вернулись на броню, детали наколенников и ремешки на месте. Это контроль static export placement, не анимации.
Итоговый human field: **28920 triangles / 53048 split-vertex upper bound**. Ранее записанные 43264 относились к экспорту с потерянными offset и **устарели**. Все13 static_inputs_pass=true после исправления. 48 zero-area cyborgfield граней удалены из экспортного SMD; остались4 UV-degenerate cyborgfield triangles и128 FG rim UV degenerates, финальный bake/UV-review pending. Офисные/парадные aggregate all-state warnings сохраняются. Повторный corrected SMD roundtrip и финальный архив запускаются только после этой правки, старые результаты не выдавать за новые.

### V15 — итоговый пакет после исправления offset подтверждён
Повторный corrected-run завершён: `V15_SMD_ROUNDTRIP_COMPLETE`, 13/13 pass, 72 VTF decoded, max SMD→import distance0 / badweights0. `V15_FINAL_PACKAGE_VERIFIED 580`, ZIP testzip пройден; внутри13 QC/72VTF, index/status, SMD/anim, PNG, native helpers, README, QA_HISTORY и actual roundtrip receipts. Архив около97MiB `compile/v15/manual_sources_v15.zip`. `reports/V15_FINAL_SUMMARY.json` содержит размер/hash и сводку фактических проверок.
`design/v15/gallery.html` — статическая автономная галерея9актуальных фигур: утолщённый ромб, настоящиеmale07/09, cyborgfield и исправленный humanfield SMD. Full-size PNG рядом, before_transform_fix — намеренно устаревшее свидетельство ошибки, не текущий вид.10 humanmasters+cyborgfieldcopy сохранены отдельно, старые версии не перезаписаны. `toolchain/NEXT_AGENT.md` обновлён. Новых скомпилированных игровых файлов нет, все13 — ручные диагностические candidates, production_ready пуст. Дальше — matching compiler на машине пользователя, motion/contact, VTA/eyes/activities, bake/LOD/physics и runtime/авторская приёмка.


### V15 GitHub sync — verified uploaded assets
User authorized replacement SSH deploykey. All current project changes through V15 uploaded incrementally, preserving prior history. Asset commit `64288fe7c3ef21ca0ac84a89e7b6962e2384d2b8`; 654 new/changed files copied, 1093 current unique LFS objects confirmed remotely downloadable, 63 new unique objects. Full inventory hashes checked against Git blobs/LFS pointers; local Git fsck, canonical LFS pointers and new LFS payload SHA256 checks passed. Unchanged source hashes reused from verified inventory after size/mtime comparison. Final receipt commit follows this asset commit; exact final SHA is in local `backup/V15_SYNC_STATUS.json` and user reply. See `backup/V15_SYNC_VERIFICATION.json`. Full remote payload redownload not performed. No game/runtime acceptance implied. Private deploykey remains temporary under /tmp and is NOT backed up.

## V16 — поправка автора к неполной сборке и новая работа по киборгу
Автор отклонил V15 выдачу как неполную для задачи: не все SMD/VTA/анимации/physics были вложены, в модельных папках лишние диагностические файлы. Требует **для каждой модели QC, все её SMD/VTA/анимации/физическую модель рядом в одной папке**, без мусора; исходные библиотеки/архивы/логи отдельно. Нужно самому прописать зависимости, не заставлять автора угадывать/повторно загружать файлы. Требование относится ко всем моделям, не только одному примеру.
Киборг: сначала закончить раскраску, боевые камуфляжи, парадный вид и осмысленное киберпанковое оборудование — батареи, радиостанции, датчики, переносные терминалы и прочее с реальными креплениями. Текущая работа V16 — отдельные новые копии, не перезапись прежних.

### Drive — фактическая сверка и ограничение
Подключённый Google Drive просмотрен. 6 прежних исходных архивов и 5 Blender workbench **полностью совпали с текущими Drive файлами по размеру и MD5**, скачивать дубликаты не потребовалось. Дополнительно скачаны Military police.7z, Lobsta Berets.zip, Police Baton.7z/.zip, PAC3_KGB_ANAL_CMB_MP.zip, 36t1_body.tga, mp armband.txt, nagrudnii zheton.txt; GROENNERLAND2036 экспортирован в DOCX. Личная музыка/установщики/посторонние документы на Drive не примешиваются и не публикуются.
**Не получены** KGB_Groenner.zip (204402039B), GroennerlandPart1.7z (162097324B), Male09FG.zip (120986593B). Их ID/MD5/ссылки записаны в `sources/v16/DRIVE_SOURCES.json`. Arena download_file фактически отказал KGB с `file_transfer_failed`: лимит100MiB; приватные webContentLink открывают Sign-in. Нельзя выдавать эту библиотеку за абсолютно все файлы Drive. Не менять разрешения/не публиковать Drive-файлы ради обхода доступа без явного запроса. Не создавать пустышки вместо недостающих архивов.
Библиотека отдельно `sources/v16/`: 20 сверенных/экспортированных project-source файлов, все16 оригинальных QC-наборов (6officers,4ARMY,4ORPO,1CWTC,1Groenner) уплощены с их SMD/VTA/animations/physics и исправленными относительными ссылками. Нативные исходники сохраняют исходные материалы/имена; это не канон новой формы. male06 по-прежнему identity-blocked (внутриmale07). Отдельный source_library_v16.zip, без смешивания с текущими модельными QC.
Освобождены только устаревшие временные staging-кэши v08/v09/старый github-stage и apt/pip caches; настоящие исходники/версии/инструментальные архивы и verified current staging сохранены.

### V16 — фактическая модельная работа, ещё до финальной проверки
- 11 human-наборов собраны в `compile/v16/modelsrc/`: каждый `model.qc` и все локальные `.smd/.vta` рядом. Отчёты только `reports/v16/`. Отдельная полноценная нативная head.smd вместо головы внутри body. Нативные VTA пересчитаны тем же weighted bind→common rig, с нормалями, и подключены QC. Нейтральные VTA reference vertices сопоставлены с текущей head.smd; оригинальный VTA default включал всю исходную модель со всеми bodygroups — отсечены **только reference vertices вне головы**, все animated indices обязаны попадать в голову, иначе скрипт падает. Получены 33frames уmale04/09,31frame уmale07 (как в его оригинале). Это не фиктивная пустая VTA. Native EyeRefract материалы/текстуры и QC eyeballs возвращены, пути переписаны; runtime eye/flex ещё не проверен.
- В V04 humanfield была прежде упрощённая голова: для VTA восстановлена полная оригинальнаяmale04 head topology в новой сборке; maxdistance к прежней упрощённой голове0.457755units, не выдавать это за точное сохранение старой головы. Остальныеmale04/07/09 headpositions совпали с V15 export в пределах0.000057units. Исходный Blenderfield не перезаписан.
- Физика людей: реальная исходная male04 collisionmesh280tri на общем garment-rig, constraints из родногоQC. Local ragdoll.smd и reference рядом. Добавлены4 штатных Valve `$includemodel` для движений; исходные кастомныеm_anm/m_shd/m_gst/m_pst не объявлены имеющимися. Внешние игровые include-модели должен разрешать настоящий установленный game/compiler, это не спрятанные недостающие SMD.
- 4 новых Blenderкиборга: woodland/urban/winter/parade, реальные UVcamotiles и терминальные texturemaps, отдельные материалы cloth/rubber/armor/metal. Батарейные кассеты на доках с фиксаторами, резервный блок, радио с антенной, docked переносной терминал, служебный дисплей, двухканальный оптический датчик. Парадная версия без полевого обвеса: графит/светлая керамика/сдержанная металлическая и голубая отделка, не выдуманные награды. 6 настоящих front/back PNG; woodlandfront/back, winterfront и paradefront просмотрены. Монтажные поверхности взяты реальными BVH-ray intersections; motion/cables ещё не приняты.
- Киборг экспортирован в4набора с отдельными gear-bodygroups на общем75boneNPCMediumrig, bidirectional scene→SMD coordinate checks сохранены. Копирование unloaded Blender image черезImage.copy не сохранило camo buffer — исправлено прямым Image.save с реальной загрузкой изображения, повторные4экспорта завершены. Physicsнативный726tri, ragdolllocal. У нативного cyborgQC нетVTA/flex — пустышка не создаётся. ПолнаяNPCлокомоция длякиборга ещё не реализована/не ретаргетирована.
- Первый static checker нашёл несовпадение **порядка** boneIDs в нативной ragdollanimation и BST-export; анимации переиндексированы по именам в общий rig без выдумывания новых движений. Дополнительно нормализовано округление весов SourceSMD (268badcorner наcyborgbody после6decimalrounding). Финальную проверку подтверждать только новым `V16_ALL_LOCAL_INPUTS_VALIDATED`, не ранними отрицательными логами.


### V16 final local-input packaging and independent import check (2026-12-14)
- `reports/V16_ROUNDTRIP_RUN.log` completed with `V16_SMD_VTA_VTF_CHECK_COMPLETE 15 115 31`. All 15 sets independently reimported through Blender Source Tools (body/head/parts/physics, representative rank16), no positional deviations or bad weights in tested imported meshes. All 11 human VTA were imported, every neutral reference directly matched and every frame applied including coincident seam vertices; maximum direct reference distance 0. All VTFs decoded:115 files,31 unique byte payloads. This is not Source compiler/runtime validation.
- Armyfield BST shrinkwrap importer leaves three unmatched-reference warning vertices despite exact actual coordinate matches. Warning retained in `reports/v16/roundtrip.json` and `vta_unmatched_debug.json`; direct KDTree matching verified every reference and no seam delta conflicts. Do not advertise a warning-free native BST import.
- `compile/v16/clean_sources_v16.zip` contains all 15 clean QC folders (293 QC/SMD/VTA inputs), runtime material tree, editable texture extractions, index/paths, README and native compilation/collection helpers. No reports/Blender/logs/Python inside individual modelsrc directories. ZIP independently testzip-passed; source-library ZIP testzip-passed,472 entries.
- Clean ZIP bytes 94463637 SHA256 `be0b474f08ec46a1e284c46aa68b0743d3b06bcac446e114a86d4f7a3856fff3`. Full external manifest: compile/v16/manifest.json. QA summary: reports/v16/FINAL_SUMMARY.json.
- New `design/v16/gallery.html` embeds actual cyborg renders (no network required) and explicit source/runtime/Drive limitations. New cyborg masters cleaned of unused datablocks and used textures packed; existing accepted cap/braid/collar human masters not overwritten. New human full-head neck fitting and dynamic face/eyes/physgun/gameplay visual acceptance remain pending.
- **Not complete project/runtime acceptance:** compiler absent, no new MDL/VVD/VTX/PHY compiled; cyborg locomotion unfinished; external human base-game includes required; attachment motion/neck/eyes/flex/physics/bake/LOD/game checks outstanding. Facial data/physics are now real local inputs, not merely promises.
- Source library contains20 project files and16 originalQCsets; three large private archives remain blocked by100MiB connector limit, explicitly listed in sources/v16/DRIVE_SOURCES.json. Do not say all Drive originals acquired. Source library ZIP integrity passed, originals retained separately rather than cluttering current model folders.
- Current backup script `scripts/sync_github_v16.py` includes new `sources/` scope. Consult V16_SYNC_STATUS/VERIFICATION after running; no V16 upload implied merely by this entry.


### V16 GitHub sync — verified uploaded assets
User authorized replacement SSH deploykey. All current project changes through V16 uploaded incrementally, preserving prior history. Asset commit `7531f5084da3157143df320b63631c05fde2a713`; 1217 new/changed files copied, 1158 current unique LFS objects confirmed remotely downloadable, 65 new unique objects. Full inventory hashes checked against Git blobs/LFS pointers; local Git fsck, canonical LFS pointers and new LFS payload SHA256 checks passed. Unchanged source hashes reused from verified inventory after size/mtime comparison. Final receipt commit follows this asset commit; exact final SHA is in local `backup/V16_SYNC_STATUS.json` and user reply. See `backup/V16_SYNC_VERIFICATION.json`. Full remote payload redownload not performed. No game/runtime acceptance implied. Private deploykey remains temporary under /tmp and is NOT backed up.


### V17/V18 new user corrections and ongoing work
User points out cyborg pouch/module attachment, angles/rotations and rear-kit placement are still wrong; static contact assertions are insufficient. Requests all human parade/office/field lower-body options: plain/officer stripe/general double lampas based on original Groenner, with shoes, tucked jackboots, tucked combat boots; correct bind/weights and motion fit. Then explicitly rejects parade cyborg without helmet/equipment, requests cyberpunk helmet mounting design, independently switchable goggles bodygroup, coherent rear support/placement and real wiring; supplies Wolfenstein Group80 soldier reference. Reference is visual construction/finish direction, not a request to copy insignia.
- `scripts/inspect_v17.py` / design/v17/inspection.json inventories original lampas, feet, human/cyborg rigs and inherited integrated pouches.
- `scripts/fit_cyborg_v17.py` finished four new V17 masters/renders, marker V17_ALL_CYBORG_MOUNTS_COMPLETE in reports/V17_CYBORG_FIT_RUN.log. First trial caught side ray hitting arm and service modules buried under outer shell; revised support BVH limits torso rays to abs(x)<12 and includes actual outer plates. Latest completed run uses revised support. Not game/motion collision-accepted.
- `scripts/build_lowerbody_v17.py` first trial made nine options in design/v17/human_lowerbody_library.blend + lower_*.png and lowerbody_qa.json. **First trial is NOT accepted:** general stripes visibly intersect cloth, boot shaft has poor ankle join. Script revised with original-ribbon subdivision/projection and actual cut-foot contour extrusion/weight matching; **that revised script has NOT been run yet.** No all-human propagation, QC bodygroups or V17 source package exists. Do not call first-pass renders finished.
- `scripts/build_parade_helmet_v18.py` now implements focused parade redesign from V17: matching native helmet, rails/hinges, separate goggles group, black enamel/silver finish, conformal rear-pack saddles, retained batteries/radio with connectors, short interconnects and flexible weighted neck service loop. Started Blender with process-f206006c; inspect reports/V18_PARADE_RUN.log and completion markers, not exit code alone. Build/render outcome not known at this memory entry. No Source export or V18 backup yet.
- Preserve accepted human V13/V14/V15 cap/diamond/collar constraints. V16 sources/archives and verified GitHub main remain prior release, NOT current V17/V18 changes.


### V18 focused parade revision — built, exported and locally verified
- `design/v18/cyborg_parade.blend`: real new black-enamel parade master, matching CWTC helmet returned, side rails/hinges/front dovetail and mounted side sensor, rear helmet radio/antenna, larger separate goggles, dress belt/buckle, retained chest terminal moved out to actual outer casing with new conformal saddle. Original masters untouched.
- Rear equipment: two retained battery cassettes and radio on fitted closed saddles/docks against the actual rear service cover. Latches outward, sockets upward, short clipped power leads. All rigid torso parts use same Spine2 bone as panel.
- **Rejected initial neck tether:** first height-weighted head/torso cable stretched to2.4x on diagnostic rotations. Retained diagnostic `design/v18/parade_qa_rejected_neck_tether.json` / V18_PARADE_FIRST_TETHER.log. Removed from delivered master. Accepted architecture for this revision: independent helmet local supply/transceiver to head rail bus, all Head; torso batteries/radio all Spine2. Radio link between circuits, no cable spanning mobile neck. Real clipped head cable and battery-radio leads remain. No invented gameplay electronics.
- Accurate WORLD-axis tests now in `design/v18/parade_qa.json`: head yaw30deg (worldZ), pitch20deg(worldX), torso yaw10deg(worldZ), rest. Maximum cable edge-length deviation0.015984%; no collision test claimed. Earlier model-local Euler diagnostic samples kept under model_local_rotation_checks; these must not be described as true world yaw. `parade_head_turned.png` was rerendered with actual worldZ30deg using rest-bone basis conversion, not naive localZ.
- Four general/detail renders + rear close-up + goggles-off + head-yaw render complete; `design/v18/gallery.html` embeds them and toggles real screenshot states. Source glass appearance still approximates Blender; optical lens tessellation/smoothness and existing coarse cloth topology remain review items, not accepted final polish.
- `scripts/export_parade_v18.py`, assemble_parade_v18.py, validate_parade_v18.py, roundtrip_parade_v18.py completed. `compile/v18/modelsrc/cyborgs/core/parade/` contains exactly7local inputs: model.qc, body.smd, part_helmet.smd, part_goggles.smd, idle.smd, ragdoll.smd, physics.smd. QC has fixed `$body "helmet"` and actual separate `$bodygroup "goggles"`:0equipped,1off. No unmounted goggles/helmet-off combination. Runtime path groennerland/v18/cyborgs/core/parade.mdl; materials under models/groennerland/v18/.
- Source Tools scene/export coordinate checks, local dependency/material/weight checks, independent import of all three mesh SMD + physics passed. V18_SMD_VTA_VTF_CHECK_COMPLETE1/5/4 (five VTF,4unique). Lens remains separate translucent material with env_cubemap rather than opaque palette; no fake VTA for rigid native cyborg head.
- **Focused package only, one model:** compile/v18/parade_revision_v18.zip 13067623bytes SHA256`c1d2c5b4a0c5035a5f19ca6aba4bf78cb9bc6ad7e19d14d9e1784e018ca1f191`, CRC test passed. Includes clean source tree, all materials/editablePNGs, master,7realrenders,gallery,README and QA outside model folder. scripts/package_parade_v18.py and reports/v18/FINAL_SUMMARY.json. Not a new complete release of all15models.
- No matching studiomdl/game run, no new MDL binaries, full NPC locomotion unfinished; collision, all-animation fit, author acceptance remain outstanding. No V17/V18 GitHub backup yet; last verified main stays9294336515174ae83946d2ba9abc83a1fa2763e3(V16).
- Human lower-body revised generator remains NOT RUN after initial defects; no propagation to11human masters/QCs. V17 field-pouch revisions are not final accepted. Continue these tasks rather than treating parade package as completing all user requests.

## User game-tested rejection / mandatory corrections (latest)
- User compiled human field and FG officer parade. Screenshots uploads/20261215084634_1.jpg,20261215084639_1.jpg,20261215084712_1.jpg,20261215085257_1.jpg,20261215085300_1.jpg,20261215085304_1.jpg and cropped screenshots 085753/085756/085800 show actual Source result. Field plate does not sit properly; front/rear shoulder connecting straps too long/rigid, equipment/holster/belt/pouches visibly floating or intersecting. Must repair real mesh/binds, not QC alone.
- General shoulder boards especially rejected in game: ugly fragmented/angular braiding despite Blender appearance. Actual export/Source geometry/normals/materials need investigation. User wants ONE mutually exclusive rank/shoulder-board bodygroup, not many independently toggleable ranks.
- All models need maximum interaction: removable cap and belt; gloves removable with actual bare-hand geometry, not invisible hands. Preserve meaningful combinations, complete skins/bodygroups/weights/flexes/physics/animations appropriate to model role.
- Audit EVERY old/new QC against Valve authoritative docs before shipping; current minimal reference+ragdoll cyborg QC is NOT a full NPC animation setup. Do not call diagnostic packs complete playable NPCs. Source compilation and runtime tests outstanding.
- Unique descriptive model AND material namespaces for FG/sec/other departments, head/variant where necessary. User reports FG rendered black apparently due shared model/material references. Must audit collisions and texture binding, not assume cause proven.
- Latest helmet feedback uploads/image-7.png: overall looks better but goggles incorrectly positioned/bent. V18 face-ray sampled lens/frame construction rejected; replace with rigid regular optical shapes; recheck other kit. Keep V18 original unchanged as history.
- Prior assistant promise to write memory was interrupted before tools ran; this entry is actual persisted capture. No audit/fix implied completed by this note.

### More user game screenshots — winter cyborg rejected
User uploads 20261215090411_1.jpg,090414,090439,090441,090445: floating front plate/other front and hip modules, almost black clothing/kit, unfinished black top-of-head with jagged boundary when helmet removed, white/empty-looking eyes and internal geometry, optics floating/poorly aligned, overly broad camouflage material assignment (distinguish metal face mask from human skin), investigate normals/UVs/binds/materials and valid helmet/sensor combinations. See reports/v19/USER_GAME_DEFECTS.md (actual persisted report).
Verified namespace inventory across15 V16QCs:15unique modelname +15unique cdmaterials, so do NOT blindly assert V16 FG/sec QC output collision as proven. User may compile older/different set; installed files/material search still need tracing.
V16 winter body palette24711triangles UVv .018253–.044241; actual palettePNG colored cells appear top; standard bottom-origin UV sampling lands on black. Strong atlas vertical-addressing suspicion requiring actual Source/VTF mapping verification, not blindly flipping/releasing. Export uses simplified palette + phong0, not original full shader.
Current background V19optics build v19-38e9ef4c (PID30096), scripts/fix_goggles_v19.py, reports/V19_GOGGLES_RUN.log. Loaded V18 master, replaced old face-projected11object goggles with matched rigid planar64-point lenses/frame/gasket + attached temple endpoints; saved design/v19/cyborg_parade.blend and goggles_qa.json; render completion NOT YET verified. User interrupted wait. Do not call it delivered or accepted. Original V18 preserved. No V19Source export or archive produced. Prior screenshot audits and human repairs remain unresolved.

### V20 material investigation correction (supersedes earlier atlas-flip suspicion)
Actual original exporter PNG at design/v16/export_work/materialsrc/cyborgs/core/winter/palette.png has colored cells at BOTTOM as expected; VTF raw high-mip rows match it. compile/v16/texture_sources PNG was a vertically flipped extraction preview caused by feeding top-down SourceIO rows directly into Blender pixels. Do NOT flip actual game textures to fix that false lead.
Confirmed flat-color conversion error: original linear .024 material becomes PNG6/255 instead of sRGB~43/255. Explicit sRGB conversion implemented in scripts/stage_material_repair_v20.py; isolated staging/v20 contains15candidate sets with unique model paths/material paths AND unique material leaf names, all15passed raw VTFbytes/atlas-cell sampling; reports/v20/materials_and_namespace_tests.json. Rank choices consolidated as single rankbodygroup (17states+blank) in staging humans. Geometry remains old in staging; NOT RELEASED/NOTCOMPLETE.


## V20/V21 repair work after user compiled-game criticism — ACTUAL current state
User requests all repairs, explicitly trousers/shoes/jackboots/combatboots/plain/officer/general trim, and tests before presentation. No new archive or gallery delivered. Do NOT present work as fully done.

### Results completed in this turn
- `scripts/stage_material_repair_v20.py`: isolated `staging/v20/`15 source candidates, explicit linear→sRGB flat palettes, unique per-variant model paths/material dirs AND leaf material names; all actual native head/eye materials/dependencies retained, QC eyeball material arguments renamed consistently. Raw original VTFs copied for genuine head/skin textures, not preview reconstructions.
- `scripts/split_human_interaction_v20.py`: ten office/parade human exports partitioned from untouched V16 SMD triangles by evaluated source-master mesh surfaces. triangle conservation/zero ambiguous assignment verified. Original trousers removed from fixed body; source cap/belt/current hands separated. Office masters originally had bare hands and no belt; don't invent empty belt functionality. All parade belts and caps now actual groups. `reports/v20/interaction_partition.json`.
- `scripts/add_bare_hands_v20.py`: ten actual glove/bare variants. Bare original `hands_white_nogloves.smd`15728tri + original skin diffuse/normal VTF; missing4weighted ulna/twist aux bones collapsed to existing ancestor with correct ancestor bind-space correction. Gloves genuine original FG parade pair2696tri rebound to targets with isolated proper palette. QC hands0gloves/1bare. Wrist and finger runtime acceptance still pending.
- General ranks regrouped from17independent switches to single `rank`17states+blank. Geometry still old diagnostic-decimated, NOT FIXED. Cap0on/1off, belt0on/1off(where present), lowerbody9states. No script inventing dependency conditions in QC.
- Revised standalone-overlay lower library V20 built but rejected by pose tests: general/officer strips penetrated clothing. `reports/v20/lowerbody_pose_tests.json`. Do not ship it.
- `scripts/build_lowerbody_v21.py`:9lower variants; trim is INTEGRATED garment face regions cut along a side-seam coordinate following real foot/calf/thigh bind joints, sharing vertices/weights with trousers. General arrangement based on Groenner double-wide-bands+central piping; not literal transplanted old geometry. Initial fixed-world-Y cuts made calf wedges, rejected; latest seam-following rendered combat general reviewed and improved.
- Boot cut ankle now genuinely welded to source feet, shaft tapered to allow trousers tucked inside; laces sampled onto shaft not floating straight fixedY lines. `scripts/test_export_lowerbody_v21.py` additionally reweights actual24lace tubes percombat option from shaft surface (NOT rigidcalf), saves LEAN `design/v21/human_lowerbody_tested.blend` (only9options+rig), then tests5poses×9=45. Validates shared trim topology, finite geometry, lace-to-boot distance<.3; actualmax.1389373units. Author poses, not full collision/locomotion.
-9actualBST SMDexports in `staging/v21/lowerbody_test`, bidirectional error≤6.07851e-6unit. `reports/v21/lowerbody_tests.json`,`lace_binding.json`; markerV21_LOWERBODY_TEST_EXPORT_COMPLETE9.
- `scripts/integrate_lowerbody_v21.py`: nine states installed in ALL10humanoffice/parade SOURCE candidates (90states), variant-correct cloth/leather/piping gamma palettes, normalized max3weights and targetbindconversion; real `$bodygroup lowerbody`. `reports/v21/lowerbody_integration.json`. Human FIELD integration still NOTDONE: original one-component coat/pants must be separated without cutting coat tails.
- `scripts/validate_staging_v21.py`: read-only15models localinputs/SMDweights/materialVMTVTF/QCeyeballrefs/bodygroup counts passed, log reports/V21_STAGING_VALIDATION_RUN.log markerV21_STAGING_STATIC_TESTS_PASSED15. Not Source acceptance.
- `scripts/roundtrip_interaction_v21.py`: representativeFGparade33SMDs independently BSTimported, all position errors0,badweights0. reports/v21/fg_parade_independent_import.json; markerV21_FG_PARADE_INDEPENDENT_IMPORT_COMPLETE33. Do not extrapolate all-model animation/flex proof.
- `scripts/audit_qc_contract_v20.py`: read-only15QCs, physics19bones/model, no detected nonmanifold/nonrigid-hull issue in given meshes; 39BLOCKER/review entries remain (not39syntaxerrors). Bone-name check case-insensitive, not falsely flag canonical-case pelvis. NPCcyborgreference+ragdoll still insufficient; humanincludemodel compatiblehierarchy/IK/installedlibs mustverify. Rankbake and fieldbodylower/mounts pending.

### Human field plate repair iterations
`repair_human_field_v20.py`, master `design/v20/male04_army_field.blend`, front/side PNGs, QA `reports/v20/human_field_repair.json`.
1 directwarp first trial failed because hardwarefamilies weren't all included; rejectedQA `human_field_repair_rejected_warp.json`.
2smoothpolynomial trial preservedhardware but measured textile penetration down1.351units; rejectedQA `human_field_repair_rejected_smooth.json`.
3latest combines whole front-family classification, front-height .90aboutz46, subdivided textile/insert, exact oldcarrier→actualcloth support field with smooth fallback.20restsamples gap .122543–.224762units; rest_support_passTRUE. Frontactualrender inspected: supported appearance improved. Latest sideactualrender exists NOT YET OPENED. New shoulderweb follows actual body and copied barycentric surfaceweights. Strapendmotion, upperframe/hardwarecontact, backretrievalhandle, sidecummerbund, belt/coat/holster still require work. NOT exported into staging fieldQC or accepted runtime. No full-motion claim.

### Other outstanding / important
- V19 goggles have regular planar64contours, correct group and coherent bridge/temple endpoints, but sideview showed eye/gasket fit still questionable; NOT ACCEPTED. No V19Source export/pack. V18 preserved.
- No final cyborg winter/head/eyes/helmet/material-mask/plate repair to user gameplay screenshots. V17preserved but notaccepted; don't claim those source stagedV20materialfixes repairgeometry.
- No Source compiler/game in sandbox executed; no MDL output. No fullNPC animations for nativeNPCMediumcyborg. No new GitHub upload; lastverifiedbackupV16.
- No final ranks high-to-low bake: prior aggressive decimation is known cause candidate for ragged braid and must not stayfinal.
- `reports/v21/REPAIR_STATUS.md` is detailed Russian worklog + current limitations + Valve docs inspected ($bodygroup,$texturegroup,$includemodel,$collisionjoints,Flex_animation,SMD/en).
- IMPORTANT REBUILD ORDER: stage_material_repair_v20 resetsQC/body toV16 and DESTROYS later candidate modifications; to rebuild wholechain run stage_material→split_human_interaction→add_bare_hands→integrate_lowerbody→validate→independentimport. Split script alone is not safely idempotent after hand-group replacement; do not rerun partial stages blindly.
- All completed processes exited; no active render required. Disk last~1.4GB free. Only one heavyBlender atonce.


## V22 current — not a release
- See `reports/v22/REPAIR_STATUS.md`. Field lowerbody now integrated into staging/v20 QC: 9 states + actual glove/bare-hand group. 923 coat faces preserved, 786 original pants/boot faces removed by full original-slot triangle matching (not z-cut); 2696 original glove triangles partitioned. Eleven human lowerbody sets / 99 states total. Local hand skin+normal dependencies copied into field namespace.
- `scripts/integrate_field_lowerbody_v22.py` uses immutable `reports/v22/field_preintegration_backup/{body.smd,model.qc}`, original face provenance JSON, V22 field SMDs. Re-running original stage-material alone remains destructive; full rebuild order now includes this field integration after V21 ten-human integration.
- `scripts/build_field_lowerbody_v22.py` -> design/v22/male04_army_field.blend (rebuild overwrites knee work). `refit_knee_straps_v22.py` now rebuilds four closed 96-segment bands with interpolated trouser weights; older radial/needle trials rejected. 1536 ALL band vertices / 4 poses max unsigned distances .2000/.2700/.2667/.3001 under .35 detachment limit. NOT signed penetration/cup/full-kit acceptance; only shoes_reference tested in motion. Latest knees_refit.png viewed; no old needles, buckle access/cup support still review. New knee+armor NOT installed in common staging QC.
- `scripts/bake_rank_v22.py`: genuine high-to-low FG16 LEFT ONLY prototype, 57300 -> 5332 triangles, normal/color/metal alpha 1024²; retain board/piping/devices, no braid decimate. Fixed material-index clearing bug; assertions reject empty gold/metal bakes. X+Y-Z+ Source normal, explicit preview green inversion. `scripts/stage_rank_material_v22.py` -> staging/v22/rank_material_test/materials/...; VTF top mip byte equality + normal flags/mip renormalization passed. No runtime check. Single-rank prototype NOT installed in rank group yet.
- `scripts/export_test_v22.py`: 12 SMD exports (field coat/knee/9 lower/rank) measured max7.867813110351562e-6; unit normals/weights valid, independent imports exact0. `scripts/render_imported_rank_v22.py` rendered actual imported SMD at design/v22/rank_bake/actual_smd_rank.png; viewed, preserved braid appearance. Still Blender not Source shader proof.
- `scripts/roundtrip_field_v22.py`: entire field QC19 geometric SMD imports exact0 and good weights; group asserts lower9/hands2. General static validator15sets passed after field integration (V22 log, V21 JSON refreshed). Field new lower/hands installed, newest armor/knees remain separate design candidate.
- All full QC/NPC/game/cyborg repairs still pending as before; no new compiler/game/MDL/archive/GitHub backup. Last free1.3GB, no active Blender. Next: full field cloth/armor/holster/strap motion + signed penetration/contact tests, complete right and all general ranks using proven bake, then outstanding cyborg/NPC contracts.


## V23 CURRENT — all generals installed; field still blocked
READ reports/v23/REPAIR_STATUS.md.
- Eight real high-to-low bakes: FG generals13..16 BOTH sides, sources56298/56368/56438/57300 ->4330/4400/4470/5332 triangles perboard. Actual master original geometry/bones/matrix hashes checked across all10masters/4families; shape shared, cloth/piping colors differ. Baked separate cloth/piping ID masks allow source-verified recolor; metal matches asserted. Lean master design/v23/general_ranks/general_ranks_fg.blend8.3MB. scripts inspect_rank_variants/bake_generals/export_generals/integrate_generals/test_installed_generals/decode_general_vtf/render_installed_generals_v23.py.
- Installed40 general BOTH-SHOULDER states =80boards into10office/parade humans in staging/v20, replacing rank13..16 ONLY. Single rank group17+blank preserved. Officers9..12 still old, not repaired. Local unique variant/side materials; normalVTF losslessRGB888 withnormalflag/mips renormalized; color/specDXT5 maxmeanerror.008316. All10original ranks backed in reports/v23/general_preintegration_backup.
- Export8boards max4.9209038479602896e-6, independent0, normals/weights valid;32authorpose/object checks finite/nozeroareas. All40 INSTALLED pair SMDs independently imported0error/goodweights/two_expected_materials; marker V23_FORTY_INSTALLED_GENERAL_IMPORTS_PASSED40.
- Three actual installed-SMD+actual decoded-VTF renders FG16L/ORPO13R/SEC15L viewed at design/v23/qa/installed_*.png. This is Blender not Source Phong/game. First combined testscript imports passed then failed at Pillow import (Blender3.11 lacksPIL vs main3.13); split decode into ordinaryPython, render/test intoBlender; reran40imports+3renders success.
- Static staging15sets passed after generals; snapshot reports/v23/staging_validation.json, maxmaterials17. Latest full destructive rebuild order now V20stage->split->barehands->V21lower->V22fieldintegrate->V23generalintegrate->validate/import. Rebuilding earlier stages alone WILL restore broken generals.
- Opened old design/v20/field_side.png: shoulder end/rear handle/belt still unaccepted. New scripts audit_field_motion_v23.py shows previous20outerrays missed ACTUAL innertextile penetration(restfront-.441/back-.385) and torso-twist tangential driftfront3.553/back1.766. Uses same underlyingbodytriangle correspondence, oriented signednormal gap; drift>=.5 invalidates local penetration interpretation, not a fullvolume solver. Fiveposes*four surfaces20rows.
- refit_carrier_skin_v23.py new SEPARATE design/v23/male04_army_field.blend, not staging: reproject innerfront/rear textile tobody/thinnerdepth, body-interpolatedweights; shoulders reproject/reweight. Repaired audit: allcorrespondence drift<.5, frontmax.295/back.230, but frontgapstill-.230 inbend, leftshoulder-.086armsup/back-.051crouch. Front edge deformation visible; hardplates/pouches remain previous rigid and need reposition/support. Candidate FAILS fullacceptance, do NOT install or present asfixed.
- carrier4surfaces exported to staging/v23/carrier_tests, max4.191016159893479e-6/import0,16authorpose finite/nozeroareas; reports/v23/carrier_export_tests.json. Does NOT prove fit or packagedSource materials.
- All prior cyborg/NPC/QC/runtime issues remain. No compiler/game/MDL/archive/GitHubbackup. Disk now648MBfree,80normalVTF335.6MB intentionallylossless; do not clone500MBtree orfullZIP. No activeBlender. Next substantive priority: fixfieldsurface topology avoidingchordpenetration, explicit rigidplate/pouch/holster/belt support thenmotion; officers9..12 if needed; fullcyborg/NPC contracts remain.


## V24 RC1 — PUBLISHED SOURCE TEST, NOT FINAL ALL-MODEL RELEASE
User explicitly requested a GitHub version to compile/game-test. Source-test delivery now genuinely published, not pending.
- GitHub source commit `040f8e2e9d159f4510eea0e23d278b006dfe7cbb`; final remote main receipt commit `129c783024c60e472ddff785df0aa940a80c863e`. Repo DrStrasse/GroennerlandBackUpRepo, main. Confirmed remote heads and downloaded full newly uploaded LFS ZIP to rehash:220472935bytes SHA256`e942e9fdee8cea1c34d438bb5b1906ac129f6f0050ce81187f8a898e75763b48`. `backup/V24_PUBLICATION.json` also committed toGitHub; workspace `backup/V24_REMOTE_RECEIPT_COMMIT.json` recordsfinalhead.
- Archive `compile/v24_rc1/compile_test_v24_rc1.zip`,1057members/1056hashedpayloadfiles,unpacked1302828893bytes. ALL15 self-contained local QC sets;10office/paradehumans recommended/default;field+4cyborgs explicitly blocked optional diagnostics (`--include-known-blocked`). NO claim those5fixes finished. NO compiler/gameexecuted.
- Entire testpackage has isolated `groennerland/v24_rc1/` model/material namespace, copied QC/VMT strings; originalSMD/VTA/VTF hardlinked only tosave disk, ZIP has regularselfcontainedfiles. Internal staging/v20 preserved unchanged. Runtime textureallkeys including ambient/envmapvalidated;15sets normals/weights/localdeps pass; model directoriescontainonlyQC+referencedinputs.
- Package index/paths/manifest+README/KNOWN_ISSUES/TEST_REPORT, stdlibvalidate_inputs/install_materials/compile_all/collect_compiled/check_compiled_set. Directgame/materials install toavoidcompileraddonmount issue. Compiler helper dryrun10or15, validatesargs/knownblocked, recordsinputhash+logs/compilerhash, checksfreshtimestamp/headerchecksum/requiredPHY instead of exit0only. Collector rejectsstalechangedinputs/mixedcompanions; manualCrowbarallowedexplicitly.6CLInegative/positive tests,no fictionalcompiler used.
- Scripts package_compile_test/finalize_compile_test/publish_compile_test_v24.py. ZIP allpayloadCRC+SHAchecked byreadingarchive, remoteGitLFSfulldownloadSHAchecked; receipts reports/V24_*.json, logs V24_*.log. RootGitHubREADME now directsV24zip and EXPLICITLY says remainderlooseGit treeis historicalV16. This is NOT fullbackupofV17-V23design/history! Only sourcecompiletest and docs/scripts/QA delivered.
- SSH oldtemporarykeymissing; new authorizeddeploykey generatedoutsideworkspace(`/tmp/...`), publickey toolchain/GITHUB_V24_WRITE_KEY.pub. Auth succeeded (no usersecretprinted), HTTPSGitHubmetahostkeys pinned. Future sandbox may lose temporaryaccessagain; don't assume currentkeypersists. No credentials committed.
- No modelrepairsperformedinV24 beyondpackage/namespace/helperpreparation. All V23fieldfailures, officer9..12/cyborg/NPC issues remain. NevercallV24 fullyrepairedrelease.
- Disk435MBfreeafter removing ONLY redundant220MBgeneratednewLFSobjectcache AFTER remote+localarchiveverification; localZIP/source/historicaloriginals intact. No activeprocesses. Futureheavyworkneedsdiskcheck.


## LATEST USER GAME FEEDBACK — screenshots 20261215; corrections NOT accepted
User explicitly ordered: record ALL observations in memory. These runtime screenshots override prior static/Blender pass claims for appearance and fit.
- Overall user assessment: better than last time, but still defective; not blanket acceptance.
- Mesh integrity: user reports see-through models / possible missing alpha handling. Inspect holes, winding/backface culling, open boundaries, overlapping surfaces AND exact VMT/VTF alpha usage. Do not assume alpha is the cause or globally enable translucent/nocull to conceal broken geometry. Field waist/hip has conspicuous dark angular regions in screenshot; shoulder/back handle and straps appear unsupported/separated.
- Knee pads still look strange: screenshot shows wide stand-off loops, bands not following trouser contour, questionable cup placement/orientation and support. Prior limited closed-ring distance tests did NOT establish game acceptance. Check real packaged geometry, both legs and all footwear variants, signed contact and bending.
- Rank grouping is explicitly liked: KEEP one mutually exclusive paired rank group. User REJECTS workaround used for insignia: symbols appear on conspicuous raised thin supports/posts and not seated naturally. User asks for simpler real geometry repair: make insignia somewhat thicker and/or move closer to shoulderboard. Inspect actual original/exported geometry, reduce excessive stand-off, give devices plausible thickness/contact; do not merely rebake/flatten everything or add pedestals. Screenshot gold braid also reads as flat bright patches: inspect material/normal appearance separately; cause not established from screenshots.
- BOTH combat/laced boots (берцы) AND tall boots (сапоги) rejected as very strangely made. Explicit recurring problems: space/alignment, placement, rotation, position. Latest front screenshot shows odd asymmetric silhouettes, boot shafts/feet orientation and trouser-to-boot transitions need investigation. Do NOT limit fix to color/material, cosmetic scaling, or one reference pose. Recheck foot/ankle bind axes, world/local transforms, both sides, toe/heel/sole placement, shaft fit, actual trouser tucking and weights across office/parade/field and lampas states. Prior 99-state export/roundtrip success is serialization only, NOT correct fit.
- Cap closeups and vividly cyan eyes included as evidence; no explicit instruction to redesign accepted cap. Preserve accepted V13 cap features while auditing actual output. Do not claim every pictured detail was explicitly rejected.
Evidence files: uploads/20261215105329_1.jpg (knees), 20261215105331_1.jpg (front field carrier/waist), 20261215105336_1.jpg (top shoulder/back), 20261215105348_1.jpg and 20261215105406_1.jpg (rank/device height), 20261215105419_1.jpg and 20261215105421_1.jpg (cap), 20261215105450_1.jpg (boots side), 20261215105500_1.jpg (human lineup), 20261215105724_1.jpg (boots front).

### HF1 helmet work status before this feedback (LOCAL ONLY, NOT PUBLISHED)
Confirmed V24 ZIP omits parade helmet/goggles. New export of design/v19/cyborg_parade.blend completed via scripts/export_parade_helmet_hf1.py into design/v24_hf1/export_work. scripts/install_parade_helmet_hf1.py executed: actual part_helmet.smd + part_goggles.smd, independent helmet/goggles bodygroups (studio then blank), V19 body/idle and matching native reindexed ragdoll/physics; isolated HF1 materials and explicit sRGB palette installed into compile/v24_rc1 and internal staging/v20 parade only. Old local parade source files preserved with hardlinks under reports/v24_hf1/pre_hotfix_{parade,staging}. reports/v24_hf1/installation.json records checks. Export scene coordinate assertions passed; no compiler/game acceptance.
IMPORTANT: original ZIP and GitHub STILL contain defective original V24 RC1. Local loose inputs now differ from original ZIP/manifests; manifests/index/docs/full packaging and publication not finalized. Do not present original ZIP as fixed. validate_inputs.py now explicitly requires parade helmet/goggles groups and nonempty SMDs. Last validation command was interrupted by user, though reports/V24_HF1_LOCAL_INPUT_VALIDATION.json exists: inspect its contents/result before claiming success. scripts/roundtrip_parade_hf1.py was created but NOT run/verified. No corrected archive, no new remote commit. Disk last ~401MB free. No further geometry corrections for newly reported human defects performed yet.


## Additional explicit user corrections — belt toggle and cap diamond
- Removable belt is incorrectly partitioned: user reports only PART of belt disappears when toggled while another part remains. This is an actual bodygroup functionality defect, not accepted behavior. Audit body.smd versus belt-group inputs for retained/duplicated belt segments, buckle, loops and attachments; determine which loops belong to garment rather than removable belt. Correct partition consistently for affected humans/roles; test belt present AND absent, with all relevant lowerbody/hands/rank combinations. Do not fix by hiding garment geometry or arbitrarily removing independently supported equipment. Do not claim exact offending triangles identified yet.
- Cap diamond emblem looks strangely luminous/glowing in game. User explicitly requests attention to its material appearance; preserve accepted diamond shape/cap tilt/braid unless a separate actual geometry defect is found. Audit exact exported diamond material and VTF channels, selfillum/emissive settings, envmap/reflection, phong/specular intensity, normal orientation and lighting. Screenshot brightness alone does NOT establish selfillum is enabled. No blind global material darkening or redesign.
- Both issues currently recorded ONLY; no correction or runtime verification yet. Existing earlier screenshot feedback remains open.


## Additional explicit user rejection — award ribbon bars
User rejects current наградные планки in actual game, regardless of prior render appearance: “Может на рендере выглядит и неплохо, но по факту хрень какая-то.” Evidence uploads/20261215110028_1.jpg and uploads/20261215110037_1.jpg, shown on green and dark uniforms. Visible: six panels in a 2x3 rack, colored fields with broken/jagged irregular stripe edges and stray triangular contrasting fragments; thick dark frame. User rejects overall delivered result; exact root cause NOT diagnosed. Audit original intended ribbon patterns vs actual mesh, per-face material indices, UV islands/atlas sampling, coplanar overlaps/z-fighting, exported VMT/VTF and game shading. Do not assert transparency, z-fighting, or UV error as proven from image alone. Restore intentional clean ribbon patterns and credible bar/rack dimensions and garment fit, preserving intended award identities rather than inventing arbitrary replacement awards. Verify actual exported assets; render-only attractiveness is explicitly insufficient. Current status: recorded, NOT fixed or runtime-verified.


## V25 CURRENT — first actual feedback repairs installed locally, NOT published
Read reports/v25/REPAIR_STATUS.md for exact scope, files and precautions.
- scripts/repair_details_v25.py completed TEN office/parade human sets in staging/v20. Reconstructed legacy accessory decimation, matched actual surfaces; moved1958 belt triangles/body->part_belt per sixparade sets=11748total. Office no waistbelt; capstrap keepers excluded. Exact existing coordinates/weights retained. No changes to ranks/lowerbody/hands groups.
- Ribbon root cause found in V06 source: stripe material by face centroid WITHOUT exact boundary cuts; V15 DECIMATE further damaged strip boundaries. Regenerated from masters, BMesh split at exact intended stripe planes, assign colors then triangulate with NO decimate. Kept existing unassigned samplecolor/layout (not namedcanonicalawards). New writtengeometry in10sets. Unitnormals/weights passed. Source master files unchanged; deterministic repair script reapplies only after restoring preintegration baseline.
- Capdiamond actual24tri/set assigned dedicated opaque explicitnonemissive shader, no shapechange. Original VMT did NOT have selfillum/translucent, so trueemission not proven. This is materialcandidate only, NOT claim brightnessfixed; game test pending.
- reports/v25/detail_regression_tests.json PASS10: triangle conservation, zero ribbonboundarycrossings, no body/beltduplicatefaces, actualmovedfaces present inoldbody andabsentnewbody, rank18/lower9preserved.26actualSMDindependentimports maxpositionerror0.0/badweights0 via render_detail_checks_v25.py; reports/v25/independent_import_tests.json. ActualRGBA8888VTFdecoded (notauthoringPNG) rendered ribbon+belton/off; all3 viewed design/v25/qa/*actual_smd.png. Ribbonstripesclean/beltdisappears, but tinyisolatedslivers visible near lefttunic side inbeltoff: fullgarmentintegrity stillopen. BlenderpreviewNOTSourceacceptance.
- FINAL scripts/validate_staging_v21.py all15passed; snapshotreports/v25/staging_validation.json; logreports/V25_STAGING_VALIDATION.log. RunAFTERrestoration/finalcorrectedrepair. Earlier implementationattemptsasserted; restoredallaffectedinputsfromimmutablebackups before finalrun. No partiallyfailedversion retained.
- Footwear actualaudit scripts/audit_footwear_space_v25.py reports/v25/footwear_bind_space_audit.json9options: originalsource/target leg bindrotations0degrees; maxheadmismatch~0.000063Sourceunits. Not incompatiblebindrig! Mustfixactualbootgeometry/shape/alignment/shaft/trousertransition, notblindlyrotatewholemodel. Boots stillNOTrepaired. V10rankcode explicitlyhasmountingstems; revise thickness/seating ratherthanpretendbakefixesstands. Knees/ranks/fieldfit/fullmeshintegrity stillNOTrepaired.
- Allnewwritesatomicreplace, backuphardlinks reports/v25/preintegration leave originals/V24-linkedinputsintact. RebuildorderV20->V21->V22->V23->V25detailrepair->validate. V25repairNOTblindlyidempotent: restoreitsbaselinebefore rerun! Source delivery compile/v24_rc1 humanloosefiles stillpreV25; staginghumansareV25. LocalparadeHF1 previouslyinstalledinboth. PublishedZIP/GitHubstilloriginaldefectiveV24RC1. No newarchive/publication/compiler/game thisturn. No activeprocesses. Disklast327MBfree, checkbeforeheavywork.


## Latest explicit user shoulderboard feedback — strip curvature and device layout
Evidence uploads/20261215111056_1.jpg, uploads/20261215111128_1.jpg, uploads/20261215111311_1.jpg, uploads/20261215111321_1.jpg.
User assessment: shoulderboards generally not bad, but revise placement of details AND positions/bends of red sergeant stripes. User points out stripe edges remain visible while centers disappear inside the board: missing slight upward curvature following the board. Images show paired short red ends where complete transverse stripes should be; long stripe also appears broken/partly buried. Preserve intended stripe counts/widths/rank identities and accepted single exclusive rank group. Do not fix by translating the entire stripe far above the board (floating), adding supports, changing to alpha transparency, or lowering/flattening the cloth board. Construct subdivided stripes following the actual convex board surface, slightly proud of it with modest real thickness; check full stripe footprint, center and both edges, both shoulders, movement and actual exported SMD. Revisit stars/buttons/emblem placement on usable board area, relative spacing and seating, not merely their material. Braided officer closeup included; previous rejection of raised posts/thin symbols remains open, do not treat positive overall assessment as acceptance of those defects.
Source inspection: scripts/build_rank_library_v08.py lines93-97 constructs ranks1..3 transverse stripes and ranks4..6 longitudinal stripe using M.slab with only four outline corners at fixed local height(.121..153/.15), while board is densely sampled. This confirms construction lacks sufficient internal tessellation to follow convex fitting; inspect exact fitted/exported surfaces before declaring all ranks repaired. No new geometry correction performed for this latest feedback yet.


## V26 CURRENT — actual curved rank stripes installed; stars candidate rejected
Read reports/v26/REPAIR_STATUS.md and VERIFIED_STATUS.json. User latest “Вперёд за работу” led to actual SMD geometry repair, not only notes.
- scripts/repair_rank_stripes_v26.py installed ranks1..6 across10office/parade humans in staging/v20:60pairedstates/180individualstripeassemblies. Direct actual installedSMDboard supportBVH, tessellatedclosedsolids step<=.07, bottomtarget.012/toptarget.045Sourceunits withnormal-slope compensation. Preserved stripecounts/colors/width/spacing and ALLnonstripetriangledata, skeleton/restframes and exclusive rank18group. V25details unchanged.
- Oldstripeinterior topmin signedgap−.1305529922; actualnewbottomrange.00628913287..013668077998, newtop.03989548236..04707973450. scripts/test_rank_stripes_v26.py all60pass:180closedmanifold/consistentwinding/positivevolume, nozerotris/badnormals/badweights, nonstripeexactoriginal, maxsplitvertexupperbound10987. Exactmatchingrigidclavicleweights;3rigidtransform/inversetests maxerror7.62939453125e−6, NOTfullclothmotion/enginetest.
- scripts/import_rank_stripes_v26.py60independentBSTimports, maxbidirectionalpositionerror0.0 andgoodweights. reports/v26/{stripe_input_tests,installed_stripe_import_tests,staging_validation,VERIFIED_STATUS}.json. Finalstatic15setsPASS logsreports/V26_STAGING_VALIDATION.log.
- scripts/render_rank_stripes_v26.py fouractualSMD+byte-decodedactualVTFpreviews produced ANDviewed design/v26/qa/rank_{03,06}_{left,both}_actual_smd.png. Bothtransverse/longitudinalstripescontinuousacrosscenters/bothshoulders, smallfacefacetingpresent; BlenderNOTSourceacceptance.
- scripts/seat_rank_stars_v26.py attemptedrigidseatoldrank4..8stars/removecylindricalstands, computesALLbeforewriting. REJECTEDrank6Armyoffice maxundersidegap.068402916>.065criterion(min.008001609, shift−.004196715). NOstarfilesinstalled, NOpredevicesbackupdircreated. reports/v26/star_candidate_rejected.json/logreports/V26_STAR_SEATING.log. Needactualthicker/conformingundersidewhilepreservinguppersymbolshape, notrelaxchecks/claimfixed. Officer9..12/general13..16symbols/stands NOTchanged; layoutstillopen.
- Firststripeattempt failedimportSciPybeforeanywrites; createddependency-free scripts/smd_io_v26.py extractingoriginalSMDIOfunctions, finalrunpassed. Actualrankgeometrybackuphardlinksreports/v26/preintegration; writesatomic. RepairREFUSESexistingbackup, donotblindlyrerun. RebuildV20..V23->V25details->V26stripes->tests; destructiveoldbuildersundofixes.
- Onlystaginghumansupdated. compile/v24_rc1humanlooseinputsandoriginalpublishedV24ZIP/GitHubstillpreV25/V26; paradeHF1localonly. Nocompilation/game/newarchive/publication. Allboots/knees/fullmeshintegrity/fieldkit/capdiamondruntimeissuesstillopen. Noactiveprocesses; disk~212MBfree. Preservehistoricalarchives, plandiskbeforepackaging.


## User reiterates blocking scope after V26 stripe-only progress
User explicitly says they are STILL WAITING for all four: footwear, knee pads, insignia seating, see-through/open mesh defects. These are outstanding required deliverables, NOT optional backlog and NOT satisfied by belt/ribbon/stripe repairs. Do not narrow the task to rank stripes or ask the user to restate priorities. Resolve actual source geometry/fit/material causes, verify exported assets, preserve all original/user-accepted features; avoid another presentation of a partial patch as complete. Current factual state remains: all four unresolved; V26 only stripe curvature resolved locally. No additional geometry change made by recording this reminder.


## V27 CURRENT — footwear spatial registration installed, knee candidates FAIL
Read reports/v27/REPAIR_STATUS.md / VERIFIED_STATUS.json. User said “Делай” for four awaited blockers. Actual work done; NOT all four closed.
- scripts/register_footwear_v27.py installed66bootlowerstates (combat/jack x3trim x11human setsinclfield) in staging/v20. OriginalcutankleringXY offset1.102598..1.470967Sourceunits from actualcalf/ankleaxis. Registerednativefeet+lowerweldedshaft tobindaxis, yawalignsoleprincipalaxis toToe0head (FootbonetailpointsBACKWARD!), yaw−2.20446..+.90208deg, solesraise.323768..323774 toz0. Smoothfadez5.7..9.7, analyticinverseJacobiannormals,minJacobian.878297. Pants/lampasses/uppershaft≥9.7/UV/weights/materials/trianglecount/skeletonexactpreserved. Ordinaryshoesuntouched. This is measuredREGISTRATIONfix, inheritedangularfoot/soleSHAPEnotredesigned/accepted! DoNOTcallfullfootwearissueclosed.
- scripts/test_footwear_v27.py66serializedinputchecksPASScloth/trimconservation, skeleton/count/UVweights, normals, nodegenerates/newwindinginversions, actualringcentres/solez. scripts/import_footwear_v27.py66actualBSTimports maxpositionerror0. Finalstatic15PASS; reports/v27/{footwear_input_tests,installed_footwear_import_tests,staging_validation,VERIFIED_STATUS}.json. ActualSMD+actualdecodedVTF4previews design/v27/qa/{combatboots,jackboots}_{front,side}_registered_smd.png. Initialcameracroppedtoes; rerenderportrait, correctedcombatfront+jacksideVIEWED. Angularshapeobvioussofullshapeacceptanceremainsopen; BlenderNOTSource.
- OpenmeshauditdiscoveredV25missed3beltstitchtriangles/body per6paradesets. ExactflatmaterialprovenanceV06_belt_tonal_stitch, nottunic. scripts/finish_belt_partition_v27.py movedremaining18recordsbody->belt intact. Atomicbackupsreports/v27/prebelt; receiptbelt_stitch_partition.json. Corrects earlieroverbroadV25“allbeltremoved”impression. Before/afteropenedgeauditsretained; otherholesNOTfixed.
- CRITICALoldV22kneecandidatebad: actualsaveddesign/v22/male04_army_field.blend hasanchorlugsworldorigin andcup/backingz+1.3vsV20, verifiedreports/V27_KNEE_TRANSFORMS.log. NOTinstalledtoSource. DoNOTreuseasvalid. Newkneesrestartedfromdesign/v20/male04_army_field.blend.
- scripts/refit_knees_v27.py newcompactdesign/v27/knee_supported_candidate.blend412KB:4closed96segmentx5heightlayerstraps onactualdeliveredclothenvelope3footwear; alignactualcuplugcentrez18.1/21.6 notold17.4/20; frontrouteunderexistingbacking; interpolatedskinweights, hardwareassemblytranslatedtogether/reweighted, removedfloatingdecorativestitches. Originalrigidcups/backingpreservedNOTrepaired. reports/v27/knee_band_build.json.
- scripts/test_knees_v27.py naturalposesrest,left/rightstep(thigh−35/calf+60worldX),crouch(thigh−50/calf+85) *3footwear12casesFAILfullstrapcontact. Shoesrestgap.033..12 butcrouch−.057; jackbootsdetachment~.993 becausenarrowtuckedtrousers/bootrim differ fromshoes: ONEmaxenvelopestrapcannotfitthemall. Needfootwear-specifickneefitstates/coherentbodygroups/controller, notoversizeduniversalring. Existingpadcontactunaccepted.
- scripts/fit_knee_weights_v27.py fitsweights toactualposedtrianglebarycentricpositions, notjustinterpolatedweights (covariancemismatch). Newknee_weightfit_candidate.blend improvesstepsbutcrouchmin−.111shoes/combat/−.146jack, stillFAIL. Neitherkneecandidateinstalled! reports/v27/{knee_motion_tests,knee_weight_fit,knee_weightfit_motion_tests}.json. DoNOTclaimreweightfittingfinishedbecausemeanerrorimproves.
- CorrectedoldkneeQAposeSIGNS basedactualtoe−Y. Previous+thigh/−calf testedreverseflexion/hyperextension. Preservedinitialreverse_flexion_*.json asstresshistory. NewnaturaltestsSTILLFAILsoorientationcorrectionnotusedasfakepass.
- scripts/audit_open_meshes_v27.py diagnosticactualboundariesfieldcoat/paradebody/boots; expectedneck/cuffs/hem/openbootshafts andTjunctions/openlaceends meanboundarycountnotproofhole. Noalpha/nocullblanket/noarbitraryfill. Fullsee-throughgarmentissueNOTfixed. InsigniastarseatingNOTchanged; V26stripescorrectedremain.
- Disk64MBafternewSMDs. SafelyDEDUPfiveimmutablearchiveswithgeneratedLFSobjectsusingfullSHAofBOTHcopythenhardlinkCACHEpath; allarchivepaths/bytes/historypreserved. Receipt reports/v27/archive_cache_deduplication.json. Freed~986MBto~1GB. Immutableoriginals tools/packages/blender/blender-4.5.9-linux-x64.tar.xz, tools/packages/wine/libwine_10.0~repack-6_amd64.deb,design/v11/V11_Working_models.zip,design/v13/v13_masters.zip,design/v14/v14_masters.zip nowshareinodeswith.git/lfsobjects. NEVERoverwriteinplace/newversionarchivesonly. LFSpruneunlinkcachewonthurtoriginal. Nooriginal/historydeleted.
- Backupreports/v27/prefootwear66fileshardlinks; scriptsderivefrombaselineifrerun, writesatomic. RebuildoldV20..V23->V25details->V26stripes->V27footregistration/beltstitches->tests. Currentstagingv20namespaceintentional. compile/v24_rc1humanlooseinputsandoriginalZIP/GitHubstillpreV25/V26/V27; paradeHF1localonly. Nonewcompiler/game/archive/push. Noactiveprocessesafterchecks. FouruserblockersNOTallresolved: footwearfullshape/runtime,knees,symbolseating,garmentintegrityremain.


## V28 — explicit SEC dark-blue color standard and installed recolor
User reference uploads/Снимок экрана 2026-12-15 115823.png: Committee/Gestapo trouser lampasses and stripes MUST be “тёмно-синий” exactly **sRGB HEX #001278, RGB(0,18,120)**. Reject current aviation-like light blue. User also requests tunic and trousers slightly blacker. Scope is SEC, not other agencies; trouser accent request does not authorize arbitrary redesign of other insignia.
- Canonical machine-readable policy design/color_standards.json. Exact accent is explicit user requirement. Uniformcloth sRGB*.88 is assistant working interpretation of “чуть чернее”, NOT exact user-approved new cloth swatch.
- scripts/recolor_sec_v28.py EXECUTED: actual staged SEC office/parade main palette cloth cells and lowerbody palette cloth/trim cells changed, all mipchains re-encoded. Old stripe(44,111,139)->(0,18,120). Office tunic+trousercloth(24,31,38)->(21,27,33); parade(19,26,31)->(17,23,27). Shared main cloth cell also supplies matching cap cloth where used; no cap geometry/braid/diamond shape change. Other mainpalette cells unchanged, including non-trouser department accents; only pants accents explicitly recolored. No other department namespace changed.
- VTF topmip bytes independentlydecoded/verified; all unselectedtopmippixels unchanged. Refreshed editablePNG previews. ALL modelsourcefilehashes exactbefore/after (no geometry/weights/UV changes). Backuphardlinksreports/v28/precolor, atomicwrites. Scriptderivesfrombackups/idempotentnotcumulativeblackening.
- Independent sourceUV->actualVTF tests18lowerstates passed10752trimvertexsamples exactlyRGB0,18,120; plainstatescorrectlynoaccent. reports/v28/{sec_color_changes,actual_trouser_color_tests}.json. All9footwear/trim combinations perrole keep earlierV27spatialfix andV26stripes unchanged.
- This is actualLOCALstagingmaterialchange, no Source/gamecheck. compile/v24_rc1loosehumaninputsandoriginalGitHubZIP STILL preV25..V28. No newarchive/push. Allpreviousunresolvedknees,fullfootshape,insigniaseating,garmentintegrity/fieldfit/HF1publicationstillopen.


## New standing publication rule (user explicit, after V28)
User: «Работай и давай после изменений сразу опубликовывай для компиляции. Помни правила.» After each validated change block, publish fresh self-contained compile inputs immediately; do not defer all publishing until every unrelated repair is complete. Preserve prior versions, meaningful changelog, known issues, real test/compile distinction and all previous geometry/color constraints. Work-in-progress source packages are allowed with honest flags, not fabricated final release acceptance.
V28 source package rebuild/publication in progress; scripts/package_compile_test_v28.py, finalize_compile_test_v28.py, publish_compile_test_v28.py. Actual success requires reports/V28_PUBLICATION.json remote_archive_verified=true.


## V28 RC1 publication COMPLETE (supersedes stale-V24 notices for compile delivery)
Fresh immutable version compile/v28_rc1/compile_test_v28_rc1.zip published to GitHub main commit **2e587d9ea627be0330f149a78a88303c5c66c4e4**. Archive **227392220 bytes**, SHA256 **f86ac21e540706dea10797ffeecd64aebc23e845234b4986ed85c7a0719cd952**, 1099 members/1098 payload hashes verified. Actual remote LFS payload downloaded as a stream and hash/size matched; backup/V28_PUBLICATION.json phase complete published=true remote_archive_verified=true. 15 local input sets PASS (reports/V28_LOCAL_INPUT_VALIDATION.json), compiler helper dry-run and --help smoke tests PASS; NO studiomdl or game.
Rebuilt from actual staging after HF1+V25+V26+V27+V28; rejected knee/star candidates remain excluded; all known unresolved geometry/runtime problems documented. Default10humanoffice/parade, optional5blockedfield/cyborg. New isolated model/material namespace groennerland/v28_rc1. PriorV24 archive preserved unchanged. Loose Git history outside new compile delivery remains old fullprojectbackup, NOT all-currentdesignmasters.
Reproduction: scripts/package_compile_test_v28.py THEN refresh instructions/QA as current delivery (package script copies older issue text; do not blindly overwrite published README), finalize_compile_test_v28.py. Publisher is ONE-SHOT and should not be rerun over existing destination; create next unique version/update implementation. All published archive hardlinks immutable. Local free space ~553MiB; avoid duplicating archive (GitLFS generated object may be SHA-deduplicated safely as previously, but preserve originals).
Latest user rule: immediately publish compile inputs after each validated change block. Continue actual unresolved repairs, next priority knees/footwearform/insigniaseating/garmentholes/fieldgear. Publication is not final visual acceptance.


## V29 — user explicitly expands all kits to male07 and male09
User correction: «Для male07 и male09 тоже комплекты прорабатывай. Что всё только на male04?» Full parity requested: 9 existing role/dept sets per identity (army office/parade/field; FG, ORPO, SEC office/parade), not just existing FGparade. Real heads/flex/eyes, identity-specific collar/cap/helmet/hands fit required; no fake renamed male04. All previous repair/color/pairedrank/removal rules extend to both.
EXECUTED scripts/expand_identities_v29.py: new compile/v29_rc1 tree31sets (27humans+4cyborg),16newactualsets. Existing15 retained, hardlinked immutablegarments, newnamespaceV29QCs; new16 use twoactual localmaterialsearchpaths (department garments and real identityhead); materials allbundled. Existingcommon office/paradebind EXACT, fieldbinddiffmax.38556030765 explicitlycorrected heads/VTA/eyes/barehands via converts; native male09hand skeleton not used blindly. No visualcontactacceptance. Canonicalworkingextendedsource now compile/v29_rc1, NOT staging/v20 for newidentities. Upstreamstaging20 still15; do not accidentally dropnew16 in nextpackage.
reports/v29/identity_expansion.json provenance/hashreceipt. scripts/qa_identities_v29.py authentichead/bind/VTA tests+VTFdecodedpreviewassets; initialfixed33VTAframesassumptionWRONG (male07native31), corrected to exact sourceframescomparison, rerunstarted. scripts/import_render_identities_v29.py planned32independenthead/handimports+8actualSMDpreviews, notrununtilpreviewjobsready. 31inputvalidatorbackground. NO V29archive/publicationyet; consult currentlogs/processes before claiming. Free~736MiB after safeSHAverifiedV28archive/LFScachededup (reports/v28/published_archive_cache_dedup.json). Archivesimmutable. For largeV29LFSuploadprelinkverifiedarchiveatitsLFSOIDpath to avoidduplicating~400MiB; originalsneveroverwrite.


## V30 — new user screenshots, general emblems and unified models (ACTIVE)
References uploads/20261215123454_1.jpg,20261215123655_1.jpg,20261215123700_1.jpg,20261215123701_1.jpg. In-game SEC models show high gold devices, intermediary pedestals and buried/fragmented board fields. User explicitly: earlier1/2/3+some middleranks changes insufficient; GENERAL devices sword/planet etc too high; NO intermediarymount between emblem and board, simply lower actual emblem close to board. Thickness/slight~couplemillimeters raise permitted where needed for legibility/seating, NOT preservingfloatingposts. Test multiple animations/poses/variants, not onlyrest and algebraicrigidtransform. Target perfect seating; no acceptance inferred from instructions. Prior rankgroup must stay exclusive paired.
User explicitly rejects separateoffice/paradecompiledmodels aswaste: combine QC and missingSMD into ONE model peridentity/dept with necessarybodygroups togglingparts. No lostfunctionality; maximize sharedgeometry, no separateoffice/paradecopieswithoutreason. Same consolidation request forcyborgvariants. Need actualbind/physics/animationcompatibilityaudit; bodygroupscannotchangecollision.
Assistant acknowledged nointermediateposts, loweractualdevices, testarmsdown/up/forward, twist,crouch; unifiedoffice/parade andcyborgaudit. V29packagingSTOPPED (process v29-48609c43) beforepublication: oldseparatelayoutnotpublishasanswertonewinstruction. PartialZIP~11MiB remains; priorV28stilllatestpublished. V29new16identitysources+31localinputtests+32independentimports/0error complete;8actualSMDpreviewsdone. Fieldhelmets visiblypiercedbyhair/scalp/strapsbad bothidentities, remainoptionalblocked. No finalfit.
V30scripts: inspect_shoulder_devices_v30.py executed -> reports/v30/device_component_inspection.json. Generals13..15 per sidebasecomponents2504,1368,12;button60+316;symbols14tri andtwo28tri stems perstar. Rank16 per sidebase2504,1368,12+button60+316; actualplanet/sworddevicecomponents384,320,44,32,36,28,16,16,68; supportposts last28,28,36,36 (do not delete actual36/28symbolcomponentsbytrianglecountalone!). Must use spatial/topologicalprovenance. ExistingV23notdecimatedgeneralboard merelyremovedmicrobraid; ordinary9..12 earlierexportsfragmented.
Read-only scripts/audit_merge_options_v30.py started process-a5a05fbe, log reports/V30_MERGE_AUDIT.log, report reports/v30/merge_feasibility.json pending. Checks humangeometryUVweights/commontriangles, physics/head/VTAidentity andcyborgbind/physics/bodygroups. NoV30repairinstalledyet.


### V30 ongoing execution checkpoint
- StoppedV29packaging intentionally; noV29publication. LatestpublishedV28unchanged. V29expanded31source/inputPASS32headhandimports/0error retained.
- mergeaudit COMPLETE: office/parade commonbind+physics+VTA exact; differentmaterialnames/UVpaletteorders hide sharablegeometry. Allrank0..16 geometry identical acrossoffice/parade exceptUV/material; lowerbody9 identical. Basebody SEC office6784/parade9836tri,4562 exactlyshared ignoringUV; cap3758/5210 with1822shared. Cyborgall4 EXACT bind/physics/idle/ragdoll equal; each5materials. Cyborgfield3same31217geometry,parade39291different.
- scripts/seat_generals_v30.py built12candidates ranks13–16×thin.04/medium.065/bold.085Sourceunits≈1.0/1.65/2.16mm. Actualknownsupportpostcomponentsremoved, trueartworkkeptXY, deviceZconformedtoboard. Loweringactualdevicesroughly.14–.32units (~3.6–8.1mm), oldgap~.17–.31->new.008..(.008+thickness). Adaptiveconformingedge-refinement<=.10 avoidsboardpenetrationatlargeoriginaltriangleinteriors; preservesoldbakedUVs,weights,bones; allotherboard/buttontrianglesEXACT. staging/v30_rank_candidates/{thin,medium,bold}/rank_13..16.smd. Initialunrefinedcandidateversionkeptseparately staging/v30_rank_candidates_unrefined and reports/v30/general_seating_unrefined.json.
- scripts/test_general_candidates_v30.py COMPLETE:12/12 dense7probe/triangle testsPASS, closedmanifoldpositivevolume,zerodegenerate,badnormals/badweights0; medium16vertex/interior mingapL.00688/R.007196, maxtop.073. reports/v30/general_dense_tests.json. CandidateonlyNOTinstalledyet. Need actualpreviewsreview+independentimports+publication.
- scripts/test_shoulder_motion_v30.py COMPLETE afterfixingrank9..12clothlogicalname V10_CLOTH_SEC (notV08_SEC_FIELD).5realAUTHOREDdiagnosticSMDclips×9frames×7ranks(0,3,6,9,12,13,16)×2roles=630cases actualskeletalFK/LBSboard-vs-garmentmaterialpointtests. **132PASS/498FAIL**, notignore! armsdowngap−.157, overhead−.479..+1.123 withdrift1.271; forwarddrift.966. ExistingwholeboardattachmentNOTmotionaccepted. office/paradebodyshoulderpatchesexactSEC=army=ORPO; FGDIFFnotcovered. ThisisNOTactualextractedgameanimation/wholevolumeproof. Clipsinstaging/v30_shoulder_animations/qa_*.smd. reports/v30/shoulder_motion_tests.json. Nextneeded: garment-correspondentboardweights/conformingbasefit anddevicesfollowboardlocally, testthenpropagate. DoNOTclaimgeneraldeviceclosedensepassmeanswholepogonpass.
- scripts/merge_service_v30.py activelyrebuildsNEW compile/v30_rc1:oneQC/service per3identities×4depts=12, truecommonbodytrianglesplusuniformbodygroup residualoffice/parade, pairedrank18single, cap3(blank/office/parade),belt2,hands2,lower9,skin2clothcolors. RegeneratesunifiedatlasmappingoldpaletteUV->logicalcolorswithpervertexactualVTFbyteRGBasserts; lower#001278preserved. GlovepaletteFIXEDcommonUVmustNOTberemappedusingmainexportflatnames! failed prototype compile/v30_merge_glove_uv_rejected kept. Firstpartialinterrupted07armykept reports/v30/interrupted_merge. ShaderI/Ocacheoptimized+permodelJSONresumecheckpoints reports/v30/merge_checkpoints; first04armycompletecheckpointmanuallyreconstructedthenverifiedstructure. Process process-083e17a3 running(log reports/V30_SERVICE_MERGE.log). Asynchronousmodeloutputnotyetentirepackagevalidated. EmitfunctionSHAhardlinksidenticalgarmentoutputsacrossidentitiestosavedisk. Scriptstrictlyassertssameconvertedranks/lowergeometrybeforemerge. Ifcompletedchecksfile referreports/v30/service_merge.json andcompile/v30_rc1/index.json. Oldrankgeometry/STEMSstillinmergedrankfilesuntilgeneralpatchdeliberatelyinstalled.
- scripts/merge_cyborgs_v30.py EXECUTED:oneQC compile/v30_rc1/modelsrc/cyborgs/core/unified/model.qc withconfiguration4(parade/urban/woodland/winter),optionalhelmet5/goggles2/power/radio/sensors/service/terminalrolechoicesindependent,sharedsinglephysics/idle/ragdoll exact. Alloldbodymeshespreservedwithoutglobalbodyde-dupe (honest), 20materialmaxfits32. reports/v30/cyborg_merge.json holdsnewindexrecord; NOTyetappendedtoindexbecausehumanbuilderwritesindexlast. Needcombinefinalindex+3humanfieldrecords(namespaceV30hardlinks) for16totalsets.
- scripts/render_general_candidates_v30.py runningprocess-d069a0b5, reports/V30_GENERAL_RENDER.log:before/thin/medium/bold×top/grazing eightactualSMD/VTFbasecolorpreviews. Sourcebump/eyeemulationNOTclaimed. Needviewbefore/mediumgrazingandtopbeforeinstallation. DecodedsourceVTFSin design/v30/qa; provenance reports/v30/general_preview_textures.json.
- Free~550MiB AFTERsourcecandidatebuilds (~49MiBrefined+unrefinedpreserved) andpartialmergedcompilation. NoV30archive/Sourcecompile/game/publishyet. Humanbuildermayneedmore100–200MiB; avoidLFSarchivecopy seedhardlinkverifiedOIDasV29publisherdesign. PublishedV28archiveandLFScachealreadySHAhardlinkdedupimmutable.


### V30 active build — unified source tree VERIFIED locally, archive underway
ALL12 service QCs completed in compile/v30_rc1/modelsrc/humans/{male_04,male_07,male_09}/{army,fg,orpo,sec}/service. Pairedoffice/parade merged with4562commonbodytris; uniformgroup residuals (ordinary2222office/5274parade;FG3374/6426), lower9/rank18single shared. Capsulecap3(blank/office/parade),belt2,hands2,skin2office/parade. TrueRGBpalettepointassertionspreservedSEC#001278. Glovepalette leftunchangedUV(separatefixedatlas). Humanbuildercompleted process-083e17a3, reports/v30/service_merge.json+checkpoints.31QCfullmatrix->16(QC12service+3humanfields+1unifiedcyborg), notallhumanscollapsedintooneidentity.
Cyborg1QC includes4configurations andalloptionalgear; SAMErigbind/physics/idle/ragdoll verified. Defaultconfigurationparade+helmet0paradeEQUIPPED preserved; helmet1blank/2urban/3woodland/4winter. gogglesseparate. Bodygeometryfourconfigurationspreserved, globaldedupnotclaimed. reportscyborg_merge/unified_matrix. Fieldsstayseparatebecausebinddiffersandfitunfinished. finish_unified_tree_v30.py executed;exactduplicateskinshaderscollapsed:29materialsperordinarydep,FG31(all<=32),17..19skinrefslots. Actual external_animation_models metadata initiallymissingnewrows causedhelperdryrunKeyError, FIXEDbyparsingactualQC $includemodel;dryrun+allhelper--helpPASS(reports/V30_HELPER_TESTS.json).
GeneralmediumcandidateVISUALLYREVIEWEDbeforevsmediumgrazing+mediumtop in design/v30/qa. Emblemstoactualboard(withoutposts)improved;boardbraidtexturestillcoarseandwholeboardmotionFAILremains. Button+its60trifasteneratinneredgeintentionallyPRESERVED (don'tclaimallfastenerhardwaregone). install_general_seating_v30.pyexecuted:48states(4ranks×12unified), canonical geometry+UV+bindcomparedagainstEVERYoldnewmodelbeforewrites;all48matched. Backupsreports/v30/pregeneral immutablehardlinks. New4canonicalrankfilesstaging/v30_general_installed sharedacross48refpathsatomicreplacelinks. Newgeometryincludesadaptiveartworksubdivision<=.10;weights/UV/artworkXY preserved;nondeviceboards/buttonsEXACT.
**48independentBSTimports PASS/maxcoordinateerror0**, scriptimport_general_seating_v30.py/logreports/V30_GENERAL_IMPORTS.log marker V30_FORTY_EIGHT_UNIFIED_GENERAL_IMPORTS_PASSED48, reportinstalled_general_imports.json.
**16sourceinputsetsPASS** via newstdlibvalidator(expectedunifiedbodygroups,ALLskinrowVMT/VTFdeps,32materiallimit,sharedSMDinodecache). reports/V30_LOCAL_INPUT_VALIDATION.json.5AUTHOREDdiagnosticanimationsQA_*installedinall12servicefoldersandQC$sequence(noactivities/NPCoverrides),9framesfps8loop. Noactualgameanimationextraction/Sourcecompiler/game claimed. Prior630board/clothmotion132PASS/498FAIL unchangedandrelevantbecauseboard/weightsnotmodified. Thisisnextimportantrepairnotclosed.
compile/v30_rc1/{README,KNOWN_ISSUES,TEST_REPORT}.md accuratelyrecordallunfinishedissues+QCbodygroupmappingsandnativeheads. reports/v30/VERIFIED_STATUS.json. QA/reportsand8before/thin/medium/boldpreviewsbundled.
Archivefinalizer scripts/finalize_compile_test_v30.py runningprocessv30-db15bd4e(log reports/V30_PACKAGING.log), NEWimmutablecompile_test_v30_rc1.zip notyetverified/published. Expected~207MB,free~287MiBbeforearchive,needpreserve~70MiBmargin. **Publisher scripts/publish_compile_test_v30.py READYNOTRUN.** UsesactualarchiveSHAhardlink to LFScacheANDwritesONLY134byteGitLFSpointerinthetransientGitworktreepath, NOTa2ndbinarycopy. Crucial:simplyseedingcachethen gitaddbinarySTILLriskscleanfiltertempfiledoublingdisk;pointerworktreeavoids. ActualcompileZIP remainsnormalrealfile. PreflightrequirescleanGitstageand16PASS.
GitstageV28archivewasconvertedtoEXACTverifiedHEADpointer(atomicallyreplaceworktreehardlinkonly;sourceV28archiveandLFScachebytespreserved). reports/v30/git_worktree_pointer_receipt.json. gitaddthatpointerrefreshedindexstatWITHOUTchangingHEAD/indexblob;stageNOWCLEAN. RemoteHEADstillV28commit2e587d9... NO V29push. LatestpublishedV28untilV30publicationreceipt phasecomplete/remote_archive_verified=true.
Scriptsbuildernotallidempotent:neverblindlyrerunfinish/unifiedtreefinalizerafterpublishedimmutablearchive;newversionsonly. **CurrentfullworkingcompileinputsV30, notoldstaging/v20orV29.** Upstreamstagingstill15olderlayout, don'tdropnewheads/mergedgroups/generalpatchonrebuild.


## V30 RC1 PUBLISHED AND REMOTE BYTES VERIFIED — latest delivery
Commit **ca3f586b84a28765930fe17b5ef5ae01bf3f7a83**, archive compile/v30_rc1/compile_test_v30_rc1.zip **213249166bytes**, SHA256 **18430ed6b822b8f2661f3dbd18b486520093ad6ae751972f1d198343f8589f88**.1404members/1403payloadhashes verifiedfromarchive;actualremoteLFSdownloadstreamsize/SHA matched. backup/V30_PUBLICATION.json phasecomplete published=true remote_archive_verified=true. Latestremote mainnowV30, notV28/V29. Userlink https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/ca3f586b84a28765930fe17b5ef5ae01bf3f7a83/compile/v30_rc1/compile_test_v30_rc1.zip .
16actualsourceQCsetsPASS,48generalBSTimports/0error,12generalcandidategeometrytestsPASS; newpublicationcontainsoneoffice/paradeserviceQCperidentity/dept andoneunifiedcyborgQC. Wholepogon/clothmotion **132PASS/498FAIL** outof630 remainsOPEN; don'tclaimperfectfit! SeeREADME+KNOWN_ISSUES+reports/v30. Mediumgeneralemblemno-postpatchinstalled48refs, fullboardweightsnotfixed. Nativeheads07/09 retained;3fieldsoptionalblockedandstillseparatebind.
Free~83MiB afterarchive. V30archiveoriginal+LFScacheSHAREDimmutablehardlink;transientGitworktreeV30zipis134bytepointertoavoidLFSclean2ndcopy. V28worktreealsoexactHEADpointer;actualV28sourcearchivebytesunchanged+cacheintact. NOoriginalarchive/historydeleted. DoNOTgitlfscheckoutallwith83MiBfree! NeedfurthersafeSHA-verifieddedup/spaceplanbeforenextlargeversion;noneofimmutablearchivesmayoverwriteinplace. Finalizer/publisherONE-SHOTdonotrerunV30sameversion. Userexplicitaftereachverifiedchangeblockpublishimmediatelyremainsstanding.
Currentauthoritativecompileinputs **compile/v30_rc1/**. Oldstaging/v20is15separate-layoutinputsandoldgeneralposts, V29is31localunpublishedseparate-layoutheads-expansionhistory. FuturechangesmustretainV30unification/nativemale07/09sources/generalpatch/color/bodygroupsandmayneedcarefullypropagatingtothenextversion. V30repairbuilderrequiresV29localdonors, onlyactualfinalcompileinputs+selfcontainedcompilerhelpersfullypublished;thisisNOTall-currentdesign-masterbackup.
Nextpriority: properboard-to-garmentdeformationweights/support, animateactualposeclipsandverifyFGseparately, originalofficers9–12/fullranklibraryquality, shapefootwear/knees/garmentholes/fieldkitandcyborgfitstillopen. Preservealluserscreenshotsandexact SEC#001278.


## V31 NEW USER BATCH — IN PROGRESS (not published)
Newest remarks+English documentation research saved in reports/v31/REQUIREMENTS_AND_RESEARCH.md. Two userrefs uploads/20261215123049_1.jpg(antenna), uploads/20261215123511_1.jpg(cuffs), preserve. Ribbon bars ACCEPTED; knees/elbows NOT verified repaired. ORPO green beret/strict cap, glasses all identities, male04 young/aged face preliminary render, cyborg visors, 4 camouflages, plate/rear handle, materials UV/bakes all tracked.
Authorized cleanup executed 125 OLD intermediate previews,157646084bytes; source/upload/archive/texture exclusions. Receipt reports/v31/authorized_old_preview_cleanup.json. Free ~220MiB afterward. No originals/history removed.
New scripts: extract_helmet_provenance_v31.py COMPLETE (actual V19 object coordinates), fit_boot_cuffs_v31.py COMPLETE 72servicebootvariants/6unique payloads in staging/v31_cuffs; upper leather follows exact trouser sections, cloth/UV/weights unchanged. Candidate-only, not installed. fit_helmet_antenna_v31.py COMPLETE staging/v31_antenna: exact component provenance, real81point shellfitted saddle, housing alignednormal, sideconnector towire, rerouted helmet cable, +5.5cm antenna. Candidate-only. Reports reports/v31/*.json. All published V30files/archives UNTOUCHED.
Independent BST, FK/LBS cuff gap tests and 6actualSMD before/after previews RUNNING process-676876ac (log reports/v31/TEST_RENDER.log), may fail! Read report/log first; don't re-run builders into existing outputs. Need inspect tests/renders, fix failed candidates if needed, package additive patch against immutable V30 (disk too low for another fullarchive), publish verified work immediately via existing authorized SSH. V30 remains latest published until actual new receipt.


## V31 PATCH1 PUBLISHED — antenna block only (latest)
Remotecommit **0b9c928358628f653ae8ef19339843c8312a51e4**, archive compile/v31_patch1/antenna_patch_v31_1.zip **2668338 bytes**, SHA256 **f6d529fd8c639fa706145dcb1ddc8f558c5de08f2925a09f2145a0cedaf3cdfb**,16members. backup/V31_PATCH1_PUBLICATION.json phasecomplete/published=true/remote_archive_verified=true; actual remoteLFS byteshashverified. URL https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/0b9c928358628f653ae8ef19339843c8312a51e4/compile/v31_patch1/antenna_patch_v31_1.zip .
**ADDITIVE patch over unpacked V30, NOT fullnewnamespace/version.** Onefile replacement modelsrc/cyborgs/core/unified/parade_part_helmet.smd. Finalcandidate6460tris; original5716. ImmutableV30tree/archives/masterblends NOTchanged. Actualcurrentrepair staging/v31_antenna plus compile/v31_patch1/replacement; completevalidatedtestoverlay .cache/v31_patch1_validation. Don't losepatchbyrebuildingfromV30alone. apply_patch.py hashguardsbaseline, --apply savesbackup+atomicreplace andreceipt; defaultdryrun. Installer dryrun/apply/reapply passed; ALL16inputsetsPASSafteroverlay. BaseV30manifest remainsoriginal, so --hashes expectedonechangedSMD; supplementalPATCH_MANIFEST+receipt authoritative.
Antennafinal geometry:81pointshellfittedclosedpad, housingshellnormal, connector measuredsourceaxisZ(notY!) rotatedtowardslocalrighttangent/wiring. Antenna+5.5cm relativefittedmount, openendscapped. CablereroutedtomatchingrailwithoutpriorUturn,57centers/1368tri, sampledshellgapmin.09666. NEWantenna400tri/saddle320tri/cable1368tri allclosed/noedgeanomalies/positivevolume/normalwinding0/zeroareas0/badweights0/badnormals0. IndependentBSTbidirectionalpositionerror0. Report reports/v31/antenna_final_tests.json PASS. AllhardwareHeadbound; nofullcollision/game/studiomdltested. finalimage design/v31/qa/antenna_final.png viewedandchecked; connectorhorizontalnow.
Rejectedantennaattempts kept staging/v31_antenna_orientation_rejected, *_sharpbend_rejected, *_uturn_rejected +failuretests. Firstwrongaxisfixed; earlierwire24/42normalwindingfailsfixedbyforwardrouteavoidingoriginalreardoubling. Neednotrerunone-shotpublish/package/buildoverexistingoutputs.
**CuffcandidateREJECTED, NOTINSTALLED/PACKAGED.** 72servicevariants/6unique in staging/v31_cuffs,6staticPASSbut**0/222motion/contactPASS** (restmaxgap.35;jackbootcrouchgapupto1.1/penetration-.57). Visibleclothtrianglesintersectlip:16segmentoldwall too coarse afterconform;clothweightscuffmismatch. Need refineactualrim/wall topology totrousercontour, keepfabric/SEC/soles, transfergarment-correspondentupperweights, retest. Currentfit_boot_cuffs_v31.pyinitialscriptisREJECTEDprototype, donotinstall. Reports/v31/cuff_serialized_and_motion_tests.json and before/candidatepreviews preserved. 7BSTimportsinitialpassdoesNOTmeanfitpass. Nextblockshouldfixcuffsproperly, thenpads; ORPOheadwear/glasses3identities/male04youngagedMANDATORYprelimrender/camo/materials/platehandle remainopen.
Research/newrefs savedANDpublished inpatch +reports/v31/REQUIREMENTS_AND_RESEARCH.md, uploadsremain. Oldpreviewcleanup125files~150MiBauthorizedwithreceipt; noorig/historydeleted. Free~198MiB. OriginalZIP+LFScachehardlinkedimmutable; GitworktreeZIPpointerexact. V30/V28sameimmutablepolicy. LatestGitmainnowV31patchcommit, workinggitclean.


## V32 CUFF BLOCK — packaging in progress, NOT yet published
User said «Дальше». Actual new boot upper geometry built from immutableV30: scripts/rebuild_boot_cuffs_v32.py -> staging/v32_cuffs (72servicevariants/6unique). Oldshaft ABOVE z11 +1024rimtri replaced by128pointcloth-sectionloft withfoldedinnerreturn; oldfabric/lampasses/soles/ankles/combatlacesverbatimpreserved. Newgeometry+4192tri/combat,+7776tri/jack; productionLOD/SourcebudgetNOTverified. Firstshape222/222priorcontactPASS butsmallnegativegap~-.035; keptcandidatehistory.
Actual garmentmaterialpoint weightoptimization scripts/fit_cuff_weights_v32.py -> staging/v32_cuffs_weightfit (72/6unique). <=3convexboneweights fit37authoredposes. **FINAL LOCAL TESTS reports/v32/WF_CUFF_TESTS.json:258/258PASS**, includes6heldoutposes/file (37+6)*6; strongertarget244/258 (14extremeposegapcasesopen). mincontact+.004099/max+.210252 Sourceunits (~5.34mm);restmax+.122224 (~3.10mm). Newnormalwinding/badweights/badnormals/zeroareas0.6independentBSTimportspositionerror0;72SHAcoveragePASS. Userinformedlimitationsnotperfectfit. DoesNOTcertifywholevolumecollision/game. FinalactualSMDimages design/v32/weightfit_qa/{jackboots,combatboots}_rebuilt.png VIEWED. Combatuppertransitionstillfacetedsourcedeformingcloth; materials/UVnormalsbake/LODfuture. No falsewholebootacceptance.
Package cumulative V32patch1 includes72servicebootstates+V31antenna=73paths/7contentaddressedpayloads. New stdlib installer defaultdryrun, checksALLbase/payloadhashes, backupthenatomicreplace, repeatapplysafe; optional--deduplicate-identical hardlinksONLYindependentinstalledcopies(notimmutablepayload). Test overlay .cache/v32_patch1_validation, physicaldisk~105MiBleftduringvalidation. Full16setvalidationINPROGRESS via package process-b1136db4; log reports/v32/PACKAGE.log. Needgetexit+readreceiptreports/v32/PATCH_ARCHIVE_VERIFICATION.json, don'trerunone-shotpackager iffinished.
Publisher scripts/publish_cuffs_patch_v32.py READY(pycompilePASS), NOTRUN atcheckpoint. It copiesnewdocs/scripts/reports, LFSZIPpointer+hardlinkedcache, neverfullbinaryworktreecopy; verifiesactualremoteZIPbytes. NeedrunONCEafterpackagepass, recordbackup/V32_PATCH1_PUBLICATION.json. PreviouspublishedlatestV31commit0b9c928... untilnewpublishedreceipt. V30andV31archives/treesunchanged. Mustpublishthisverifiedblockimmediately.
Notincluded:fields/tu fes, knee/elbowpads/shoulderboardmotion etc remainopen. Nextpriorityactualpads thenheadwear/glasses/skinswithmandatorymale04prelimrender,camouflage/materials,plate/rearhandle.


## V32 PATCH1 PUBLISHED — CURRENT LATEST DELIVERY
Commit **4e703bc6b52c73b22698e422721f156d50fbc355**, ZIP **7180278 bytes**, SHA256 **83fdf1ff5fde34e7d5aecf82e2d979c077fa0baf6e3c8846f9504a0b0bd50a71**,24members; actualremoteLFSstreamsize/hashmatched. backup/V32_PATCH1_PUBLICATION.json phasecomplete published=true remote_archive_verified=true. URL https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/4e703bc6b52c73b22698e422721f156d50fbc355/compile/v32_patch1/cuffs_cumulative_patch_v32_1.zip .
**CUMULATIVE overV30, includesV31antenna.**73replacementpaths/7uniqueSMDpayloads:72servicefootwearstates(3identities*4depts*2bootstyles*3lampasslevels)+1paradehelmet. Currentactualrepair staging/v32_cuffs_weightfit +staging/v31_antenna, packagedcontentaddressed compile/v32_patch1/payload. Completecumulativevalidationoverlay .cache/v32_patch1_validation passes16/16sets. Immutablecompile/v30_rc1 remainsoriginalbase, NOTautomaticallypatched! V31packageunchanged. Existingmodel/materialnamespaceV30retained, office/parade/cyborgunificationandpairedrankspreserved. Nofakefullmasterbackupclaim.
Finalcufftests258/258oldtolPASS, allprobedgapspositive+.004099..+.210252 (~5.34mmmaximum,restmax3.10mm). Morestrictfitgoal244/258,14extremeposegapcasesremain; DONOTclaimperfect/noallcollisions.37authoredmotioncases+6heldout/file,*6unique=258, includesvertex/edge/faceinteriorprobes. Noactualgameanimations/compiler/game.6independentBSTimports0error,72SHAcoveragePASS, allcloth/trimandloweroriginaltrianglesverbatim. Trianglecost+4192/combat,+7776/jack;Sourcebudget/LODpending. Finalimagesdesign/v32/weightfit_qa/jackboots_rebuilt.png,combatboots_rebuilt.png reviewed. Cuffloft128circumference,foldedreturn; existingcombatlacespreserved. MaterialswornnormalbakeandoldlowerbootangularshapeNOTfixed.
Installercompile/v32_patch1/apply_patch.py defaultdryrunchecksall73hashes, --applybackup+atomicreplace;testedapply/reapply. Optional--deduplicate-identical usedforsandboxvalidation, independentlycopiesfirstuniqueobjectthenhardlinksonlyinstalledduplicates; payloads/ZIPNEVERlinkedintotarget. BaseV30manifestintentionallyunchanged, supplementalPATCH_MANIFEST/PATCH_V32_RECEIPTdescribechanges. SourceZIPandLFScacheSHAREDimmutablehardlink;gitworktreeZIPexactpointer. Donotrerunone-shotpackage/publishoverexistingV32. Currentgitstageclean. Alljobscomplete;free~97MiB. Needfurthersafeoldpreviewcleanup(nextuseralreadyallows), neverdeleteoriginals/history/uploads/archives.
Nextactualrepairblock: knee/elbowpads stillNOTfixed; sourcecontour/support/straps/weights mustreallychangeandmotionverifybeforepublish. Humanfieldbootsunchanged; otherstandingrequestsORPOberet/strictcap,glassesmale04/07/09,young/agedmale04MANDATORYprelimrender,cyborgvisor/glasses,camo4,fieldplate/rearhandle,shoulderboardweights/materials stillopen. Newreq/researchpublishedreports/v31/REQUIREMENTS_AND_RESEARCH.md; ribbonbarsacceptedonly.


## V33 KNEE/ELBOW BLOCK IN PROGRESS — NOT PUBLISHED
User «дальше» next knee/elbow request acknowledged. LatestPUBLISHEDstillV32commit4e703bc6... Alloldarchivesunchanged. SourcecurrentbaseV30+V32cumulative; working V33 new candidates only. Authorizedoldpreviewcleanup46oldv08..v15renderPNGs126395352bytes; report reports/v33/AUTHORIZED_PREVIEW_CLEANUP.json. Sources/textures/uploads/archives/historyexcluded. Free~180MiBafternewcandidates.
Read V27 rejectedknees: oneenvelopeforallfootwearfailed; knees sourceV20intact notcorruptV22. Actualcurrenthumanfieldpart_knee9537tri sourceV30. CorrectCalfjointworld±3.9835,.3912,20.74297. PriorcupZrange15.95..23.18misfit. Actualfieldloweruses4x4paletteleathercell(1,0),cloth(0,0). Humanfieldoriginalinventoryreports/field_parts.json NOseparateelbowcomponent; readonlynewreports/v33/ELBOW_SOURCE_SCOPE.json identifiesnearforearmnative/cyborgmeshparts. ElbowsNOTfixed.
New helper scripts/padkit_v33.py nativeSMD/FK/LBS,baryweightsfit<=3bones,properclosedmeshbuilder. RigidwholecupCalf100branchREJECTED: staging/v33_knees(initialplanar) /v33_knees_curved/v33_knees_final. 3footwear-specificshape candidates6720tri eachwithcontouredcup,foampad,twoactualclosedbands,attachedtabs/openframebuckles. RigidCalf cup/foam cannotfollowjointcloth: test reports/v33/final/KNEE_TESTS.json all387FAIL duecupgapupto2+units/foamlayerstretch5+units indeepbend, plus5..8normalsmoothdisagreements. DO NOTINSTALLORPUBLISHASREPAIR. Geometry topology40closedpositivecomponentsPASS; tabsanchorcenters<1e-5 goodbutnotmotionacceptance. Sourceactualrenderer scripts/render_knees_v33.py running/completing process-a31eac4b,logreports/v33/RENDER.log; outputsdesign/v33/qa before/afterofREJECTEDrigidbranch. Don'tcallthesefinal.
Designsweep scripts/analyze_knee_envelope_v33.py plane andanalyze_knee_quadric_v33.py curvedsurface confirmsflatbackingbad. Curvedquadricrestfitcutsfoamthickness. ActualjointSourceValveBipednohelperpatellabone: allCalf rigidgap; consideredSourceproceduralhelpersbutNOTimplemented/fabricated.
New COMPLIANTmoldedcompositecupbranch runningprocess-bfa51c65: scripts/build_knee_flex_v33.py ->staging/v33_knees_flex, reports/v33/flex. Sourcebonesunchanged; nofakeauxbone. Cupfront/backsamegarment-correspondentweights, foamcontactindividuallyfit, 48angular*8radialcupgrid,96x4closedbands,compactcupcenterjoint-.5,height3,width3.16,lugsinsidecupcontour,twobandsabove/belowjoint,webtabs endpointscoincidentwithband. Sourceatlasexistingmouldedcompositematerialcell5 notrigidsteelclaim. Helperguardnormalsonlyatsharpbadaveragedseams, notblanketflat/nocull. Newloopsfield allfootwearcandidate3outputs. Buildfollowedby scripts/test_knee_flex_v33.py (3footwear*3lampass*43poses=387) poses37training+6heldout, densecup/backing/bandcontacts+actualclosedshellandBST; thresholdsunchangedcup(-.02,1.0)foam(-.03,.22)strap(-.03,.30),foamthicknessEuclideanforcompliantshell(.01,1.25),anchor<1e-4. Needreadlogreports/v33/FLEX_BUILD.log/FLEX_TESTS.logandtestresultbeforeclaims. Noresultsatcheckpoint. Rendererforthisbranch scripts/render_knees_flex_v33.py readyNOTRUN ->design/v33/flex_qa.
Architectureplan(notinstalled):keeponefieldQCperidentity; knee bodygroup3matchedfootwearstates+off (defaultshoes matcheslower0). Sourcecannotauto-dependbodygroups: documentmatchingselectionexplicitly, don'tclaimengineauto-switch. Index/QC/validatorneedupdateifverified. CouldshipseparatelyadditiveV33patchrequiringV32toavoidsuperlargecumulativearchive. PreserveV32boots/antenna,allranks/unifications/nativeheads. NeedfinishactualQAandpublishverifiedportionpromptly; noV33packager/publisheryet. Ifnewflexcandidatefailsdon'tpackageasfix.
