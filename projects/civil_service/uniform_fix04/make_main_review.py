from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;D=P/'QA';S=P/'review';S.mkdir(exist_ok=True);font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def ft(n):return ImageFont.truetype(font,n)
models=['female_01','female_02','female_03','female_04','female_06','female_07','female_fang','female_hawke','female_rochelle','female_wraith','female_zoey'];deps=['fg','orpo','gestapo','komitet','party'];poses=['rest','elbow','raised'];bg=(24,29,35);fg=(235,239,243);muted=(190,202,217);gold=(241,200,132)
# One compact main view demonstrating every department, all three diagnostic poses.
out=Image.new('RGB',(1200,2670),bg);dr=ImageDraw.Draw(out);dr.text((20,15),'FIX04 — ВЕРХ ПОВЯЗКИ, ВСЕ ПЯТЬ ВЕДОМСТВ',font=ft(29),fill=fg);dr.text((20,58),'female_01 • полный меш одежды • Blender, не игровой тест',font=ft(24),fill=muted)
for j,label in enumerate(['Исходная поза','Согнутая рука','Поднятая + сгиб']):dr.text((j*400+18,100),label,font=ft(24),fill=gold)
for i,dep in enumerate(deps):
 y=145+i*500;dr.text((18,y),dep.upper(),font=ft(26),fill=gold)
 for j,pose in enumerate(poses):out.paste(Image.open(D/f'female_01_{dep}_{pose}_sleeve.png').convert('RGB'),(j*400,y+36))
out.save(P/'FIX04_ALL_DEPARTMENTS_REVIEW.jpg',quality=94)
print('ALL_FIVE_DEPARTMENTS_MAIN_REVIEW_CREATED',flush=True)
