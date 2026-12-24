# Reproducible share images and icons using the existing site's simple Z mark and colors.
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'dist'; A=OUT/'assets'; A.mkdir(parents=True,exist_ok=True)
BOLD='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
REG='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
DARK='#163c35';LIME='#d8ec9a';CREAM='#f6f7f0';MUTED='#516a60'
def font(n,b=True):return ImageFont.truetype(BOLD if b else REG,n,index=3)
def centered(draw,xy,text,f,fill):
 draw.text(xy,text,font=f,fill=fill,anchor='mm')
def logo(sz):
 im=Image.new('RGBA',(sz,sz),(0,0,0,0));d=ImageDraw.Draw(im)
 d.rounded_rectangle((0,0,sz-1,sz-1),radius=round(sz*.21),fill=DARK)
 centered(d,(sz/2,sz/2),'Z',font(round(sz*.64)),LIME)
 return im
for lang in ('zh','en'):
 im=Image.new('RGB',(1200,630),CREAM);d=ImageDraw.Draw(im)
 d.rectangle((0,0,1200,15),fill=DARK)
 im.paste(logo(106),(78,66),logo(106))
 d.text((210,77),'ZLSS ESG Experts',font=font(34),fill=DARK)
 d.text((210,126),'智理科服 ZLSS' if lang=='zh' else 'Online expert consulting',font=font(24,False),fill=MUTED)
 d.rounded_rectangle((78,212,1122,461),radius=30,fill=DARK)
 if lang=='zh':
  d.text((124,235),'AI × ESG',font=font(68),fill=LIME)
  d.text((124,327),'專家共享平台',font=font(68),fill='#ffffff')
 else:
  d.text((124,237),'AI × ESG',font=font(65),fill=LIME)
  d.text((124,335),'Expert Sharing Platform',font=font(53),fill='#ffffff')
 d.text((82,496),'ISO  •  GHG Protocol  •  AI  •  ESG',font=font(29),fill=DARK)
 d.text((82,548),'0913-955-339',font=font(28),fill=MUTED)
 im.save(A/f'share-{lang}.png',optimize=True)
im=logo(256)
im.save(OUT/'favicon.ico',sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)])
logo(180).save(OUT/'apple-touch-icon.png',optimize=True)
