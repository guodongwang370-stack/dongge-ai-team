"""Render a three-option contact sheet or the selected 4K cover."""
import argparse
import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps
from reference_pages_1221 import ft, grad

NAMES = {'diagonal':'白紫斜光','galaxy':'星旋科技','orbit':'光环对比'}

def make(style, p):
    bg = grad(True).convert('RGBA')
    light = Image.new('RGBA', bg.size)
    pen = ImageDraw.Draw(light)
    if style == 'galaxy':
        rng = random.Random(22)
        for _ in range(1600):
            radius = rng.uniform(3,350)
            angle = radius/62 + rng.choice([0,2.09,4.19]) + rng.gauss(0,0.17)
            x = 255 + radius*math.cos(angle)
            y = 1020 + radius*math.sin(angle)*0.65
            size = rng.choice([1,2,3,4])
            pen.ellipse((x,y,x+size,y+size),fill=(193,222,255,rng.randrange(95,250)))
    elif style == 'orbit':
        bg = Image.new('RGBA',bg.size,'#07142f')
        for i in range(181):
            pen.arc((40,273,1040,775),2*i,2*i+3,fill=(50+i,200-i//2,255,255),width=9)
    if style != 'diagonal':
        bg.alpha_composite(light.filter(ImageFilter.GaussianBlur(12)))
        bg.alpha_composite(light)
    portrait = Image.open(p['portrait']).convert('RGBA')
    portrait.putalpha(Image.open(p['mask']).convert('L').resize(portrait.size))
    width = 660 if style != 'orbit' else 675
    portrait=ImageOps.fit(portrait,(width,round(width*16/9)))
    h=portrait.height
    alpha=portrait.getchannel('A')
    for y in range(h-150,h):
        q=(h-1-y)/149
        alpha.paste(alpha.crop((0,y,width,y+1)).point(lambda v:round(v*q*q*(3-2*q))),(0,y))
    portrait.putalpha(alpha)
    x=round(540-width*p['face_x'])
    bg.alpha_composite(portrait,(x,605 if style!='orbit' else -90))
    layer=Image.new('RGBA',bg.size)
    draw=ImageDraw.Draw(layer)
    lines=p['titles'][style]
    if len(lines)!=3: raise ValueError('需要三行标题')
    for i,text in enumerate(lines):
        if style=='orbit':
            x,y,size,color,anchor=540,[1190,1370,1570][i],[112,93,144][i],['white','#95e9ff','#ffdf26'][i],'mm'
        else:
            x,y,size,color,anchor=100,[550,704,855][i],[125,161,103][i],['white','#c28cff','white'][i],'lm'
        while draw.textlength(text,font=ft(size,950))>910 and size>64: size-=2
        if draw.textlength(text,font=ft(size,950))>910:raise ValueError('请按语义精简过长标题')
        draw.text((x,y),text,font=ft(size,950),fill=color,anchor=anchor)
    if style!='orbit':
        layer=layer.transform(bg.size,Image.Transform.AFFINE,(1,.12,-86,.035,1,-24),Image.Resampling.BICUBIC)
    # The observed profile/share tiles show a centered 3:4 crop. Measure
    # transformed ink, including the tilted right edge, in that viewport.
    bounds=layer.getbbox()
    if not bounds or bounds[1]<465 or bounds[3]>1668:
        raise ValueError('标题超过主页或分享卡安全区，请调整分行后重试')
    bg.alpha_composite(layer)
    return bg.convert('RGB')

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('spec',type=Path)
    cli.add_argument('mode',choices=['preview',*NAMES])
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    if args.output.exists():cli.error('输出文件已存在')
    p=json.loads(args.spec.read_text())
    if args.mode=='preview':
        result=Image.new('RGB',(900,590),'white')
        for i,(key,name) in enumerate(NAMES.items()):
            result.paste(make(key,p).resize((300,533),Image.Resampling.LANCZOS),(i*300,0))
            ImageDraw.Draw(result).text((150+i*300,561),f'{i+1}  {name}',font=ft(26),fill='#151326',anchor='mm')
    else:
        result=make(args.mode,p).resize((2160,3840),Image.Resampling.LANCZOS)
    result.save(args.output,quality=96)
