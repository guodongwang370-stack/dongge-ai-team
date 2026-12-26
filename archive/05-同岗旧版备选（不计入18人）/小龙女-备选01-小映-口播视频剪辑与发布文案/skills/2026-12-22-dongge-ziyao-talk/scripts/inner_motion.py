"""Build transparent timed layers for a 1080x1920 reference-style page."""
import argparse
import json
import math
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFilter
from reference_pages_1221 import ft

W,H=1080,1920
PURPLE='#7552df'
BLACK='#17161b'
GREY='#69676d'

def text(im, xy, value, size, width, color=BLACK, weight=800, anchor='mm', stroke=0, edge='white'):
    draw=ImageDraw.Draw(im)
    font=ft(size,weight)
    if draw.textlength(value,font=font)+2*stroke>width:
        raise ValueError(f'文字越界，请拆句：{value}')
    draw.text(xy,value,font=font,fill=color,anchor=anchor,stroke_width=stroke,stroke_fill=edge)

def box(im, rect, radius, color=(255,255,255,241), shadow=True):
    if shadow:
        shade=Image.new('RGBA',im.size)
        x,y,X,Y=rect
        ImageDraw.Draw(shade).rounded_rectangle((x,y+7,X,Y+7),radius,fill=(33,25,48,47))
        im.alpha_composite(shade.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(im).rounded_rectangle(rect,radius,fill=color,outline='#faf9ff',width=2)

def parameter_surface(im,rect,radius,top,bottom,edge,shadow):
    x,y,X,Y=rect
    w,h=X-x,Y-y
    shade=Image.new('RGBA',im.size)
    ImageDraw.Draw(shade).rounded_rectangle((x,y+shadow[0],X,Y+shadow[0]),radius,
                                             fill=(37,29,36,shadow[2]))
    im.alpha_composite(shade.filter(ImageFilter.GaussianBlur(shadow[1])))
    tile=Image.new('RGB',(w,h))
    draw=ImageDraw.Draw(tile)
    for yy in range(h):
        q=yy/max(1,h-1)
        draw.line((0,yy,w,yy),fill=tuple(round(u+(v-u)*q) for u,v in zip(top,bottom)))
    mask=Image.new('L',(w,h))
    ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1),radius,fill=255)
    tile.putalpha(mask)
    im.alpha_composite(tile,(x,y))
    ImageDraw.Draw(im).rounded_rectangle((x,y,X-1,Y-1),radius,outline=edge,width=2)

def build(page,base):
    layers=[]
    def add(name):
        layer=Image.new('RGBA',(W,H))
        layers.append((name,layer))
        return layer
    if page['style']=='parameter':
        im=add('shell')
        parameter_surface(im,(88,84,970,842),46,(253,253,255),(244,242,237),
                          '#fffefd',(10,17,52))
        section=page['section']
        width=math.ceil(ImageDraw.Draw(im).textlength(section,font=ft(29,750)))+48
        if width>800:raise ValueError('分类标签太长')
        box(im,(125,118,125+width,169),25,'#eee8ff',False)
        text(im,(149,143),section,29,width-42,PURPLE,750,'lm')
        text(add('title'),(540,217),page['title'],55,818)
        if not 1<=len(page['rows'])<=3:raise ValueError('每页容纳一至三项')
        for i,(name,detail) in enumerate(page['rows']):
            im=add(f'row{i+1}');y=273+150*i
            parameter_surface(im,(128,y,930,y+134),31,(255,255,255),(253,252,251),'#fefdfd',(10,13,65))
            parameter_surface(im,(151,y+33,220,y+102),35,(152,133,250),(98,73,222),'#8f76ec',(3,4,35))
            text(im,(185,y+65),str(i+1),39,60,'white')
            text(im,(242,y+49),name,41,670,anchor='lm')
            text(im,(242,y+99),detail,25,670,'#737172',430,'lm')
        text(add('footer'),(540,772),page['footer'],34,828,'#6749d5')
    elif page['style']=='relationship':
        text(add('headline'),(540,276),page['headline'],102,950,PURPLE,900,stroke=4)
        text(add('subhead'),(540,415),page['subhead'],78,915,'white',850,stroke=4,edge='#493288')
        im=add('objects');box(im,(150,505,930,780),42)
        if len(page['objects'])!=2:raise ValueError('对象卡需要左右两个对象')
        for x,obj in zip((340,740),page['objects']):
            asset=Image.open(base/obj['image']).convert('RGBA');asset.thumbnail((175,118))
            im.alpha_composite(asset,(x-asset.width//2,587-asset.height//2))
            text(im,(x,687),obj['name'],40,325)
            text(im,(x,740),obj['role'],27,325,GREY,450)
        text(im,(540,638),page['operator'],48,85,PURPLE)
        for i,item in enumerate(page.get('notes',[])):
            if i>=3:raise ValueError('每页至多三条说明胶囊')
            im=add(f'note{i+1}');y=816+i*82
            spans=item if isinstance(item,list) else [[item,False]]
            d=ImageDraw.Draw(im);font=ft(39,800)
            total=sum(d.textlength(t,font=font) for t,_ in spans)
            if total>900:raise ValueError('胶囊文字太长')
            x=(W-total)/2;box(im,(x-25,y,x+total+25,y+66),33)
            for value,accent in spans:
                d.text((x,y+32),value,font=font,fill=PURPLE if accent else BLACK,anchor='lm')
                x+=d.textlength(value,font=font)
        if 'identity' in page:
            im=add('identity');box(im,(712,1170,1010,1413),36)
            name,role,field=page['identity']
            text(im,(737,1234),name,53,251,anchor='lm')
            ImageDraw.Draw(im).line((737,1283,979,1283),fill='#e8e5e8',width=2)
            for y,v in [(1320,role),(1370,field)]:text(im,(737,y),v,29,251,GREY,450,'lm')
    else:raise ValueError('未知页面样式')
    for i,cap in enumerate(page.get('captions',[])):
        im=add(f'caption{i+1}');accent=cap['mode']=='emphasis'
        text(im,(540,1532),cap['text'],68 if accent else 60,990,
             PURPLE if accent else 'white',900 if accent else 460,stroke=4 if accent else 2,
             edge='white' if accent else '#786c62')
        ImageDraw.Draw(im).line((125,1584,955,1584),fill=(255,255,255,148),width=2)
        text(im,(180,1612),'≈',27,80,'white',450)
    return layers

def render(spec,output):
    p=json.loads(spec.read_text());duration=float(p['duration']);fps=30
    if output.exists():raise FileExistsError(output)
    layers=build(p,spec.parent)
    if set(p['timing'])!={name for name,_ in layers}:raise ValueError('每层必须指定出现及结束时间')
    with tempfile.TemporaryDirectory() as folder:
        args=['ffmpeg','-v','error','-n','-f','lavfi','-i',f'color=black@0:s={W}x{H}:r={fps}:d={duration},format=rgba']
        filters=[];last='0:v'
        for i,(name,layer) in enumerate(layers,1):
            start,end,fadein,fadeout=p['timing'][name]
            if not (0<=start<end<=duration and min(fadein,fadeout)>=0 and fadein+fadeout<=end-start):raise ValueError(name)
            bbox=layer.getbbox();path=Path(folder)/f'{i}.png';layer.crop(bbox).save(path)
            args+=['-loop','1','-framerate',str(fps),'-i',str(path)]
            ops=['format=rgba']
            if fadein:ops.append(f'fade=t=in:st={start}:d={fadein}:alpha=1')
            if fadeout:ops.append(f'fade=t=out:st={end-fadeout}:d={fadeout}:alpha=1')
            filters.append(f'[{i}:v]'+','.join(ops)+f'[p{i}]')
            filters.append(f"[{last}][p{i}]overlay=x={bbox[0]}:y={bbox[1]}:format=rgb:enable='gte(t,{start})*lt(t,{end})'[v{i}]")
            last=f'v{i}'
        subprocess.run(args+['-filter_complex_threads','2','-filter_complex',';'.join(filters),'-map',f'[{last}]','-t',str(duration),'-an','-c:v','qtrle','-pix_fmt','argb',str(output)],check=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('spec',type=Path);parser.add_argument('output',type=Path)
    args=parser.parse_args();render(args.spec,args.output)
