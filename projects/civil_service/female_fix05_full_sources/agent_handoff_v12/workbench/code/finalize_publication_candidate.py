"""Publishable standalone FULL source candidate; known rank-motion failure is explicit.
Rebuild the staged ZIP without duplicate members, replacing changed asset entries.
"""
from pathlib import Path
import sys,json,hashlib,zipfile,copy,shutil,io,subprocess,textwrap
from PIL import Image
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');K=R/'candidate'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(p,text):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_text(text)
def cp(src,dst):
 dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.exists():dst.unlink()
 shutil.copy2(src,dst)
subprocess.run([sys.executable,str(P/'preflight_full_sources.py')],check=True)
subprocess.run([sys.executable,str(P/'prepare_source_docs.py')],check=True)
qa=K/'qa_reports/fix05';qa.mkdir(parents=True,exist_ok=True)
reports=['FINAL_SOURCE_PREFLIGHT.json','FINAL_HEADWEAR_ACCESSORY_DIAGNOSTIC.json','HEAD04_FINAL_ALL_ACCESSORIES_EXACT.json','HEAD04_LOCAL_HEADSET_CLEARANCE.json','HEAD_FINAL_FIT.json','HEAD_FINAL_NORMALS.json','BELT_COMPLETE_GEOMETRY_POSE_AUDIT.json','HOLSTER_MOUNT_PROXIMITY.json','BELT_OWNED_MOUNT_TAB.json','BELT_HARDWARE_PRESERVATION.json','RANK_FULL_FIT.json','RANK_STAR_DETAIL_RESTORATION.json','RANK_STAR_PLATE_CLEARANCE.json','RANK_REPRESENTATIVE_MOTION_AUDIT.json','RANK_CLEARANCE_TRIALS.json','DONOR_RANK_AUDIT.json','LEG_MATERIAL_AUDIT.json','LEG_TONE_TRIAL.json','FITTED_HAIR_VARIANT_UNIQUENESS.json','GENERATOR_FIX05_EXTENSIONS.json','BASELINE_COMPARISON_IMAGE_PROVENANCE.json']
for name in reports:
 assert (P/name).exists(),name
 cp(P/name,qa/name)
pre=json.loads((P/'FINAL_SOURCE_PREFLIGHT.json').read_text());pre['rank_motion_acceptance']='FAILED_SEE_RANK_REPRESENTATIVE_MOTION_AUDIT';pre['overall_release_acceptance']=False
put(K/'PACKAGE_PREFLIGHT.json',json.dumps(pre,indent=2));put(K/'qa_reports/PACKAGE_PREFLIGHT.json',json.dumps(pre,indent=2))
put(qa/'README.md','# Current FIX05 checks\n\nStructural preflight passed; this does NOT mean final release acceptance. RANK_REPRESENTATIVE_MOTION_AUDIT reports real tunic intersections in arm poses. Rank clearance trials were diagnostic only and NOT installed. FINAL_HEADWEAR_ACCESSORY_DIAGNOSTIC retains historical pre-local-patch overlap counts for female04; the added post_local_patch_exact_surface_intersections and HEAD04_FINAL_ALL_ACCESSORIES_EXACT describe the actually installed corrected beret (all six tested accessories zero). BELT_HARDWARE_PRESERVATION refers to the intermediate belt before the additional belt-owned mount; BELT_COMPLETE_GEOMETRY_POSE_AUDIT and HOLSTER_MOUNT_PROXIMITY describe the installed complete belt. No native StudioMDL/GMod tests.\n')
# Inherited review images remain useful ONLY as clearly separated FIX04 history.
history=K/'review/history_fix04';history.mkdir(exist_ok=True)
for p in list((K/'review').iterdir()):
 if p.is_file():p.rename(history/p.name)
put(history/'README.md','# Historical FIX04 renders only\nThese unmodified inherited sheets are NOT FIX05 acceptance evidence. See ../fix05 and the root NATIVE_ACCEPTANCE.json.\n')
rev=K/'review/fix05';rev.mkdir(parents=True,exist_ok=True)
mods=sorted(m['model'] for m in json.loads((K/'MODELS.json').read_text()) if m['department']=='fg');D=R/'head_review';pages=[];imgs={}
def addimg(path,group,maxsize=2400):
 assert path.exists(),str(path)
 dst=rev/group/(path.stem+'.jpg');dst.parent.mkdir(parents=True,exist_ok=True)
 if str(dst) not in imgs:
  im=Image.open(path).convert('RGB');im.thumbnail((maxsize,maxsize));im.save(dst,quality=88,optimize=True);imgs[str(dst)]=True
 return dst
for ident in mods:
 prefix='finished_local' if ident=='female_04' else 'tailtilt' if ident=='female_rochelle' else 'monotonic'
 for views in [('front','side'),('back','top')]:
  pictures=[]
  for view in views:
   pictures.append(('FIX04 / '+view,addimg(D/f'before_{ident}_{view}.png','heads')))
   pictures.append(('FIX05 / '+view,addimg(D/f'{prefix}_{ident}_{view}.png','heads')))
  pages.append((ident+' / heads: FIX04 vs FIX05','Same camera; no hat / peaked / cap / beret. Blender source previews, not GMod.',pictures))
 party=[]
 for view in ['front','side','back','top']:
  party.append(('Party / '+view,addimg(D/f'{prefix}_{ident}_{view}_party.png','heads')))
 pages.append((ident+' / Party headwear','Separate Party meshes and insignia; same camera as FG review.',party))
 poses=[]
 for pose in ['head_turn','head_tilt']:
  poses.append((pose,addimg(D/f'finished_{ident}_front_{pose}.png','head_poses')))
 pages.append((ident+' / source head poses','Head turn35 / tilt20. Female04 pose sheets predate its final local rim patch.',poses))
 leg=addimg(R/'leg_same_light_review'/f'{ident}_legs_before_after.png','legs')
 pages.append((ident+' / both skirt shoe options','Pumps before / after; boots before / after. Identical directional SUN illumination.',[('Same-light comparison',leg)]))
 for family in ['fg','army']:
  img=addimg(R/'rank_grid_review'/f'{ident}_{family}_all17_both_shoulders.png','ranks',3600)
  pages.append((ident+' / '+family+' / ranks00-16','STATIC source sheet only. Rank motion acceptance FAILED; see QA report.',[('Both shoulders / all17',img)]))
 # Include all available completed-belt source views; partial render coverage is explicit.
 bp=[]
 for view in ['front','top']:
  f=R/'belt_review'/f'complete_{ident}_{view}.png'
  if f.exists():bp.append(('Completed belt / '+view,addimg(f,'belts')))
 if bp:pages.append((ident+' / completed belt','Original owner A/B/C unchanged; belt-owned adapter added. Source pose audit: five waist poses.',bp))
for suffix in ['front_headset3','side_headset3']:
 f=D/f'finished_local_female_04_{suffix}.png'
 if f.exists():pages.append(('female04 / local beret rim clearance','Final local patch; no whole-hat lift. Headset3 shown with original native accessory.',[(suffix,addimg(f,'accessories'))]))
for p in sorted((R/'full_pose_review').glob('*.png')):addimg(p,'full_pose_diagnostics',1700)
put(rev/'README.md','# FIX05 source review — NOT native acceptance\n\nCurrent headwear, completed belts, same-light leg comparisons and all17 rank sheets are included. White eyes are unsupported Source shader resources in Blender, not edited faces. Rank sheets are static; representative rank motion FAILED. Full-pose diagnostic sheets use the INTERMEDIATE belt_accepted and blank epaulettes, not the currently installed belt_complete or the new ranks. They show source tunic/band poses ONLY, not current belt/rank approval. Head turn/tilt female04 images precede its small final local beret-rim patch; final rest views and native-accessory exact tests describe that patch. Historical FIX04 sheets are in ../history_fix04.\n')
# Compact complete visual report; generated now, replacing no historical workbench PDF.
sys.path.insert(0,str(R/'python_deps'));from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('DV','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'));pdfmetrics.registerFont(TTFont('DVB','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
out=rev/'FIX05_SOURCE_CANDIDATE_REVIEW.pdf';c=canvas.Canvas(str(out),pagesize=(595,842));c.setTitle('FIX05 full source candidate — rank motion FAILED, native unpassed');num=0
def page(title,sub):
 global num
 num+=1;c.setFillColorRGB(.07,.09,.12);c.rect(0,0,595,842,fill=1,stroke=0);c.setFillColorRGB(.94,.95,.97);c.setFont('DVB',13);c.drawString(22,808,title);c.setFont('DV',8)
 for j,line in enumerate(textwrap.wrap(sub,104)):c.drawString(22,788-12*j,line)
 c.setFillColorRGB(.85,.66,.4);c.drawString(22,16,'FULL SOURCE CANDIDATE / NOT FINAL RELEASE / NO STUDIO MDL OR GMOD');c.drawRightString(573,16,str(num))
page('FIX05 / 11 women x 6 departments / 66 QC','Standalone full editable source archive. FIX04 untouched. Not a compiled addon.')
y=735
for text in ['CURRENT BLOCKER: rank motion acceptance FAILED. Representative00/09/16 cross the actual posed tunic during arm movement; some rest/crouch hits also exist. See RANK_REPRESENTATIVE_MOTION_AUDIT.json.','Headwear and belts are installed. Female04 beret/Headset3 local overlap corrected without a whole-hat lift. Owner holsters A/B/C, base heads, cloth collars, Ribbons and inherited bands were not altered.','Belts retain original buckle geometry and use a new12-triangle BELT-owned leather attachment adapter, not modified holsters. Five source waist poses and11 owner A/B/C contacts tested. This is not exhaustive game animation coverage.','55 nonparty QC contain actual ranks00-16, none17 and original approved blank18. Party remains blank-only. The09-12 star restoration from genuine same-project07 geometry is explicitly disclosed.','All11 models have separate matte leg tones, identical for both skirt shoe options. New comparison scenes use identical directional light for every panel.','Structural file/material-definition preflight passed. Maximum48 used material slots exceeds the old32-slot limit. StudioMDL/GMod and the target compiler limit were NOT tested.','This report shows source previews, not final release approval. Use the included migration/presets; old saved numeric body values are incompatible.']:
 c.setFont('DV',10);c.setFillColorRGB(.91,.93,.95)
 for line in textwrap.wrap(text,90):c.drawString(24,y,line);y-=16
 y-=20
c.showPage()
for title,sub,pictures in pages:
 page(title,sub);area_top=748;slot=690/len(pictures)
 for j,(label,path) in enumerate(pictures):
  top=area_top-j*slot;c.setFont('DV',9);c.setFillColorRGB(.9,.75,.5);c.drawString(26,top,label);im=Image.open(path);w,h=im.size;scale=min(543/w,(slot-25)/h);ww=w*scale;hh=h*scale;c.drawImage(ImageReader(str(path)),(595-ww)/2,top-15-hh,width=ww,height=hh)
 c.showPage()
c.save();print('CURRENT_REVIEW_PDF',num,'pages',out.stat().st_size,flush=True)
# Add exact workbench verification scripts, not network authentication/publish internals.
for name in ['check_04_accessory_cpu.py','diagnose_rank_clearance.py','audit_final_headwear_accessories.py']:
 cp(P/name,K/'tools/fix05'/name)
for name in ['build_epaulettes.py','build_army.py']:cp(P.parent/'uniform_fix02'/name,K/'tools/fix05'/('legacy_'+name))
# Fresh manifest: every regular file except manifest itself, no dependency caches.
files=[p for p in sorted(K.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.relative_to(K).as_posix()!='FILES_SHA256.json'];rows=[{'file':p.relative_to(K).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in files]
manifest={'format':1,'scope':'all archive files except FILES_SHA256.json itself','release_status':'FULL_SOURCE_CANDIDATE_RANK_MOTION_FAILED_NATIVE_UNPASSED','files':rows};put(K/'FILES_SHA256.json',json.dumps(manifest,indent=2));cp(K/'FILES_SHA256.json',P/'FILES_SHA256.json');cp(K/'PACKAGE_PREFLIGHT.json',P/'PACKAGE_PREFLIGHT.json')
subprocess.run([sys.executable,str(K/'verify_sources.py')],check=True)
stage=R/'CIVIL_SERVICE_WOMEN_ALL_6_DEPARTMENTS_FIX05_SOURCES.zip.part';dest=R/'CIVIL_SERVICE_WOMEN_ALL_6_DEPARTMENTS_FIX05_SOURCES_CANDIDATE.zip';assert not dest.exists()
oldrows={r['file']:r for r in json.loads((P/'ASSET_PACKAGE_STAGE.json').read_text())['files']};current={r['file']:r for r in rows};changed=[];copied=0
with zipfile.ZipFile(stage,'r') as source,zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 infos=source.infolist();known=set()
 with stage.open('rb') as raw:
  for j,info in enumerate(infos):
   name=info.filename;assert name not in known;known.add(name);assert name in current
   if current[name]['sha256']!=oldrows[name]['sha256']:
    z.write(K/name,name);changed.append(name);continue
   # Copy full original local member record including compressed data and any descriptor.
   end=infos[j+1].header_offset if j+1<len(infos) else source.start_dir
   raw.seek(info.header_offset);ii=copy.copy(info);ii.header_offset=z.fp.tell();remaining=end-info.header_offset
   while remaining:
    data=raw.read(min(4*1024*1024,remaining));assert data;z.fp.write(data);remaining-=len(data)
   z.filelist.append(ii);z.NameToInfo[name]=ii;z.start_dir=z.fp.tell();z._didModify=True;copied+=1
  for p in sorted(K.rglob('*')):
   if not p.is_file() or '__pycache__' in p.parts:continue
   name=p.relative_to(K).as_posix()
   if name not in known:z.write(p,name);known.add(name)
print('ZIP_REBUILT_WITHOUT_DUPLICATES',copied,'raw-copied, changed',changed,flush=True)
expected={r['file']:r for r in rows};expected['FILES_SHA256.json']={'bytes':(K/'FILES_SHA256.json').stat().st_size,'sha256':sha(K/'FILES_SHA256.json')}
with zipfile.ZipFile(dest) as z:
 names=z.namelist();assert len(names)==len(set(names)) and set(names)==set(expected)
 for j,name in enumerate(names):
  h=hashlib.sha256();size=0
  with z.open(name) as f:
   while b:=f.read(1024*1024):h.update(b);size+=len(b)
  assert h.hexdigest()==expected[name]['sha256'] and size==expected[name]['bytes'],name
  if j%700==0:print('ZIP_HASH_VERIFIED',j,'/',len(names),flush=True)
receipt={'archive':dest.name,'transient_archive_path':str(dest),'sha256':sha(dest),'bytes':dest.stat().st_size,'members':len(expected),'manifest_files':len(rows),'all_source_member_hashes_verified':True,'duplicate_members':0,'models':66,'full_sources_not_patch':True,'FIX04_unchanged':True,'men_included':False,'rank_motion_acceptance':'FAILED_OPEN_BLOCKER','StudioMDL':'NOT_RUN','GMod':'NOT_RUN','release_status':'SOURCE_CANDIDATE_NOT_FINAL_ACCEPTED_RELEASE','changed_staged_assets':changed}
put(P/'DELIVERY_RECEIPT.json',json.dumps(receipt,indent=2));print('VERIFIED_PUBLICATION_ARCHIVE_READY',json.dumps(receipt),flush=True)
# Old assets-only stage is superseded by fully verified archive; reclaim storage before Git LFS.
stage.unlink()
