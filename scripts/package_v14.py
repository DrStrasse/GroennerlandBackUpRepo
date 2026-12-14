from pathlib import Path
import json,base64,zipfile,html,hashlib,io,re
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'design/v14';a=json.loads((O/'audit.json').read_text());assert len(a['results'])==8 and all(r['pass'] and r.get('closure_trim_pass') and not r.get('closure_geometry_errors') for r in a['results'])
parts=['<!doctype html><html lang="ru"><meta charset="utf-8"><title>Groennerland V14 — воротник и китель без карманов</title><style>body{margin:0;background:#151c22;color:#e4e9ed;font:17px/1.6 Arial}main{max-width:1200px;margin:auto;padding:30px}h1{font-size:34px}h2{border-top:1px solid #43515c;padding-top:28px}figure{margin:24px 0}img{display:block;width:100%;height:auto}figcaption{padding:10px;background:#24313c}.note{background:#303b44;padding:20px}</style><main><h1>Groennerland · V14</h1><p>Воротник и чистый китель без ложных карманов. Реальные Blender-рендеры.</p><div class="note"><b>Оценка автора зафиксирована:</b> V13 в целом выглядит неплохо; исправленная фуражка положительно оценена. В V14 фуражка сохранена без изменений геометрии, UV, весов и материалов.<br><b>Воротник:</b> снаружи однотонная ткань в цвет кителя, внутри тёмная обтачка. Убрана прямоугольная граница прежней покраски и её заход на плечи.<br><b>Карманы:</b> выбран разрешённый автором вариант без них. Удалены восемь деталей четырёх ложных прорезных карманов. Основная ткань изначально цельная; отверстий не было. Геометрия, UV и веса кителя сохранены.<br><b>Не игровой релиз.</b> Source-кандидаты остаются V11, нового экспорта/компиляции V14 нет. Статический QA не заменяет художественную приёмку, анимации и проверку в игре.</div>']
def fig(p,caption):
 b=io.BytesIO();Image.open(p).convert('RGB').save(b,format='JPEG',quality=90);parts.append('<figure><img loading="lazy" alt="'+html.escape(caption)+'" src="data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()+'"><figcaption>'+html.escape(caption)+'</figcaption></figure>')
for f in ['fg','orpo','army','sec']:
 for role in ['office','parade']:
  tag=f+'_'+role;parts.append('<h2>'+tag.upper()+'</h2>')
  for shot,label in [('front','Цельная передняя поверхность без ложных карманов'),('collar','Воротник — однотонная наружная ткань и тёмная внутренняя обтачка'),('collar_back','Воротник сзади — без прямоугольных пятен'),('full','Общий вид; фуражка V13 сохранена')]:
   p=O/f'{tag}_{shot}.png'
   if p.exists():fig(p,tag+' · '+label)
parts.append('<h2>Контроль до исправления · V13</h2>');fig(O/'fg_office_before_front.png','V13 — прямоугольная покраска у шеи и четыре имитации карманов')
parts.append('<h2>Проверка</h2><p>Все восемь сохранённых Blender-копий повторно открыты: исходный скелет, выбранные видимые меши и все детали фуражки проверены по геометрии, UV, весам; исключения — целевая окраска кителя, удалённые ложные карманы и укороченные концы центральной застёжки. Манжеты сохранены. Верхние концы центральной застёжки укорочены и закрыты ниже горловины: лишних стержней внутри выреза больше нет. Сохранены 136 объектов погон на вариант. У кителя нет невзвешенных вершин или превышения трёх весов. Скрытая reference-геометрия проверена по инвентарю, не полным повторным хешированием. Подробности — audit.json.</p><p>Полноразмерные PNG лежат отдельно; здесь встроены JPEG в исходном разрешении. Все замечания и ограничения записаны в GROENNERLAND_MEMORY.md.</p></main></html>')
text=''.join(parts);assert text.count('<figure>')==21 and not re.search(r'(?:src|href)=[\"\']https?://',text);(O/'gallery.html').write_text(text)
readme='''# V14 — collar and pocketless tunic

Eight new Blender copies: FG / ORPO / ARMY / SEC, office and parade.
Author positively assessed the V13 cap. Its geometry, UVs, weights and materials are preserved in V14.

Chosen permitted pocket option: no pockets. Removed all eight separate welt / lower welt objects (four false pocket imitations). The tunic underneath was already continuous; no holes needed patching. Tunic geometry, UVs and weights are retained.

Collar palette: uniform outer cloth matching tunic; dark internal neck / facing panels. Removed rectangular paint-mask spill onto body / shoulders. Cuffs retained. Central closure ends are clipped and capped at z58.20, below the neck opening, removing old rod-like overrun inside the throat area.

Open gallery.html (self-contained static HTML, 21 images), or the full-size PNGs. This is an artistic correction for author review, not a compiled Source addon. Existing source/ and candidate VTF files remain V11, stale for V14. Bake / LOD / VTA / eyes / animation / physics and actual game compilation are not completed by this correction.

Saved-file checks are in audit.json: selected visible meshes and all cap meshes geometry / UVs / weights, materials except intentional tunic recolor; center closure geometry is intentionally clipped and capped below the neck opening, rig matrices, full remaining mesh count-material inventory, cuffs, pockets absent and 136 rank objects retained. Hidden high-detail reference geometry is not fully rehashed. Static checks are not motion/contact or runtime acceptance.

Canonical record: ../../GROENNERLAND_MEMORY.md. Previous V13 masters are not overwritten. Rebuild order: fix_tunic_v14.py, then trim_closure_v14.py, then audit_tunic_v14.py, then package_v14.py.
'''
(O/'README.md').write_text(readme)
st={'stage':'V14_COLLAR_AND_POCKETLESS_TUNIC_NOT_COMPILED','masters':8,'renders':21,'cap':'V13 positively assessed by author; preserved unchanged','collar':'Outer cloth matches tunic; inner facing dark; no rectangular body spill','pockets':'None; four false pocket imitations removed (8 objects)','closure':'Trimmed and capped below neck opening; no rod-like overrun','saved_static_checks_pass':True,'source_export':'V11_STALE_FOR_V14','compiled':False,'v14_author_acceptance':False};(O/'status.json').write_text(json.dumps(st,indent=2));(R/'reports/V14_STATUS.json').write_text(json.dumps(st,indent=2))
with zipfile.ZipFile(O/'v14_masters.zip','w',compression=zipfile.ZIP_STORED) as z:
 for p in sorted(O.glob('*.blend')):z.write(p,p.name)
 for p in sorted(O.glob('*qa.json')):z.write(p,p.name)
 for n in ['audit.json','README.md','status.json']:z.write(O/n,n)
with zipfile.ZipFile(O/'v14_masters.zip') as z:assert len([n for n in z.namelist() if n.endswith('.blend')])==8 and z.testzip() is None
manifest=[{'path':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(O.iterdir()) if p.is_file() and p.name!='manifest.json'];(O/'manifest.json').write_text(json.dumps(manifest,indent=2));print('V14_PACKAGE_COMPLETE',len(manifest),flush=True)
