"""Publish full cap/QC revision after actual-source previews have been shown.
Do not claim user visual acceptance or native compilation; verify remote ZIP bytes.
"""
from pathlib import Path
import sys,json,os,shutil,subprocess,urllib.request,urllib.parse,hashlib
R=Path('/home/user');sys.path.insert(0,str(R/'scripts'));import publish_v35_final as p
Q=Path('/var/tmp/gr43');D=Q/'release/v35';P=R/'backup/V35_CAPS_NAMED_QC_PUBLICATION.json';assert not P.exists();assert not p.git('status','--porcelain');before=p.git('rev-parse','HEAD');assert p.git('ls-remote','origin','refs/heads/main').split()[0]==before;rec=json.loads((Q/'PACKAGE_VERIFICATION.json').read_text());assert rec['status']=='PASS_READY_FOR_GITHUB_PUBLICATION' and rec['actual_QC_files_renamed']==16 and rec['generic_model_qc_duplicates']==0;Z=Path(rec['archive_temporary_path']);oid=p.sha(Z);size=Z.stat().st_size;assert oid==rec['sha256'] and size==rec['bytes'];assert 'oid sha256:36ae071ce4aea9131fe89f89ad4e06b97296e522b443bc68fcd8d27ea0ef968c' in p.git('show','HEAD:compile/v35/sources_v35.zip')
cache=p.L/'objects'/oid[:2]/oid[2:4]/oid;cache.parent.mkdir(parents=True,exist_ok=True);assert not cache.exists();os.link(Z,cache);C=p.S/'compile/v35'
for name in ['README.md','FINAL_CHANGES.md','FINAL_QA.json','QC_FILENAME_CHANGES.csv','QC_RENAME_AND_FIT_QA.json','CAP_MOUNT_FIT_REPORT.json','CAPS_AND_MOUNTS_PREVIEW.html','FINAL_PREVIEW.jpg','paths.csv','names.csv','index.json','manifest.json','compile_all.py','MODELNAME_CHANGES.csv','MODELNAME_QA.json','SOURCE_VALIDATION.json','SOURCE_VALIDATION.log']:
 shutil.copyfile(D/name,C/name)
public={k:v for k,v in rec.items() if k!='archive_temporary_path'}
for name in ['PACKAGE_VERIFICATION.json','FINAL_PACKAGE_VERIFICATION.json','BUILD_REPORT.json']:(C/name).write_text(json.dumps(public,indent=2)+'\n')
(C/'QA_REPORT.json').write_bytes((D/'FINAL_QA.json').read_bytes());shutil.copyfile(Q/'FINAL_DELIVERED_VALIDATOR.log',C/'FINAL_DELIVERED_VALIDATOR.log');(C/'SHA256SUMS.txt').write_text(oid+'  sources_v35.zip\n');(C/'sources_v35.zip').write_text('version https://git-lfs.github.com/spec/v1\noid sha256:'+oid+'\nsize '+str(size)+'\n')
scripts=['fit_v35_caps_mount_trials.py','preview_v35_caps_mount_fit.py','diagnose_caps_holster_v35.py','stage_v35_fitted_caps_named_qcs.py','package_v35_caps_named_qcs.py','publish_v35_caps_named_qcs.py']
for name in scripts:shutil.copyfile(R/'scripts'/name,p.S/'scripts'/name)
intro='''# V35 — индивидуальная посадка фуражек и названия самих QC

**[Скачать актуальный полный sources_v35.zip](compile/v35/sources_v35.zip)** · [Все новые имена QC](compile/v35/QC_FILENAME_CHANGES.csv) · [До/после — HTML скачать и открыть](compile/v35/CAPS_AND_MOUNTS_PREVIEW.html)

Фуражки male_07 и male_09 посажены отдельно (повседневная/парадная, все4ведомства). male_04 не менялся. Две задние петли закрытой кобуры подогнаны к корпусу без сдвига всей кобуры или клапана; отдельный видимый меш пистолета не выявлен — не выдаём это за подгонку скрытого оружия. Реальные16QC переименованы: m07_sec_svc.qc, m09_fg_svc.qc и аналогичные; киборг cyb_core_unified.qc. Старых дубликатов model.qc нет. Все QC внутри побайтно прежние, читаемые выходные MDL сохранены; index/пути/runner обновлены, включая хеш QC в квитанции сборки.

Полный обычный архив, старые поставки не нужны. Все262VTF с исправлениями NoMIP/NoLOD сохранены. 16/16 наборов прошли проверки входов и хешей. Сравнительные Blender-рендеры показаны; пользовательская визуальная приёмка пока НЕ получена. **Нативный StudioMDL/игра НЕ запускались**, известные ограничения сохраняются. Материалы устанавливать в реальную папку игры по README.

Размер '''+str(size)+'''байт. SHA-256 `'''+oid+'''`.

---

## Предыдущие сводки

''';(p.S/'README.md').write_text(intro+(p.S/'README.md').read_text());p.git('add','--sparse','README.md','compile/v35',*['scripts/'+x for x in scripts]);p.git('commit','-m','V35 full sources: fit male07 male09 caps independently; seat holster rear loops; rename all actual QC files and fix compiler receipt paths');commit=p.git('rev-parse','HEAD');(Q/'PUBLISH_PROGRESS.json').write_text(json.dumps({'archive_commit':commit,'phase':'COMMITTED_BEFORE_PUSH','sha256':oid},indent=2)+'\n');p.git('push','origin','main');assert p.git('ls-remote','origin','refs/heads/main').split()[0]==commit
ap=subprocess.run(p.SSH+['git@ssh.github.com','git-lfs-authenticate',p.REPO+'.git','download'],env=p.env,capture_output=True,text=True,check=True);auth=json.loads(ap.stdout);href=auth['href'].rstrip('/');assert href in {'https://lfs.github.com/'+p.REPO,'https://github.com/'+p.REPO+'.git/info/lfs'};headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});body=json.dumps({'operation':'download','transfers':['basic'],'objects':[{'oid':oid,'size':size}]}).encode()
with urllib.request.urlopen(urllib.request.Request(href+'/objects/batch',data=body,headers=headers,method='POST'),timeout=90) as f:batch=json.load(f)
obj=batch['objects'][0];assert obj['oid']==oid and not obj.get('error');action=obj['actions']['download'];u=urllib.parse.urlparse(action['href']);assert u.scheme=='https' and (u.hostname in ['github.com','lfs.github.com'] or any(u.hostname.endswith(s) for s in ['.githubusercontent.com','.github.com','.blob.core.windows.net','.amazonaws.com']));h=hashlib.sha256();count=0
with urllib.request.urlopen(urllib.request.Request(action['href'],headers=action.get('header',{})),timeout=240) as f:
 for block in iter(lambda:f.read(1024*1024),b''):count+=len(block);h.update(block)
assert h.hexdigest()==oid and count==size and not p.git('status','--porcelain');state={**public,'published':True,'archive_commit':commit,'archive_url':'https://github.com/'+p.REPO+'/blob/'+commit+'/compile/v35/sources_v35.zip','remote_LFS_full_archive_hash_verified':True,'user_visual_approval_pending':True};P.write_text(json.dumps(state,indent=2)+'\n')
note='''## LATEST — INDIVIDUAL CAPS + ACTUAL QC FILENAMES FULL ARCHIVE PUBLISHED/VERIFIED

Active request addressed: individually fit both cap_of/cap_pa for m07/m09 across4svcdepartments(16SMD); m04capsunchanged. Fit measured to independent head upper crosssections with forehead correctionm07. SameZshifts m07-.42990338SU,m09-.219365108SU; m07scaleXY1.02313006/1.04383417,shiftXY-.09067726/.17475187; m09scaleXY1.14006144/.99782115,shiftXY-.03387878/.07062696. Metalbadge rigidshift(notstretched),allrig/weights/UV/material/triangleindicespreserved. Preview actual-sourcecomparisons shown via present_file previews/v35_caps_qc/comparison.html BEFOREpackaging/publication. UservisualapprovalNOTyetreceived. Do not claimaccepted.

Screenshot /home/user/uploads/20261215194937_1.jpg isolatedstand-offmatchesrearholstermountingloopscomponents8/12,notseparatelyidentifiedpistolmesh. Corrected14attachmentvertices togap.008SU(.2032mm),compressedloopstand-offto30%,12svcholsterSMD,96/548faceschanged. Mainholsterbody/flap/allothercomponentsEXACT;acceptedwholeholsterpositionnotmoved. Be precise: no independentlyidentifiedvisiblegunmesh; notclaimhiddenpistolfitted. Previousacceptedhorizontaland+4mmplacementpreserved.

Every16actualQCfilerenamed(m04/m07/m09_{army/fg/orpo/sec}_svc;army_fld;cyb_core_unified.qc). No genericmodel.qcdups;QCcontentbyteexactincludingexistingreadablem4/m7/m9MDLnames. indexlocal_files,paths,names,currentdocs/reportsupdated. Criticalhiddenrunnerbugfixed compile_all.py qc_sha256=input_hashes[qc.name] (notmodel.qc). dry-run16inclknownblockedPASS. 16/16validator+hashPASS;262VTFzeroerrorsandbyteexactpreviousfix,482VMT/646otherSMD/16VRD_VTAunchanged. Cybgeometry/chestplateuntouched. NativeStudioMDL/gameNOTRUN.

NewFULLarchive '''+str(size)+'''bytes,'''+str(rec['archive_members'])+'''members,SHA256 '''+oid+'''
URL '''+state['archive_url']+'''
Archivecommit '''+commit+''';actualremoteLFSfullbyteshashverified. CompleteordinaryarchiveNOTpatch. Revisionindividual_caps_named_qc_mounts_fit1,root /var/tmp/gr43/release/v35,ZIP/var/tmp/gr43/sources_v35.zip. Oldgr42baselineindependentlyverifiedimmutableagainstpublished36ae071c…ZIP. Receiptsbackup/V35_CAPS_NAMED_QC_PUBLICATION.json;handoffbackup/V35_CAPS_NAMED_QC_HANDOFF.json. Currentmetadata compile/v35 inclQC_FILENAME_CHANGES.csv,CAP_MOUNT_FIT_REPORT.json,QC_RENAME_AND_FIT_QA.json,CAPS_AND_MOUNTS_PREVIEW.html. Persistent8comparisonJPG+HTML previews/v35_caps_qc/. Trials/components+allrawrenders/var/tmp/gr43. Staging/package/publishscriptsfinishedone-shotDONOTRERUN.

Maintainallpreviousapprovals:clothB,holsterinward/+4mm,glasses3styles/fit2,right-armbandscolorslogos/bodygroupindices,cyborgchestplatelocked. All262VTFpriorNoMIP/NoLODfixpreserved. Usermustinstallactualgame/materials beforecompile. ModernGMod64materialcapneeded(max39). Awaituservisualreview/newnativecompilefeedback.

---

'''
for name in ['GROENNERLAND_MEMORY.md','toolchain/NEXT_AGENT.md','USER_QC_RULES.md']:
 file=R/name;file.write_text(note+file.read_text());shutil.copyfile(file,p.S/name)
shutil.copyfile(P,p.S/'backup'/P.name);p.git('add','--sparse','GROENNERLAND_MEMORY.md','toolchain/NEXT_AGENT.md','USER_QC_RULES.md','backup/'+P.name);p.git('commit','-m','Record verified full cap-fit named-QC source delivery; user visual review and native compiler acceptance remain pending');meta=p.git('rev-parse','HEAD');p.git('push','origin','main');assert p.git('ls-remote','origin','refs/heads/main').split()[0]==meta and not p.git('status','--porcelain');(R/'backup/V35_CAPS_NAMED_QC_HANDOFF.json').write_text(json.dumps({'archive_commit':commit,'metadata_commit':meta,'remote_main_verified':True,'archive_sha256':oid},indent=2)+'\n');print('CAPS_NAMED_QCS_PUBLISHED_FULL_ARCHIVE_REMOTE_VERIFIED',commit,meta,oid,flush=True)
