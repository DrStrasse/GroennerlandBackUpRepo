from pathlib import Path
import sys,json,io
sys.path.insert(0,'/var/tmp/gr_female_fix05/python_deps')
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');D=R/'head_review';W,H=595.28,841.89
pdfmetrics.registerFont(TTFont('DV','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'));pdfmetrics.registerFont(TTFont('DVB','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'));out=P/'FIX05_HEADWEAR_AND_LEGS_REVIEW.pdf';c=canvas.Canvas(str(out),pagesize=(W,H));c.setTitle('FIX05 — проверка головных уборов и материалов ног. Рабочий этап, не финал');pages=0
bg=(.075,.093,.12);white=(.92,.94,.96);muted=(.68,.74,.80);gold=(.92,.76,.48)
def text(x,y,s,size=11,color=white,bold=False):c.setFillColorRGB(*color);c.setFont('DVB' if bold else 'DV',size);c.drawString(x,y,s)
def page(title,sub):
 global pages
 pages+=1;c.setFillColorRGB(*bg);c.rect(0,0,W,H,fill=1,stroke=0);text(28,H-33,title,17,bold=True);text(28,H-53,sub,9,muted);text(28,17,'FIX05 / РАБОЧАЯ ПРОВЕРКА • НЕ ГОТОВАЯ СБОРКА',8,muted);text(W-46,17,str(pages),8,muted)
def picture(p,x,y,w,h):
 im=Image.open(p).convert('RGB');buf=io.BytesIO();im.save(buf,format='JPEG',quality=85);buf.seek(0);c.drawImage(ImageReader(buf),x,y,width=w,height=h)
def para(s,y,size=11):
 import textwrap
 for line in textwrap.wrap(s,width=77 if size==11 else 87):text(30,y,line,size);y-=size*1.6
 return y-8
page('FIX05 — головные уборы и ноги','Проверка подгонки / 11 героинь / отдельный кандидат, FIX04 не изменён')
y=H-100
for title,body in [
 ('Что сделано','В кандидат установлены индивидуальные головные уборы для 66 QC, включая отдельную партийную геометрию. Для 7 героинь добавлены по 3 варианта исходной причёски под уборы. Базовые головы и причёски не вырезались.'),
 ('Материалы ног','Подготовлены 11 индивидуальных оттенков матовых колготок, с опорой на фактический диффузный цвет щёк и челюсти. Один оттенок на обе пары обуви. Во всех 132 юбочных сетках меняются только имена материалов ног; UV, веса, координаты, ткань и обувь сохранены.'),
 ('Проверка файлов','Проверка установленного кандидата: 3906 файлов,0 ошибок. Подготовлены 66 команд компиляции — только dry run. Пространство имён моделей gr/uniform_fix05 не перезаписывает игровые модели FIX04. Максимум 39 материалов: все 66 QC выше старого лимита 32; подходящий целевой компилятор ещё не проверен.'),
 ('Что ещё НЕ принято','Звания 00–16 пока в изолированных пробах и не подключены во всех 55 QC. Не закрыты полная проверка движений, некоторые сочетания аксессуаров, целевой лимит материалов, StudioMDL и GMod. Этот отчёт не является итоговой приёмкой FIX05.'),
 ('Как читать изображения','Головы: до/после используют одинаковую камеру и положения четырёх вариантов: без убора, фуражка, кепка C, берет. Каждый убор показан со своим подогнанным вариантом волос. Ноги: четыре фигуры в общей сцене — туфли до/после, сапоги до/после; фигуры разнесены по кадру, это не пиксельно совмещённое сравнение.'),
 ('Ограничения рендера','Это Blender-превью, не кадры GMod. Белые/упрощённые глаза связаны с неподдержанным Source-шейдером и известными внешними ресурсами глаз; головы и глаза ради этих рендеров не изменялись. Для 06, 07, Rochelle, Zoey часть волос находится в самой голове: отдельная лысая геометрия не создавалась.')]:
 text(30,y,title,12,gold,True);y-=22;y=para(body,y)
c.showPage()
ids=sorted(p.name[len('before_'):-len('_front.png')] for p in D.glob('before_*_front.png') if '_party' not in p.name and '_bare' not in p.name)
assert len(ids)==11,len(ids)
views={'front':'Спереди','side':'Сбоку','back':'Сзади','top':'Сверху'}
for ident in ids:
 for pair in [('front','side'),('back','top')]:
  page(ident+' / головные уборы','Позиции: без убора • фуражка • кепка C • берет / общая геометрия FG и аналогов')
  y=H-78
  for view in pair:
   for stage,label in [('before','ДО / FIX04'),('trial3','ПОСЛЕ / кандидат')]:
    text(58,y,views[view]+' — '+label,9,gold if stage=='before' else (.59,.84,.68));y-=172;picture(D/f'{stage}_{ident}_{view}.png',77.5,y,440,165);y-=9
  c.showPage()
# Bare-head diagnostic: preserve the native scalp, never cut the integrated head.
for ident in ['female_01','female_02','female_03','female_04','female_fang','female_hawke','female_wraith']:
 for pair in [('front','side'),('back','top')]:
  page(ident+' / без отдельной причёски','Родной скальп сохранён / без вырезания головы и без подмены базовых волос')
  y=H-78
  for view in pair:
   for stage,label in [('before','ДО / FIX04'),('trial3','ПОСЛЕ / кандидат')]:
    text(78,y,views[view]+' — '+label,9,gold if stage=='before' else (.59,.84,.68));y-=172;picture(D/f'{stage}_{ident}_{view}_bare.png',77.5,y,440,165);y-=9
  c.showPage()
for ident in ids:
 page(ident+' / отдельный партийный убор','Сохранены собственные знаки фуражки и UV партийной кепки / перед и бок')
 y=H-78
 for view in ['front','side']:
  for stage,label in [('before','ДО / FIX04'),('trial3','ПОСЛЕ / кандидат')]:
   text(78,y,views[view]+' — '+label,9,gold if stage=='before' else (.59,.84,.68));y-=172;picture(D/f'{stage}_{ident}_{view}_party.png',77.5,y,440,165);y-=9
 c.showPage()
posefiles=[D/f'trial3_{i}_front_{po}.png' for i in ids for po in ['head_turn','head_tilt']]
if all(p.exists() for p in posefiles):
 for ident in ids:
  page(ident+' / две контрольные позы головы','Скелетная деформация Blender: поворот35° и боковой наклон20° / не игровая приёмка')
  y=H-94
  for suffix,label in [('', 'Нейтрально'),('_head_turn','Поворот головы35°'),('_head_tilt','Боковой наклон20°')]:
   text(78,y,label,10,gold);y-=182;picture(D/f'trial3_{ident}_front{suffix}.png',77.5,y,440,165);y-=18
  para('Это два контрольных положения, не полный диапазон движений. Очки и гарнитуры здесь не включены; позы рук и присед отдельно ещё не приняты.',90,10);c.showPage()
for ident in ids:
 page(ident+' / юбка, обе пары обуви','Слева направо: туфли ДО • туфли ПОСЛЕ • сапоги ДО • сапоги ПОСЛЕ')
 picture(R/'leg_review'/f'{ident}_legs_before_after.png',20,205,555,433.6)
 row=next(r for r in json.loads((P/'LEG_TONE_TRIAL.json').read_text()) if r['model']==ident);y=175;y=para('Пробный оттенок колготок RGB '+str(row['leg_diffuse_RGB'])+'. Одинаковый материал ног в обоих вариантах обуви. Лицо, кисти, обувь и ткань юбки не перекрашивались.',y)
 y=para('Материалы подготовлены для всех 6 ведомств. Движения и игровой свет пока не приняты.',y);c.showPage()
page('Открытые проверки','Что нельзя считать выполненным по этому отчёту')
y=H-95
for body in [
 'После обзора всех четырёх ракурсов остаются локальные дефекты: шов/перекрытие слоёв кепки у 04, Fang, Hawke, а также выход хвоста Rochelle через задний обод. Дополнительная изоляция кепки без головы и волос показала: часть дефекта относится к самой геометрии слоёв, а не к волосам. Пробная точечная правка V4 ещё не принята и не установлена. Показанный ниже кандидат V3 не объявляется идеальным.',
 'Полные17 званий для 55 QC: файлы настоящих доноров проверены, но это не равнозначно проверке читаемости каждого знака. Для 09–12 сильно упрощённый исходный рельеф малых звёзд ещё требует решения. Для 13–16 крупные виды показывают реальный рельеф; движения ещё не приняты.',
 'Очки и гарнитуры: геометрическая диагностика выполнена для 33 сочетаний голова/убор с имеющимися аксессуарами. Обнаружены кандидаты пересечений берета с Headset 3 у female_04 и Rochelle; эти пары пока не рекомендованы. Внутренние закрытые поверхности фуражек требуют отличать от внешнего пробивания.',
 'Отдельные варианты волос под головные уборы не означают, что любая старая причёска совместима с любым убором. Текущая таблица и пресеты — кандидат, не окончательная одобренная матрица.',
 'Поворот и наклон головы проверяются отдельными контрольными скелетными позами, а не объявляются полной проверкой анимаций. Руки вперёд/вверх, присед, повторная проверка повязок в движении и приёмка в Source/GMod ещё не закрыты. Оставшиеся непроверенные этапы не подменяются хешами файлов или удачными статичными кадрами.',
 '66 QC и соседние каталоги уже согласованы для этапа голов/ног. Множители body пересчитаны, но пока промежуточные: после расширения Epaulettes они изменятся ещё раз. Старые сохранённые числовые body несовместимы. Окончательный полный архив FIX05 ещё не выпущен.'
]:y=para('• '+body,y)
c.showPage();c.save();print('REVIEW_PDF',pages,'pages',out.stat().st_size,flush=True)
