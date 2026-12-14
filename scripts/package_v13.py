from pathlib import Path
import json,base64,zipfile,html,hashlib,io
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'design/v13';audit=json.loads((O/'audit.json').read_text());assert len(audit['results'])==8 and all(r['static_integrity_pass'] for r in audit['results'])

for r in audit['results']:
 r['scene_mesh_triangles_including_hidden_reference_not_source_budget']=r.pop('all_mesh_triangles',r.get('scene_mesh_triangles_including_hidden_reference_not_source_budget'))
(O/'audit.json').write_text(json.dumps(audit,indent=2))
parts=['<!doctype html><html lang="ru"><meta charset="utf-8"><title>Groennerland V13 — проверочные рендеры</title><style>body{margin:0;background:#151c22;color:#e4e9ed;font:17px/1.6 Arial}main{max-width:1260px;margin:auto;padding:32px}h1{font-size:34px}h2{border-top:1px solid #43515c;padding-top:30px}figure{margin:24px 0}img{display:block;width:100%;height:auto}figcaption{padding:10px;background:#24313c}.note{background:#303b44;padding:20px}a{color:#8dd6ea}</style><main><h1>Groennerland · V13</h1><p>Фуражки и низ брюк — реальные Blender-рендеры, 14 декабря 2026.</p><div class="note">Новые копии восьми офисных/парадных вариантов. Исходный силуэт тульи, козырёк, базовая геометрия/UV/веса, скелет и погоны сохранены. Чёрный околыш выделен по конструкции, ремень и двойной жгут следуют его наклону. Убрана ошибочная кожаная окраска низа брюк; лампасы лежат по исходным треугольникам ткани.<br><b>Это не авторская приёмка и не игровой релиз.</b> Геометрическое плетение — детальный master под будущий bake/LOD. Экспорты Source пока V11 и не соответствуют новым V13 мешам. Новых MDL нет.</div>']
def fig(p,caption):
 b=io.BytesIO();Image.open(p).convert('RGB').save(b,format='JPEG',quality=88)
 parts.append('<figure><img loading="lazy" alt="'+html.escape(caption)+'" src="data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()+'"><figcaption>'+html.escape(caption)+'</figcaption></figure>')
parts.append('<h2>До исправления · V11</h2>')
for p in sorted(O.glob('before_*.png')):fig(p,p.name+' — контроль V11, не актуальная правка')
for f in ['fg','orpo','army','sec']:
 for role in ['office','parade']:
  tag=f+'_'+role;parts.append('<h2>'+tag.upper()+'</h2>')
  for shot in ['full','cap','cap_front','cap_side','feet','upper']:
   p=O/f'{tag}_{shot}.png'
   if p.exists():fig(p,p.name)
parts.append('<h2>Проверки и ограничения</h2><p>Восемь статических проверок сохранности скелета и базовых мешей прошли. У новых деталей нет невзвешенных вершин, превышения трёх весов или нулевых треугольников. Это не заменяет тест контакта в движении, анимаций, VTA/глаз, bake/LOD, компиляции и физики.</p><p>Первый куполообразный прототип отклонён и лежит отдельно в rejected_prototype — не используется в этих рендерах.</p></main></html>')
(O/'gallery.html').write_text(''.join(parts))
readme='''# V13 — cap / trouser correction

New Blender copies for FG, ORPO, ARMY and SEC: office / parade (8 masters).

Open gallery.html (self-contained static HTML) or individual full-size PNGs.
Source geometry, UVs and weights of the retained V11 meshes are checked against V11 in audit.json. Crown / band colors use original construction UV islands, not a global Z cutoff. The author crown silhouette is retained. New straps, cords, keepers and temple studs follow the original sloping band. Pants connected components receive cloth versus leather materials; stripes are clipped onto the original cloth triangles.

The double cord is geometric detail for a future bake/LOD, NOT a final game mesh. No V13 Source export, compiler run, MDL or physics result exists. Structured Source files and candidate VTF materials still describe V11, not V13. No author acceptance is implied.

rejected_prototype/ is preserved history, NOT current geometry. Canonical notes: ../../GROENNERLAND_MEMORY.md.
'''
(O/'README.md').write_text(readme)
status={'stage':'V13_VISUAL_CORRECTION_NOT_COMPILED','masters':8,'source_export':'V11_STALE_FOR_V13','author_accepted':False,'compiled':False,'static_integrity_pass':True,'limitations':['Geometric braided cord requires bake and LOD','VTA / eye tracking / motion tests pending','No matching studiomdl or newly compiled model set','Visual review does not replace author acceptance']};(O/'status.json').write_text(json.dumps(status,indent=2));(R/'reports/V13_STATUS.json').write_text(json.dumps(status,indent=2))
with zipfile.ZipFile(O/'v13_masters.zip','w',compression=zipfile.ZIP_STORED) as z:
 for p in sorted(O.glob('*.blend')):z.write(p,p.name)
 for p in sorted(O.glob('*qa.json')):z.write(p,p.name)
 for n in ['audit.json','README.md','status.json']:z.write(O/n,n)
manifest=[]
for p in sorted(O.iterdir()):
 if p.is_file() and p.name!='manifest.json':manifest.append({'path':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(O/'manifest.json').write_text(json.dumps(manifest,indent=2));print('V13_PACKAGE_COMPLETE',len(manifest),flush=True)
