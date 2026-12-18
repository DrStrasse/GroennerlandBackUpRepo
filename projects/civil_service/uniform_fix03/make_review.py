from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
P=Path(__file__).resolve().parent;D=P/'QA';S=P/'review';S.mkdir(exist_ok=True);F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def ft(n):return ImageFont.truetype(F,n)
models=['female_01','female_02','female_03','female_04','female_06','female_07','female_fang','female_hawke','female_rochelle','female_wraith','female_zoey'];deps=['fg','orpo','gestapo','komitet','party'];poses=['rest','elbow','raised'];bg=(24,29,35);fg=(235,239,243);muted=(190,202,217);gold=(241,200,132)
for dep in deps:
 for pose in poses:
  out=Image.new('RGB',(1600,1580),bg);dr=ImageDraw.Draw(out);dr.text((20,14),f'{dep.upper()} — отдельная женская печать, поза: {pose}',font=ft(28),fill=fg);dr.text((20,55),('Геометрия/веса прежние; новая женская UV. Не GMod.' if dep=='party' else 'Сетка/веса/UV не менялись. Рендер фрагмента, не GMod.'),font=ft(24),fill=muted)
  for i,model in enumerate(models):
   path=D/f'{model}_{dep}_{pose}_sleeve.png';assert path.is_file(),path;x=i%4*400;y=100+i//4*485;out.paste(Image.open(path).convert('RGB'),(x,y));dr.text((x+15,y+455),model,font=ft(22),fill=gold)
  out.save(S/f'ALL_WOMEN_{dep.upper()}_{pose.upper()}.jpg',quality=92)
# Main requested emblem: actual latest renders, no paint-over on preview.
out=Image.new('RGB',(1200,620),bg);dr=ImageDraw.Draw(out);dr.text((20,12),'FG — ВЫРАВНИВАНИЕ ЖЕНСКОЙ ПЕЧАТИ, FIX03',font=ft(29),fill=fg);dr.text((20,55),'Отдельная текстура, прежние меш/веса/UV. Диагностика, не GMod.',font=ft(23),fill=muted)
for i,(pose,label) in enumerate(zip(poses,['Исходная поза','Согнутая рука','Поднятая + сгиб'])):
 dr.text((i*400+18,98),label,font=ft(24),fill=gold);out.paste(Image.open(D/f'female_01_fg_{pose}_sleeve.png').convert('RGB'),(i*400,134))
dr.text((20,595),'Изменение ракурса самой ткани всё ещё даёт естественное перспективное сокращение.',font=ft(19),fill=muted);out.save(P/'FIX03_FG_PRINT_REVIEW.jpg',quality=94)
print('15_DEPARTMENT_POSE_SHEETS_AND_MAIN_REVIEW_CREATED',flush=True)
