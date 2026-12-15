"""Publish first geometric blockout to a NEW branch, leave main/releases intact."""
from pathlib import Path
import sys,json,shutil,hashlib,subprocess,urllib.request,urllib.parse
R=Path('/home/user');sys.path.insert(0,str(R/'scripts'));import publish_v35_final as p
B='props/cyberpunk-monorail-v01';Q=Path('/var/tmp/gr_train_v01');C=R/'projects/cyberpunk_monorail';P=R/'backup/CYBERPUNK_MONORAIL_V01_PUBLICATION.json';assert not P.exists();assert not p.git('status','--porcelain');before=p.git('rev-parse','HEAD');assert before==p.git('ls-remote','origin','refs/heads/main').split()[0];assert not p.git('ls-remote','origin','refs/heads/'+B);p.git('switch','-c',B);dest=p.S/'projects/cyberpunk_monorail';dest.mkdir(parents=True,exist_ok=True)
for f in C.iterdir():
 if f.is_file():shutil.copyfile(f,dest/f.name)
(dest/'renders').mkdir(exist_ok=True)
for f in (Q/'renders').glob('*.jpg'):shutil.copyfile(f,dest/'renders'/f.name)
refs=json.loads((C/'REFERENCE_MANIFEST.json').read_text());(dest/'references').mkdir(exist_ok=True)
for row in refs['references']:
 f=R/row['file'];assert p.sha(f)==row['sha256'];shutil.copyfile(f,dest/'references'/f.name)
for name in ['blockout_cyberpunk_monorail_v01.py','publish_cyberpunk_monorail_blockout_v01.py']:shutil.copyfile(R/'scripts'/name,p.S/'scripts'/name)
readme='''# Киберпанковский монорельсовый поезд · блокинг V01

**НЕ готовый аддон, НЕ утверждённый финальный дизайн.** Первый объёмный черновик по шести пользовательским референсам.

- [Общий вид](renders/01_locomotive_assembly.jpg)
- [Профиль](renders/02_side_elevation.jpg)
- [Посадка на балку](renders/03_front_guideway_fit.jpg)
- [Простой интерьер кабины](renders/04_cab_interior.jpg)
- [Отдельная инфраструктура](renders/05_independent_infrastructure.jpg)
- [Blender-исходник](cyberpunk_monorail_blockout_v01.blend)
- [Требования и предложенные размеры](BRIEF_V01.md)
- [QA и разделение объектов](BLOCKOUT_QA.json)

Локомотив, балка без опоры, балка с опорой, сигнал, релейный шкаф и коробка — **шесть независимых исходных коллекций с собственными origin**. Совместная сцена использует только экземпляры коллекций для примерки. Путь не включён в геометрию локомотива. Кабина с реальным входным проёмом и полом; материалы/стекло/пульты пока условные. Вагонов пока нет — будут отдельными пропами.

В .blend единицы в метрах, origin локомотива и пути — уровень верха балки. Для будущего Source-экспорта предусмотрен явный перевод1м=39.37007874SU. Проверка поверхностных пересечений локомотива и прямой балки в трёх положениях дала0пересечений; это НЕ проверка VPhysics.

В этой итерации нет окончательных UV/VTF/VMT, LOD, игровых коллизий, QC/SMD для компиляции. Они делаются после согласования силуэта. StudioMDL и игра НЕ запускались. Не смешивать этот проект с предыдущими персонажами/кобурой/эмблемами: они не изменены.
''';(dest/'README.md').write_text(readme)
p.git('add','--sparse','projects/cyberpunk_monorail','scripts/blockout_cyberpunk_monorail_v01.py','scripts/publish_cyberpunk_monorail_blockout_v01.py');p.git('commit','-m','Start separate cyberpunk monorail project: actual locomotive cab and six independent infrastructure blockouts; reference manifest and real renders');commit=p.git('rev-parse','HEAD');p.git('push','-u','origin',B);assert p.git('ls-remote','origin','refs/heads/'+B).split()[0]==commit;assert p.git('ls-remote','origin','refs/heads/main').split()[0]==before
# Independently download the published Blender LFS object and check its real bytes.
blend=C/'cyberpunk_monorail_blockout_v01.blend';oid=p.sha(blend);size=blend.stat().st_size;assert 'oid sha256:'+oid in p.git('show','HEAD:projects/cyberpunk_monorail/'+blend.name)
a=subprocess.run(p.SSH+['git@ssh.github.com','git-lfs-authenticate',p.REPO+'.git','download'],env=p.env,capture_output=True,text=True,check=True);auth=json.loads(a.stdout);href=auth['href'].rstrip('/');assert href in {'https://lfs.github.com/'+p.REPO,'https://github.com/'+p.REPO+'.git/info/lfs'};headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});payload=json.dumps({'operation':'download','transfers':['basic'],'objects':[{'oid':oid,'size':size}]}).encode()
with urllib.request.urlopen(urllib.request.Request(href+'/objects/batch',data=payload,headers=headers,method='POST'),timeout=60) as f:obj=json.load(f)['objects'][0]
assert not obj.get('error');action=obj['actions']['download'];u=urllib.parse.urlparse(action['href']);assert u.scheme=='https' and (u.hostname in ['github.com','lfs.github.com'] or any(u.hostname.endswith(s) for s in ['.githubusercontent.com','.github.com','.blob.core.windows.net','.amazonaws.com']))
with urllib.request.urlopen(urllib.request.Request(action['href'],headers=action.get('header',{})),timeout=90) as f:raw=f.read()
assert len(raw)==size and hashlib.sha256(raw).hexdigest()==oid
state={'project':'cyberpunk_monorail','iteration':'V01_BLOCKOUT_PENDING_VISUAL_REVIEW','repository':p.REPO,'branch':B,'commit':commit,'github_read_and_write_verified':True,'main_branch_unchanged':before,'project_url':'https://github.com/'+p.REPO+'/tree/'+commit+'/projects/cyberpunk_monorail','blend_url':'https://github.com/'+p.REPO+'/blob/'+commit+'/projects/cyberpunk_monorail/'+blend.name,'blend_sha256':oid,'remote_actual_blend_bytes_verified':True,'independent_prop_collections':6,'loco_track_and_future_wagons_must_stay_separate':True,'cab_access_required':True,'native_compiler_executed':False,'game_executed':False};P.write_text(json.dumps(state,indent=2)+'\n')
note='''## ACTIVE NEW PROJECT — CYBERPUNK MONORAIL TRAIN V01 BLOCKOUT

GitHub SSH access was temporarily denied; supplied EXISTING PUBLIC key only, userrestoreddeploykey. SSH read,pushdryrunthenactualNEWbranchpushpassed. RepoDrStrasse/GroennerlandBackUpRepo. Newbranch '''+B+''' committed '''+commit+''';remoteheadverified,mainunchangedat '''+before+'''. WorktreeNOWONNEWTRAINBRANCH. Do not forcepush/switch blindly. Receiptbackup/CYBERPUNK_MONORAIL_V01_PUBLICATION.json.

User supplied6refs uploads/alex-nice-001-train-ba-sm.jpg,henry-chervenka-4884-snow.jpg,igor-poberezhnyuk-2.webp,martin-sabran-msabran-maglevtrainprague-conceptresearch2.jpg,occultart-_-2022-10-27-20-12-36-epic-pen-content-surface-display1-copy.jpg,stefano-federico-station-street-1b.jpg. WantsHUGEintimidatingBEAUTIFULcyberpunkhybridBigBoy+diesel/electric,NOTordinarytrainorpairedrails,notnecessarilyultradetailed. Needlocomotive,tworailpropvariantswith/withoutpiers,signals,junctionboxes,relaycabinets;wagons/freightplatformslater. Askedclarifiers:userEXPLICITCORRECTION locomotiveabovemonorailbutLOCO/BEAM/WAGONSARESEPARATEPROPS,neverincludebeamintolocomotive. Userchoseaccessiblecabwithdoorfloor/simpleinterior(machinecompartmentnotrequestedwalkable).

BuiltactualBlenderblockout(notAIimage)andrendered5views. WorkingtitleGR-M1ColossusNOTapproved. LongroundedtwoenergymachineryblocksfromBigBoy,sectionalradiators/sidepipes,frontarmormask/louvres,4guidedpowercassettesencirclingbeam,actualcabbehindwith2seatsconsolesfloorandopenentry. Sixsourcecollectionsidentityroots,assemblyONLYcollectioninstances. Rail2.0mwide1.8mdeep,module12m,withpierheight8m. Locobody~32mL6.5mW7mHABOVEguideway—ALLPROVISIONAL,NOTUSERAPPROVEDDIMENSIONS. OriginZrailrunningtop,+Xtravel,+Zup,BLENDERINMETRES;futureSourceconvert39.37007874SU/m. ActualsurfacetriangleBVHtestloco-vsbeam3positionszerooverlaps,NOTVPhysicsacceptance. Cablayout/dooropeningtrue;glazing/materials/controlssimpleplaceholders. NofinalUV,VTF,VMT,LOD,collision,QCs/SMDyet—awaitsilhouetteapprovalbeforefinalpipeline. NativeStudioMDL/gameNOTRUN. Donotdescribeascompile-readyaddon. Renderslookrough/lowdetailbydesign,onlyfirstmass/architecturestudy.

Persistentproject /home/user/projects/cyberpunk_monorail has BRIEF_V01.md,REFERENCE_MANIFEST.json,BLOCKOUT_QA.json,preview_v01.html,selfcontainedinlineimages~594KB,andcompressedBLEND236978B. Rawsource/renders/var/tmp/gr_train_v01;script scripts/blockout_cyberpunk_monorail_v01.py(finished),publishscriptfinishedoneshotdonotrerun. Present_filepreview_v01.htmlshownuser. Source '''+state['project_url']+'''. ActualremoteLFSblendbyteshashverifiedSHA '''+oid+'''. CharacterV35,usercanonicalholster,emblemaddonarchivesUNCHANGED. PrioruserholsterislockedDONOTEDIT. Newtrainprojectseparatebranchsopriorusernativecharacterchecksnotdisrupted.

Awaituserfeedbackonblockoutsilhouette/overallstyle. Nextrefineformbasedfeedbackthenbuildactualseparatecompilepropswithproperwalkablecollisioncabandmaterials/LODs/QCs. Donotstartwagonsbeforeuserrefs/types. Homefilesystem~0.7MBfree(!);keepfuturelargeoutputs/var/tmpandGitHubLFS,avoidduplicatingrenders/referenceattachmentslocally. Sharedborrowedgitobjectsdonotdelete.

---

'''
for name in ['GROENNERLAND_MEMORY.md','toolchain/NEXT_AGENT.md']:
 f=R/name;f.write_text(note+f.read_text());shutil.copyfile(f,p.S/name)
shutil.copyfile(P,p.S/'backup'/P.name);p.git('add','--sparse','GROENNERLAND_MEMORY.md','toolchain/NEXT_AGENT.md','backup/'+P.name);p.git('commit','-m','Record separate-prop train requirements and verified first blockout branch; visual review pending');meta=p.git('rev-parse','HEAD');p.git('push','origin',B);assert p.git('ls-remote','origin','refs/heads/'+B).split()[0]==meta;assert not p.git('status','--porcelain');print('TRAIN_BLOCKOUT_PUBLISHED',commit,meta,flush=True)
