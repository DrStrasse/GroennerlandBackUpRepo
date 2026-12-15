"""Publish full revision with the authoritative user holster.
Do not claim user visual acceptance or native compilation; verify remote ZIP bytes.
"""
from pathlib import Path
import sys,json,os,shutil,subprocess,urllib.request,urllib.parse,hashlib
R=Path('/home/user');sys.path.insert(0,str(R/'scripts'));import publish_v35_final as p
Q=Path('/var/tmp/gr44');D=Q/'release/v35';P=R/'backup/V35_USER_HOLSTER_PUBLICATION.json';assert not P.exists();assert not p.git('status','--porcelain');before=p.git('rev-parse','HEAD');assert p.git('ls-remote','origin','refs/heads/main').split()[0]==before;rec=json.loads((Q/'PACKAGE_VERIFICATION.json').read_text());assert rec['status']=='PASS_READY_FOR_GITHUB_PUBLICATION' and rec['user_holster_replacements']==12 and rec['all_user_vertex_tokens_exact_in_every_target'];Z=Path(rec['archive_temporary_path']);oid=p.sha(Z);size=Z.stat().st_size;assert oid==rec['sha256'] and size==rec['bytes'];assert 'oid sha256:b45b2e11fa503543ee43a74b6671da613faa0cff9de5e972e366c5c0f60e3f27' in p.git('show','HEAD:compile/v35/sources_v35.zip')
cache=p.L/'objects'/oid[:2]/oid[2:4]/oid;cache.parent.mkdir(parents=True,exist_ok=True);assert not cache.exists();os.link(Z,cache);C=p.S/'compile/v35'
for name in ['README.md','FINAL_CHANGES.md','FINAL_QA.json','USER_HOLSTER_PROVENANCE.json','QC_FILENAME_CHANGES.csv','QC_RENAME_AND_FIT_QA.json','CAP_MOUNT_FIT_REPORT.json','CAPS_AND_MOUNTS_PREVIEW.html','FINAL_PREVIEW.jpg','paths.csv','names.csv','index.json','manifest.json','compile_all.py','MODELNAME_CHANGES.csv','MODELNAME_QA.json','SOURCE_VALIDATION.json','SOURCE_VALIDATION.log']:
 shutil.copyfile(D/name,C/name)
public={k:v for k,v in rec.items() if k!='archive_temporary_path'}
for name in ['PACKAGE_VERIFICATION.json','FINAL_PACKAGE_VERIFICATION.json','BUILD_REPORT.json']:(C/name).write_text(json.dumps(public,indent=2)+'\n')
(C/'QA_REPORT.json').write_bytes((D/'FINAL_QA.json').read_bytes());shutil.copyfile(Q/'FINAL_DELIVERED_VALIDATION.log',C/'FINAL_DELIVERED_VALIDATOR.log');(C/'SHA256SUMS.txt').write_text(oid+'  sources_v35.zip\n');(C/'sources_v35.zip').write_text('version https://git-lfs.github.com/spec/v1\noid sha256:'+oid+'\nsize '+str(size)+'\n')
scripts=['apply_user_holster_v35.py','publish_v35_user_holster.py']
for name in scripts:shutil.copyfile(R/'scripts'/name,p.S/'scripts'/name)
for name in ['holster.7z','holster.smd','PROVENANCE.json']:
 target=p.S/'source_assets/user_holster'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(R/'source_assets/user_holster'/name,target)
intro="""# V35 — исправленная пользователем кобура

**[Скачать актуальный полный sources_v35.zip](compile/v35/sources_v35.zip)** · [Эталон и все12замен](compile/v35/USER_HOLSTER_PROVENANCE.json)

Пользовательский `holster.smd` из `holster.7z` теперь эталон. Установлен во все12актуальных комплектов без изменения геометрии, положения, UV, нормалей и весов. Мои прежние правки кобуры полностью заменены. Только совместимость: существующий заголовок скелета и имя материала каждого целевого комплекта сохранены. Цепочка bind реально используемой кости совпадает с пользовательским экспортом. Оригиналы без изменений сохранены в `source_assets/user_holster/`, а также в `reference/user_holster/` внутри полного архива.

Посадка фуражек07/09, именованные16QC, тканьB, очки, повязки, плита киборга и все262VTF — без изменений. 16/16 проверок исходников и хешей пройдены. Полный самостоятельный архив, не патч. Нативный StudioMDL/игра здесь НЕ запускались; известные ограничения остаются.

Размер {SIZE} байт. SHA-256 `{OID}`.

---

## Предыдущие сводки (старые правки кобуры заменены)

""";intro=intro.replace('{SIZE}',str(size)).replace('{OID}',oid);(p.S/'README.md').write_text(intro+(p.S/'README.md').read_text());p.git('add','--sparse','README.md','compile/v35','source_assets/user_holster',*['scripts/'+x for x in scripts]);p.git('commit','-m','V35 full sources: install user-corrected holster geometry in all twelve sets; preserve canonical original and provenance');commit=p.git('rev-parse','HEAD');(Q/'PUBLISH_PROGRESS.json').write_text(json.dumps({'archive_commit':commit,'phase':'COMMITTED_BEFORE_PUSH','sha256':oid},indent=2)+'\n');p.git('push','origin','main');assert p.git('ls-remote','origin','refs/heads/main').split()[0]==commit
ap=subprocess.run(p.SSH+['git@ssh.github.com','git-lfs-authenticate',p.REPO+'.git','download'],env=p.env,capture_output=True,text=True,check=True);auth=json.loads(ap.stdout);href=auth['href'].rstrip('/');assert href in {'https://lfs.github.com/'+p.REPO,'https://github.com/'+p.REPO+'.git/info/lfs'};headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});body=json.dumps({'operation':'download','transfers':['basic'],'objects':[{'oid':oid,'size':size}]}).encode()
with urllib.request.urlopen(urllib.request.Request(href+'/objects/batch',data=body,headers=headers,method='POST'),timeout=90) as f:batch=json.load(f)
obj=batch['objects'][0];assert obj['oid']==oid and not obj.get('error');action=obj['actions']['download'];u=urllib.parse.urlparse(action['href']);assert u.scheme=='https' and (u.hostname in ['github.com','lfs.github.com'] or any(u.hostname.endswith(s) for s in ['.githubusercontent.com','.github.com','.blob.core.windows.net','.amazonaws.com']));h=hashlib.sha256();count=0
with urllib.request.urlopen(urllib.request.Request(action['href'],headers=action.get('header',{})),timeout=240) as f:
 for block in iter(lambda:f.read(1024*1024),b''):count+=len(block);h.update(block)
assert h.hexdigest()==oid and count==size and not p.git('status','--porcelain');state={**public,'published':True,'archive_commit':commit,'archive_url':'https://github.com/'+p.REPO+'/blob/'+commit+'/compile/v35/sources_v35.zip','remote_LFS_full_archive_hash_verified':True};P.write_text(json.dumps(state,indent=2)+'\n')
note='''## LATEST — AUTHORITATIVE USER HOLSTER INSTALLED AND PUBLISHED

User rejected assistant holster interpretation/loop edit: "Я сам исправлю кобуру. Я уже всё поправил... Ты просто не то делал." User specifically directed find their 7zip, remember it and replace ALL current holster.smd. GitHub upload had failed; user supplied Drive URL https://drive.google.com/file/d/15OCSoGwGDvfjZ9JuUgSmiCcW4haZ2sWr/view. Drive get_file/download_file succeeded: holster.7z 14385B SHA256ca275fdf5390f36a6c181cde867cf718ef890392496190ca889b7c7fd8955d2e, sole member holster.smd169716B SHA2567db494838d05a92353e1707d845828ddb8ff3c99d5e2e83b98eea1ef010bf9c8,548triangles. This is THE CANONICAL USER HOLSTER. No geometry edits, no fitting/translation/rotation/scaling, no normal/UV/weight changes. Never rerun assistant old holster-loop/inward/4mm builders over it. Latest user shape/position overrides old holster approvals/assistant fixes.

All12active modelsrc/h/{m04,m07,m09}/{army,fg,orpo,sec}/svc/holster.smd replaced with EXACT user vertex lines/triangleorder. ONLYcompatibility adaptation: original target nodes/skeleton header byteexact retained and sole m04_fg_s_pal material renamed to each preexisting targetmaterial. User nodes/parents identical; export unusedbones showtinyroundtripdrift, but allverticesrigidweightedtoSpine bone1 and entireancestorchain{0,1}BINDSEXACTvsuserexport. Therefore no retarget/coordinatechangesneeded/applied. Forfgm04same material unchanged. Detailedperfilehashes/userpayloadhash andprovenancein USER_HOLSTER_PROVENANCE.json. User told this technical adaptationbeforeapplying. Original7z+SMDrawbyteexact preserved persistent source_assets/user_holster/{holster.7z,holster.smd,PROVENANCE.json},publishedsamepath,andincompleteZIPreference/user_holster/{holster.7z,holster.smd}. Driveoriginalalso/home/user/google_drive/holster.7z. Historicalpublishedarchiveskeptimmutable,notrewritten.

ALLotherQC/SMD/VTF/VMT/VTA/VRDexactpreviousgr43. Preservefittedcaps07/09,16actualdescriptiveQCnamesandrunnerfix,clothB,glassesfit2/rightarmbands,lockedcyborgplate. OldCAP_MOUNT_FIT_REPORT/QC_RENAME_AND_FIT_QA markedholsterresultssuperseded;oldholstercomparisonpanelsremovedfromcurrentgallery,capcomparisonsretained. 16/16source+hashvalidationPASS,262VTFzeroerrors,allZIPmembersindependentlyhashed;oldgr43sourceindependentlyverifiedimmutableagainstb45b…ZIP. NativeStudioMDL/gameNOTRUN.

NEWFULLarchive '''+str(size)+'''bytes,'''+str(rec['archive_members'])+'''members,SHA256 '''+oid+'''
URL '''+state['archive_url']+'''
Archivecommit '''+commit+''';actualremoteLFSfullarchivebyteshashverified. Root /var/tmp/gr44/release/v35,ZIP/var/tmp/gr44/sources_v35.zip,revisionuser_corrected_holster_authoritative1. Receiptsbackup/V35_USER_HOLSTER_PUBLICATION.jsonandV35_USER_HOLSTER_HANDOFF.json. scripts/apply_user_holster_v35.pyandpublish_v35_user_holster.pyFINISHEDONE-SHOT,DONOTRERUN. Newcompleteordinaryselfcontainedarchive,NOTpatch. Usermanualholstercorrectionauthoritativeandlocked,nofurthershapeeditsunlessasked. Usermuststillinstallrealgame/materialswhenneeded;modernGMod64materialcapneededmax39;knownruntimeissuesremain.

---

'''
for name in ['GROENNERLAND_MEMORY.md','toolchain/NEXT_AGENT.md','USER_QC_RULES.md']:
 file=R/name;file.write_text(note+file.read_text());shutil.copyfile(file,p.S/name)
shutil.copyfile(P,p.S/'backup'/P.name)
pending=R/'backup/USER_HOLSTER_REPLACEMENT_PENDING.json';pending.write_text(json.dumps({'status':'RESOLVED_APPLIED_PUBLISHED','provenance':'source_assets/user_holster/PROVENANCE.json','receipt':'backup/V35_USER_HOLSTER_PUBLICATION.json','replacements':12},indent=2)+'\n')
p.git('add','--sparse','GROENNERLAND_MEMORY.md','toolchain/NEXT_AGENT.md','USER_QC_RULES.md','backup/'+P.name);p.git('commit','-m','Remember canonical user-corrected holster and verified complete release; never reapply assistant geometry edits');meta=p.git('rev-parse','HEAD');p.git('push','origin','main');assert p.git('ls-remote','origin','refs/heads/main').split()[0]==meta and not p.git('status','--porcelain');(R/'backup/V35_USER_HOLSTER_HANDOFF.json').write_text(json.dumps({'archive_commit':commit,'metadata_commit':meta,'remote_main_verified':True,'archive_sha256':oid},indent=2)+'\n');print('USER_HOLSTER_PUBLISHED_FULL_ARCHIVE_REMOTE_VERIFIED',commit,meta,oid,flush=True)
