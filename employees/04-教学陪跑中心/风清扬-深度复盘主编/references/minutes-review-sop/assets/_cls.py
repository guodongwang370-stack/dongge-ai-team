# -*- coding: utf-8 -*-
BG="#0E1013"; CARD="#14171C"; CARD2="#1C2027"; LINE="#2A2F36"
W="#F5F6F7"; G1="#A9B0BA"; G2="#6A717B"; G3="#9AA1AA"
GOLD="#F2B63C"; CYAN="#3CC8E0"; PURP="#9B8CFF"; GREEN="#4BD08B"; RED="#F2705E"; PINK="#F08AB4"
DARK="#12141A"

def esc(s): return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

class S:
    def __init__(self,h,w=1600):
        self.h=h; self.w=w; self.o=[]
    def add(self,s): self.o.append(s)
    def rect(self,x,y,w,h,fill,rx=16,stroke=None,sw=2):
        st=f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{st}/>')
    def topbar(self,x,y,w,col,h=7):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{col}"/>')
    def text(self,x,y,t,size=20,color=W,bold=False,anchor="start"):
        fw=' font-weight="bold"' if bold else ' font-weight="normal"'
        self.add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}"{fw} text-anchor="{anchor}">{esc(t)}</text>')
    def line(self,x1,y1,x2,y2,color=LINE,sw=2,dash=None):
        d=f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}"{d}/>')
    def poly(self,pts,color=LINE,sw=2):
        p=" ".join(f"{a},{b}" for a,b in pts)
        self.add(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{sw}"/>')
    def circ(self,cx,cy,r,fill,tx=None,ts=18,tc=DARK):
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>')
        if tx is not None: self.text(cx,cy+6,str(tx),ts,tc,True,"middle")
    def ring(self,cx,cy,r,color,sw=2):
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="{sw}"/>')
    def arrow(self,x1,y1,x2,y2,color=GOLD,sw=3):
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}" marker-end="url(#a{color[1:]})"/>')
    def cross(self,cx,cy,r,color=RED,sw=3):
        self.line(cx-r,cy-r,cx+r,cy+r,color,sw); self.line(cx-r,cy+r,cx+r,cy-r,color,sw)
    def head(self,title,sub,tag=None):
        self.text(72,96,title,50,W,True)
        s2=self
        s2.text(72,146,sub,24,G3)
        if tag: s2.text(1528,98,tag,20,"#5F6670",False,"end")
        s2.line(72,178,1528,178)
    def quote(self,y,t,color=GOLD,bg="#2A2113"):
        self.rect(72,y,1456,90,bg,14,color)
        self.rect(72,y,8,90,color,4)
        self.text(112,y+56,t,26,W,True)
    def svg(self):
        body="".join(self.o)
        marks="".join(f'<marker id="a{c[1:]}" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="{c}"/></marker>' for c in [GOLD,CYAN,PURP,GREEN,RED,G3,"#3A4049"])
        # 2026-12-25 栋哥要求：画板所有字体放大两倍。
        # 做法：字号基准由 15-22 提到 30-44（主标题 50），并按行数自适应画布高度；画布宽度保持 1600，避免飞书画板左右留白。
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}">'
                f'<defs>{marks}</defs>'
                f'<rect x="-80" y="-80" width="{self.w+160}" height="{self.h+160}" fill="{BG}"/>{body}</svg>')
    def save(self,p): open(p,"w").write(self.svg())

