from PIL import Image,ImageDraw,ImageFont,ImageFilter
import math
from pathlib import Path
font=Path(__file__).resolve().parents[1]/'assets/fonts/NotoSansSC.ttf'
def ft(n,w=700):
 f=ImageFont.truetype(str(font),n);f.set_variation_by_axes([w]);return f
def grad(dark):
 im=Image.new('RGB',(270,480));p=im.load()
 for y in range(480):
  for x in range(270):
   if dark:
    u=y+0.56*x
    v=max(math.exp(-((u-h)/b)**2)*a for h,b,a in [(184,38,.75),(233,3,.92),(397,28,.6),(433,3,.88)])
    c=[6+70*v,11+36*v,32+161*v]
   else:
    q=max(0,1-y/270);h=max(0,(y-260)/220);c=[249-30*q,247-39*q-15*h,250+4*q-31*h]
   p[x,y]=tuple(int(z) for z in c)
 return im.resize((1080,1920),Image.Resampling.BICUBIC)
def panel(d,box,r=34):
 x,y,X,Y=box;d.rounded_rectangle((x+2,y+7,X+2,Y+7),r,fill='#d7d3dc');d.rounded_rectangle(box,r,fill='#fdfcfe')
def label(d,txt,x,y,size=48,color='#19171d',anchor='lm'):d.text((x,y),txt,font=ft(size,820),fill=color,anchor=anchor)
def pill(d,num,title):
 w=int(d.textlength(title,font=ft(47,820)))+155;x=(1080-w)//2
 panel(d,(x,218,x+w,320),51)
 d.ellipse((x+15,233,x+88,306),fill='#7840de');label(d,num,x+51,268,33,'white','mm');label(d,title,x+104,268,47)
def card(style,on,page):
 im=grad(False).convert('RGBA') if style in ['canvas','book'] else Image.new('RGBA',(1080,1920))
 d=ImageDraw.Draw(im)
 if style=='pill':pill(d,page['number'],page['title'])
 if style in ['list','compare']:
  panel(d,(90,70,990,650),46)
  label(d,page['section'],139,135,31,'#7145c9')
  label(d,page['title'],540,221,60,anchor='mm')
  lines=page['rows']
  for i,t in enumerate(lines[:on]):
   if style=='list':
    y=294+i*145;panel(d,(130,y,950,y+120),26);d.ellipse((162,y+23,234,y+95),fill='#7840de');label(d,str(i+1),198,y+58,36,'white','mm');label(d,t,269,y+60,50)
   else:
    x=135+i*424;panel(d,(x,310,x+378,555),30);label(d,page['labels'][i],x+189,380,34,'#7752cb','mm');label(d,t,x+189,461,49,anchor='mm')
 if style in ['canvas','book']:
  pill(d,page['number'],page['title'])
  if style=='canvas':
   for i,(a,b) in enumerate(page['rows'][:on]):
    y=482+i*172
    left_size,right_size=43,51
    while True:
     left_end=max(d.textbbox((126,y),str(left),font=ft(left_size,820),anchor='lm')[2] for left,_ in page['rows'])
     arrow_x=left_end+24
     right_x=d.textbbox((arrow_x,y),'→',font=ft(57,820),anchor='lm')[2]+26
     if all(d.textbbox((right_x,y),str(right),font=ft(right_size,820),anchor='lm')[2]<=1026 for _,right in page['rows']):break
     if min(left_size,right_size)<=24:raise ValueError('画板文字过长，请分行或拆页')
     left_size-=1
     right_size-=1
    label(d,a,126,y,left_size,'#736e7e')
    label(d,'→',arrow_x,y,57,'#783eca')
    label(d,b,right_x,y,right_size)
  else:
   book=Image.open(page['asset']).convert('RGB');book.thumbnail((510,708))
   im.paste(book,((1080-book.width)//2,385))
  d.rounded_rectangle((366,1257,714,1729),36,fill='#d5cfd0')
  d.rounded_rectangle((366,1250,714,1722),36,fill='white')
  d.rounded_rectangle((374,1258,706,1714),29,fill=(0,0,0,0))
 return im

if __name__ == '__main__':
 import argparse,json
 ap=argparse.ArgumentParser()
 ap.add_argument('spec',type=Path)
 ap.add_argument('output',type=Path)
 a=ap.parse_args()
 if a.output.exists(): raise SystemExit('请选择新的输出路径')
 p=json.loads(a.spec.read_text())
 result=card(p['style'],p.get('visible',len(p.get('rows',[]))),p)
 result.save(a.output)
