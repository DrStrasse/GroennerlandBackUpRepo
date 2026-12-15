"""Publish FOUR independent prop source addons to NEW paths only.
Never modifies compile/v35 or its source archive. Verify every remote ZIP byte.
"""
from pathlib import Path
import sys,json,os,shutil,subprocess,urllib.request,urllib.parse,hashlib
R=Path('/home/user');sys.path.insert(0,str(R/'scripts'));import publish_v35_final as p
Q=Path('/var/tmp/gr_emblems_v1');P=R/'backup/DEPARTMENT_EMBLEM_PROPS_V1_PUBLICATION.json';assert not P.exists();assert not p.git('status','--porcelain');before=p.git('rev-parse','HEAD');assert p.git('ls-remote','origin','refs/heads/main').split()[0]==before;oldcharacterpointer=p.git('show','HEAD:compile/v35/sources_v35.zip');assert '5d7b734b1455c61c418574f70f6b91cac7e05540854406d92e18b3f521348528' in oldcharacterpointer
package=json.loads((Q/'PACKAGE_VERIFICATION.json').read_text());assert package['status']=='PASS_FOUR_SOURCE_ADDONS' and len(package['addons'])==4;C=p.S/'compile/emblems/v1';C.mkdir(parents=True,exist_ok=True);objects=[]
for row in package['addons']:
 archive=Path(row['archive']);oid=p.sha(archive);size=archive.stat().st_size;assert oid==row['sha256'] and size==row['bytes'];cache=p.L/'objects'/oid[:2]/oid[2:4]/oid;cache.parent.mkdir(parents=True,exist_ok=True)
 if not cache.exists():os.link(archive,cache)
 else:assert p.sha(cache)==oid
 (C/archive.name).write_text('version https://git-lfs.github.com/spec/v1\noid sha256:'+oid+'\nsize '+str(size)+'\n');D=Q/'packages'/row['addon'];target=C/row['department'];target.mkdir(exist_ok=True)
 for name in ['README_RU.md','SOURCE_QA.json','EMBLEM_SOURCE_REPORT.json','build_index.json','source_manifest.json','build.py','addon.json']:shutil.copyfile(D/name,target/name)
 objects.append({'oid':oid,'size':size})
for name in ['EMBLEM_PROJECT_REPORT.json','PACKAGE_VERIFICATION.json']:shutil.copyfile(Q/name,C/name)
for name in ['build_department_emblem_props_v1.py','preview_department_emblem_props_v1.py','package_department_emblem_props_v1.py','emblem_addon_build_tool.py','publish_department_emblem_props_v1.py']:shutil.copyfile(R/'scripts'/name,p.S/'scripts'/name)
preview=R/'emblem_props_v1';dst=p.S/'previews/department_emblem_props_v1';dst.mkdir(parents=True,exist_ok=True)
for file in preview.iterdir():
 if file.is_file():shutil.copyfile(file,dst/file.name)
readme='''# Отдельные пропы эмблем Groennerland · V1

Четыре самостоятельных аддона, в каждом две модели — 1 и 2м по высоте. Рельеф по исходному альфа-контуру; отдельной прямоугольной подложки нет. Чёрные поля оригинального логотипа сохранены как тёмная эмаль корпуса. Контуры/буквы взяты из исходных изображений, без замены шрифтов и перерисовки. Литые уровни, фаски, закрытая тыльная сторона; три LOD и простая выпуклая коллизия.

| Ведомство | Полный исходный аддон | Инструкция |
|---|---|---|
'''
for row in package['addons']:
 name=Path(row['archive']).name;key=row['department'];readme+='| '+key+' | ['+name+']('+name+') | [Сборка]('+key+'/README_RU.md) |\n'
readme+='''
Архивы **полные и независимые**, без привязки к персонажам V35. Готовых бинарных MDL нет: пользователь компилирует QC своим GMod StudioMDL. Внутри каждого есть SMD/именованныеQC, VMT/VTF с полными mipmap, оригинал логотипа, spawnlist, проверяющий сборщик `build.py`, хеш-манифест и русская инструкция.

[Рендеры реальных SMD — скачать HTML и открыть](../../../previews/department_emblem_props_v1/preview.html). Сначала посмотрите вид под углом и крупный план: это настоящая геометрия, не плоскость с картинкой. Пользовательская визуальная приёмка пока не получена.

**StudioMDL и игра здесь НЕ запускались.** Проверены исходники, замкнутость геометрии, нормали, веса, лимиты вершин, размеры, VTFmipdata, хеши и dry-run всех8QC. Работа нативного компилятора, spawnlist и физики требует вашей проверки. Коллизия намеренно упрощённая оболочка, без пустот между отдельными буквами.

Текущая сборка персонажей V35, её ZIP и пользовательская кобура **не изменены**.
''';(C/'README.md').write_text(readme);root=(p.S/'README.md').read_text();intro='''## Новый отдельный проект — объёмные пропы эмблем

[Четыре независимых исходных аддона FG / ORPO / Gestapo / Комитет, по два размера1и2м](compile/emblems/v1/README.md). [Рендеры реальных SMD](previews/department_emblem_props_v1/preview.html). Настоящий рельеф по оригинальным логотипам, фаски, тыльная сторона, LOD/коллизия. QC для вашей компиляции; нативный StudioMDL/игра здесь не запускались. Персонажи V35 и пользовательская кобура не менялись.

---

''';(p.S/'README.md').write_text(intro+root);p.git('add','--sparse','README.md','compile/emblems/v1','previews/department_emblem_props_v1',*['scripts/'+x for x in ['build_department_emblem_props_v1.py','preview_department_emblem_props_v1.py','package_department_emblem_props_v1.py','emblem_addon_build_tool.py','publish_department_emblem_props_v1.py']]);p.git('commit','-m','Separate project: four department emblem relief prop source addons, 1m and 2m, LODs collision native build tools and source renders; no V35 changes');commit=p.git('rev-parse','HEAD');assert p.git('show','HEAD:compile/v35/sources_v35.zip')==oldcharacterpointer;assert all(not f.startswith('compile/v35/') for f in p.git('diff-tree','--no-commit-id','--name-only','-r',commit).splitlines());p.git('push','origin','main');assert p.git('ls-remote','origin','refs/heads/main').split()[0]==commit
ap=subprocess.run(p.SSH+['git@ssh.github.com','git-lfs-authenticate',p.REPO+'.git','download'],env=p.env,capture_output=True,text=True,check=True);auth=json.loads(ap.stdout);href=auth['href'].rstrip('/');assert href in {'https://lfs.github.com/'+p.REPO,'https://github.com/'+p.REPO+'.git/info/lfs'};headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});body=json.dumps({'operation':'download','transfers':['basic'],'objects':objects}).encode()
with urllib.request.urlopen(urllib.request.Request(href+'/objects/batch',data=body,headers=headers,method='POST'),timeout=90) as f:batch=json.load(f)
for obj in batch['objects']:
 assert not obj.get('error');action=obj['actions']['download'];u=urllib.parse.urlparse(action['href']);assert u.scheme=='https' and (u.hostname in ['github.com','lfs.github.com'] or any(u.hostname.endswith(s) for s in ['.githubusercontent.com','.github.com','.blob.core.windows.net','.amazonaws.com']));h=hashlib.sha256();count=0
 with urllib.request.urlopen(urllib.request.Request(action['href'],headers=action.get('header',{})),timeout=120) as f:
  for block in iter(lambda:f.read(1024*1024),b''):count+=len(block);h.update(block)
 assert h.hexdigest()==obj['oid'] and count==obj['size']
assert not p.git('status','--porcelain');state={'project':'department_emblem_props_v1','published':True,'archive_commit':commit,'remote_all_four_full_ZIP_hashes_verified':True,'character_v35_archive_unchanged':True,'native_compiler_executed':False,'game_executed':False,'user_visual_approval_pending':True,'addons':[]}
for row in package['addons']:state['addons'].append({**{k:v for k,v in row.items() if k!='archive'},'url':'https://github.com/'+p.REPO+'/blob/'+commit+'/compile/emblems/v1/'+Path(row['archive']).name})
P.write_text(json.dumps(state,indent=2)+'\n');note='''## NEW PARALLEL PROJECT — DEPARTMENT EMBLEM PROPS V1, USER VISUAL REVIEW PENDING

User asked to start separate props, not character modifications, using supplied exactlogos. Clarified via ask_user: chose REAL relief following silhouette without addedplaque, BOTH heights100cm/200cm. FourindependentaddonsFG/ORPO/Gestapo/Komitet,8descriptiveQCs. Sourcesuploads/{FG,ORPO,GESTAPO,KOMITET}_LOGO.png originalRGBA900x1700. Originalalphaalreadycontainscorrectcutsilhouette+blackfields; retainedasthecastbody,notaddedrectangularboard. Preserveallletters/logosincludingexactsourceart,noAIredraw/nochangedfonts. Originalimagebyteexactreferenceincluded. AlphaoutlineandRGBinkcontourstracedOpenCV+shapely,LOD0simplify.85px,3LODs. Extrudedsolidswithfrontbevels/closedbacks,layered18/24/29–32mmdepthfor1m;2mwholegeometrydoubled. Faceimageexactcropresampled1024x2048,mappedtomatchingUV;actualcoloredraisedgeometrynotflatdecal. Intentionaloverlappedclosedsolids,allweldedgeincidence2;Tjunctionsrepaired,zero-widthpixelcornercontactsseparated. Singlerootemblem_root,rigidweights. 1SU=2.54cm;front+X/up+Z/originbacklowercenter. Convexcollision40–60trisintentionalapproximateenvelope(noletterhollows),3LODs~15–23k/9–14k/7–12ktri. Metal/enameltwomaterials,RGBA8888VTF7.2fullmips12/7,noNoMIP/NoLOD. Allsourceassetscomplete. SourcechecksallSMDclosed/outwardpositivevolume/normals/weights/height/permaterialuniqueverts<32768,8QC/4dryrun/8VTFpayloadandmips,hashmanifestandallZIPmembersindependentPASS. NativeStudioMDL/gameNOTRUN;noacceptedclaim. StaticpropQC+$collisionmodel,estimatedmass12/72kg,spawnlistnoLua. Userbuild.pyvalidateshashes,installs/verifiesactualgamematerials,compilesQCs,andchecksMDL/VVD/VTXfreshness+checksumplusPHYpresence,copiesoutputsintoadxon. Needsnativeusertestsinclspawnlist,VPhysics,LOD.

Deliverables4independentcompleteZIPs inNEWcompile/emblems/v1/,notcompile/v35. Each4/3/3/3MB,rawsources/var/tmp/gr_emblems_v1/packages,ZIPs/var/tmp/gr_emblems_v1/archives. Publishedarchivecommit '''+commit+''';allfourrealremoteLFSZIPstreamsSHA256verified. Links/hashesreceiptbackup/DEPARTMENT_EMBLEM_PROPS_V1_PUBLICATION.json. MainREADMEnewsectionseparateproject. V35fullarchive5d7b…pointerANDALLcompile/v35filesverifieduntouchedbythiscommit. Latestcharacterreleasecontinuesuserholsterdd8c…gr44;neverrevertuserholster. Userbusytestingcharacters;don'tmixpropassetsintohumanrelease.

RendersactualSMDshownuser via emblem_props_v1/preview.html,also11jpg(front/3quartereach+FGback+2details). Persistentlocalpreviews/QAin/home/user/emblem_props_v1;largeZIPsonGitHub(avoidhome14MBfreespace). NoBlendernative/gameclaim. Firstvisualversionawaituserfeedback. Sourcebuildersscripts/build_department_emblem_props_v1.py,preview_department_emblem_props_v1.py,package_department_emblem_props_v1.py,emblem_addon_build_tool.py,publish_department_emblem_props_v1.py. Buildersone-shotcompletedDONOTRERUNpublishedfolders. Hostshapely/mapbox_earcutdependenciesin/var/tmp/emblem_deps,sys.pathincluded;hostcv2/scipy/PIL/numpyavailable. Blender4.5.9/t2/Cycles650x78014samplesnodenoise;neutralactualsourceimages,notgeneration. Forfuturechangespreserveexactlogosanduserchosenform/sizes. UserdidNOTapproveappearanceyet.

---

'''
for name in ['GROENNERLAND_MEMORY.md','toolchain/NEXT_AGENT.md']:
 file=R/name;file.write_text(note+file.read_text());shutil.copyfile(file,p.S/name)
shutil.copyfile(P,p.S/'backup'/P.name);p.git('add','--sparse','GROENNERLAND_MEMORY.md','toolchain/NEXT_AGENT.md','backup/'+P.name);p.git('commit','-m','Record verified independent emblem prop addons; preserve user holster and separate character release');meta=p.git('rev-parse','HEAD');p.git('push','origin','main');assert p.git('ls-remote','origin','refs/heads/main').split()[0]==meta and not p.git('status','--porcelain');(R/'backup/DEPARTMENT_EMBLEM_PROPS_V1_HANDOFF.json').write_text(json.dumps({'archive_commit':commit,'metadata_commit':meta,'remote_main_verified':True},indent=2)+'\n');print('FOUR_EMBLEM_PROP_ADDONS_PUBLISHED_REMOTE_VERIFIED',commit,meta,flush=True)
