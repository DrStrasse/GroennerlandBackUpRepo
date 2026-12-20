from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage
def hair_mask(im,donor):
 rgb=np.array(im.convert('RGB'),float);h,w=rgb.shape[:2];lum=rgb@np.array([.2126,.7152,.0722]);rough=lum<90;labels,num=ndimage.label(rough);top=np.unique(labels[:max(1,h//32)]);top=top[top>0];mask=np.isin(labels,top);mask=ndimage.binary_fill_holes(mask)
 # Restrict connectivity to the hair region, explicitly excluding eyes/brows/ears/face.
 if donor=='female_01':line=[(0,.59),(.10,.58),(.18,.46),(.22,.42),(.27,.41),(.31,.39),(.35,.33),(.39,.24),(.43,.18),(.47,.145),(.50,.14),(.53,.16),(.57,.21),(.61,.28),(.65,.35),(.69,.40),(.73,.42),(.78,.44),(.83,.49),(.91,.57),(1,.59)]
 else:line=[(0,.55),(.11,.52),(.18,.43),(.23,.43),(.28,.43),(.33,.38),(.38,.31),(.43,.24),(.48,.19),(.52,.18),(.57,.21),(.62,.28),(.67,.38),(.72,.43),(.78,.43),(.82,.44),(.89,.51),(1,.55)]
 boundary=np.interp(np.arange(w)/w,[a for a,b in line],[b for a,b in line])*h;allowed=np.arange(h)[:,None]<boundary[None,:];mask&=allowed
 # Isolated lower corner atlas islands are actual native back-hair UV islands.
 yy,xx=np.indices((h,w));left,right=(.111,.90) if donor=='female_01' else (.196,.824)
 islands=(yy>h*.80)&((xx<w*left)|(xx>w*right));mask|=islands&(lum<125)
 for cx,cy,rx,ry in ([(.204,.47,.048,.105),(.795,.47,.048,.105)] if donor=='female_01' else [(.200,.51,.048,.107),(.790,.51,.048,.107)]):
  mask[((xx/w-cx)/rx)**2+((yy/h-cy)/ry)**2<1]=False
 holes=ndimage.binary_fill_holes(mask)&~mask
 lab,num=ndimage.label(holes);sizes=np.bincount(lab.ravel());small=np.flatnonzero(sizes<100);small=small[small>0];mask|=np.isin(lab,small)
 alpha=Image.fromarray(np.uint8(mask)*255).filter(ImageFilter.GaussianBlur(.65));return np.array(alpha),rgb

R=Path('/var/tmp/gr_female_fix05/short_base_textures')
for donor,name in [('female_01','joey'),('female_02','kanisha')]:
 im=Image.open(R/(name+'.png'));alpha,rgb=hair_mask(im,donor);Image.fromarray(alpha).save(R/(donor+'_hair_alpha.png'));rgba=np.dstack([np.uint8(rgb),alpha]);Image.fromarray(rgba).save(R/(donor+'_isolated_hair.png'));print('PREPARED_REAL_NATIVE_HAIR_MASK',donor)
