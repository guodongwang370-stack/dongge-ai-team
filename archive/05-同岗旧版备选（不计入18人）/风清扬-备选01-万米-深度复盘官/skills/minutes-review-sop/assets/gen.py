# -*- coding: utf-8 -*-
from _cls import *

# ---------- b1 六个阶段 ----------
s=S(860)
s.head("一场复盘文档，十三个动作，六个阶段","每一格都是可执行命令，不是心法","01 / 全景")
stages=[("取源","① 取素材全文\n② 落盘逐字稿","transcript.txt",CYAN),
        ("判场","③ 核同场\n④ 定复用或新建","一个结论",PURP),
        ("通读","⑤ 分块读\n⑥ 标信息密度","段落类型表",GREEN),
        ("成稿","⑦ 按档定节\n⑧ 写五件套\n⑨ 配表与提示词","part1 / part2",GOLD),
        ("出图","⑩ 按档画板\n⑪ 逐张目检","b1–b8.svg",PINK),
        ("交付","⑫ 拼 XML 校验\n⑬ 发布回读抽查","文档 URL",RED)]
for i,(t,d,out,c) in enumerate(stages):
    x=72+i*236
    s.rect(x,206,222,66,CARD,14,c)
    s.topbar(x,206,222,c)
    s.text(x+18,250,t,22,c,True)
    s.rect(x,278,222,186,CARD2,14,None)
    for j,ln in enumerate(d.split("\n")):
        s.text(x+16,318+j*32,ln,16,W)
    s.line(x+16,414,x+206,414,LINE,1)
    s.text(x+16,440,"产出："+out,13,G3)
    if i<5: s.arrow(x+226,239,x+232,239,G3,3)
s.text(72,500,"大致耗时占比（经验值，一场 60–90 分钟的分享）",15,G3)
segs=[("取源 + 通读",25,CYAN),("成稿",30,GOLD),("出图 + 目检",35,PINK),("校验发布",10,GREEN)]
x=72
for t,p,c in segs:
    w=int(1456*p/100)
    s.rect(x,514,w-6,50,c,8)
    s.text(x+14,547,f"{t} {p}%",15,DARK,True)
    x+=w
s.rect(72,586,1456,62,CARD2,14,CYAN)
s.text(100,626,"输入是任意形态的素材：妙记、PDF、Word、飞书文档、笔记、贴的文字。",17,CYAN,True)
s.rect(72,662,1456,62,CARD2,14,GOLD)
s.text(100,702,"输出一个数得清的成品：8–16 节 / 2–8 板 / 2–8 表 / 1–6 段提示词 / 表头全上色。",17,GOLD,True)
s.quote(756,"最费时间的不是写，是画板目检。节奏要倒过来：先定骨架，再写，最后集中出图。",GOLD)
s.save("b1.svg")

# ---------- b2 判场 ----------
s=S(830)
s.head("动笔前先判一件事：这场是不是已经写过","三条判据一起看，只产生三种处置","02 / 判场")
s.rect(560,200,480,54,CARD,14,CYAN)
s.topbar(560,200,480,CYAN)
s.text(752,235,"新链接 = 一个 token",19,CYAN,True,"middle")
qs=[("判据一 时长","两篇差 30% 以上，多半是同晚不同段"),
    ("判据二 主题","章节标题关键词重合不到三成，就不是同一场"),
    ("判据三 人名与数字","既有文档里能不能搜到这条里的原话")]
for i,(t,d) in enumerate(qs):
    x=72+i*496
    s.rect(x,280,460,120,CARD,14,PURP)
    s.topbar(x,280,460,PURP)
    s.text(x+22,322,t,19,W,True)
    s.text(x+22,356,d,14,G3)
s.rect(380,418,840,54,CARD2,14,PURP)
s.text(800,453,"三条判据合起来看，不单独用一条下结论",17,PURP,True,"middle")
ans=[("完全同场","直接用既有文档，只补漏，不新建",GREEN),
     ("同晚不同段","以更长、更全那份为底稿，短的只补细节",GOLD),
     ("不同场","新建一篇，按对应档位重做",CYAN)]
for i,(t,d,c) in enumerate(ans):
    x=72+i*496
    s.rect(x,494,460,110,CARD,14,c)
    s.topbar(x,494,460,c)
    s.text(x+22,536,t,18,c,True)
    s.text(x+22,572,d,13,G3)
s.rect(72,628,1456,64,CARD2,14,RED)
s.text(100,668,"反面做法：两篇都写、各写一半。同一场两篇一旦说法不一致，用户会先怀疑你，再怀疑内容。",16,RED,True)
s.quote(706,"同场就复用，不同场才新建。判断成本一分钟，判错成本一整天。",GOLD)
s.save("b2.svg")

# ---------- b3 三类场次骨架 ----------
s=S(900)
s.head("节数不写死，节节是判断","三档共用一副骨架，只调节次分配","03 / 骨架")
cols=[("轻量档 · 8 节",[("时间结构",1),("核心方法",2),("案例拆解",2),("算账与边界",1),("坑与反例",1),("收口",1)],GOLD),
      ("标准档 · 12 节",[("时间结构",1),("核心方法",3),("案例拆解",3),("算账与边界",2),("坑与反例",2),("收口",1)],CYAN),
      ("深度档 · 16 节",[("时间结构",1),("核心方法",4),("案例拆解",4),("算账与边界",3),("坑与反例",2),("收口",2)],GREEN)]
for i,(title,seg, c) in enumerate(cols):
    x=72+i*496
    s.text(x,240,title,19,c,True)
    for j,(name,n) in enumerate(seg):
        y=258+j*62
        s.rect(x,y,460,54,CARD,10,None)
        s.topbar(x,y,460,c,5)
        s.text(x+18,y+36,name,17,W,True)
        s.text(x+440,y+36,str(n),22,c,True,"end")
        s.text(x+404,y+36,"节",13,G3,None,"end")
s.rect(72,646,1456,62,CARD2,14,G1)
s.text(100,686,"轻量 8、标准 12、深度 16：同一副骨架按档缩放。撑不起就降档，不要注水。",16,G1)
s.rect(72,720,1456,62,CARD2,14,GOLD)
s.text(100,760,"短场不靠拆事实，靠拆判断；拆到档位上限就停，剩下的留给下一篇。",16,GOLD,True)
s.quote(798,"每节标题必须是一句能被反驳的话；只写「关于知识库」的，都是目录，不是节。",GOLD)
s.save("b3.svg")

# ---------- b4 单节五件套 ----------
s=S(880)
s.head("一节的固定五件套，缺一件就不成节","从上到下按这个顺序写，读者三秒抓住判断","04 / 单节结构")
rows=[("① h1 标题","N｜一句可被反驳的判断，不超过 24 字",GOLD),
      ("② 高亮块","一句话结论，加粗，替代摘要",CYAN),
      ("③ 正文两到三段","每段最多两句，先事实后判断",G3),
      ("④ 表 / 板 / 提示词","三者至少一个，承载对照、结构或可复制动作",GREEN),
      ("⑤ 动作句","以「动作：」开头，今天能做的具体一步",PINK)]
y=206
for i,(t,d,c) in enumerate(rows):
    s.rect(300,y,1228,86,CARD,14,None)
    s.topbar(300,y,1228,c,7)
    s.text(326,y+38,t,20,c if i!=2 else W,True)
    s.text(326,y+70,d,15,G3)
    s.text(160,y+56,str(i+1),44,"#3F4753",True,"middle")
    y+=92
s.rect(72,676,1456,64,CARD2,14,G1)
s.text(100,716,"一节只允许一个中心判断。出现第二个判断，就让它另起一节，或者删掉。",16,G1)
s.quote(760,"读者不是来听完整过程的，是来拿走判断的；过程只在支撑判断时出现。",GOLD)
s.save("b4.svg")

# ---------- b5 几何边界 ----------
s=S(900)
s.head("画布的四条硬边界，压线就是事故","左边是一张 1600×880 的板，右边是四条规则","05 / 几何")
ox,oy=120,206; sc=0.52
s.rect(ox,oy,int(1600*sc),int(880*sc),"#101318",10,"#39404A")
def zy(v): return oy+int(v*sc)
def zh(v): return int(v*sc)
s.rect(ox,zy(0),int(1600*sc),zh(178),"#1A2030",0,None)
s.text(ox+14,zy(120),"标题区 0–178",15,CYAN,True)
s.rect(ox,zy(196),int(1600*sc),zh(504),"#12241C",0,None)
s.text(ox+14,zy(560),"内容区 200 起",15,GREEN,True)
s.rect(ox,zy(700),int(1600*sc),zh(90),"#2A2113",0,GOLD)
s.text(ox+14,zy(756),"金句条 占 90",15,GOLD,True)
s.line(ox,zy(870),ox+int(1600*sc),zy(870),RED,2,"6,6")
s.text(ox+14,zy(838),"底部安全线 = 画布高 − 10",13,RED)
rules=[("金句条 y + 90 ≤ 画布高 − 10","差 5 像素，导出就少一条边",RED),
       ("内容起点 ≥ 200","标题区占位到 178，压上去必重叠",GOLD),
       ("柱状图最高点 ≥ 200","柱子撞进标题区，一眼就废",CYAN),
       ("卡片文字显式写两行","按字数硬切，中文必断词",PURP)]
for i,(t,d,c) in enumerate(rules):
    y=206+i*112
    s.rect(1020,y,508,100,CARD,14,None)
    s.topbar(1020,y,508,c)
    s.text(1042,y+42,t,15,c,True)
    s.text(1042,y+74,d,14,G3)
s.rect(72,700,900,64,CARD2,14,LINE)
s.text(100,740,"1600 宽的板，正文最小 15 号；插进文档还要缩一半，再小就没人看得见。",15,G1)
s.quote(786,"画板是第二套正文。挤不下就删字，不要缩字号。",GOLD)
s.save("b5.svg")

# ---------- b6 交付清单 + 返工成本 ----------
s=S(850)
s.head("交付前过一遍这十二项，一项不过就别发","四栏各三项，最后一行是返工成本","06 / 验收")
groups=[("结构",["h1 数与档位一致","表格 2–8 张、表头上色","提示词 1–6 段内联"],CYAN),
        ("内容 · 判断",["每节都有高亮块","每节只有一个中心判断","数字含混处保留原话"],GOLD),
        ("内容 · 纪律",["第一人称，无讲者履历","无溯源、无讲课点评","画板 2–8 张，无简单列表"],GREEN),
        ("观感",["逐张截图看过","无溢出、裁切、断词","回读后抽查两张画板"],PINK)]
for gi,(gname,items,c) in enumerate(groups):
    x=72+gi*364
    s.text(x,238,gname,19,c,True)
    for i,it in enumerate(items):
        y=258+i*76
        s.rect(x,y,340,64,CARD2,10,None)
        s.text(x+14,y+40,"✓",19,c,True)
        s.text(x+40,y+40,it,14,W)
s.text(72,512,"返工成本：改得越晚越贵",16,G3)
costs=[("结构（h1 / 表）","1 分钟","改一行标签",GREEN),("正文口径","10 分钟","重写一段",GOLD),
       ("画板重画","30 分钟","重画加重截",PINK),("发布后返工","重发一篇","用户已看过旧版",RED)]
for i,(t,lab,sub,c) in enumerate(costs):
    x=72+i*368
    s.rect(x,530,352,90,CARD,14,None)
    s.topbar(x,530,352,c)
    s.text(x+18,572,t,15,G3)
    s.text(x+18,604,lab,22,c,True)
    s.text(x+130,602,sub,13,G3)
s.rect(72,644,1456,64,CARD2,14,RED)
s.text(100,684,"最容易漏的两项：表头没上色（回读才发现全篇黑白）、金句条被裁（截图看着没事，插进文档才露）。",15,RED,True)
s.quote(724,"十二项全过才发布；有一项不过就改，不要靠说明文字补。",GOLD)
s.save("b6.svg")
print("ok")

# ---------- b7 安装三步 ----------
s=S(860)
s.head("一个包裹，三步装上，下一场就能自己跑","上面三步，下面包的结构与装完的验收五问","07 / 安装")
steps=[("① 解压到技能目录","把整个文件夹放进 skills 目录，\n不要只拷 SKILL.md","一个目录，不是散文件",CYAN),
       ("② 确认能被触发","frontmatter 的 name 与\ndescription 必须写实","写泛了永远不触发",GOLD),
       ("③ 跑一场旧素材","拿写过的一场重跑，\n章节数并排比","对得上才算装成功",GREEN)]
for i,(t,d,note,c) in enumerate(steps):
    x=72+i*492
    s.rect(x,200,460,170,CARD,14,None)
    s.topbar(x,200,460,c)
    s.text(x+20,244,t,19,c,True)
    for j,ln in enumerate(d.split("\n")):
        s.text(x+20,282+j*26,ln,15,W)
    s.text(x+20,352,note,13,G3)
    if i<2: s.arrow(x+464,285,x+484,285,G3,3)
s.text(72,410,"包的结构：三层，少一层就跑不起来",16,G3)
s.text(950,410,"装完的验收五问：五个都对才算过",16,G3)
tree=[("minutes-review-sop/","一层目录，名字与 name 字段一致",GOLD),
      ("SKILL.md","触发靠 description，规则读它指向的文件",CYAN),
      ("references/sop-16-sections.md","规则全文，冲突时以它为准",PURP),
      ("assets/_cls.py","画板基类，六个方法，改一张不影响别的",GREEN),
      ("assets/gen.py 与 b1–b8.svg","可跑样板，照着改内容，不从零画",PINK)]
for i,(nm,d,c) in enumerate(tree):
    y=428+i*42
    s.text(84+(0 if i==0 else 24),y+27,nm,14,c,True)
    s.text(430,y+27,d,12.5,G3)
qs=["节数与档位一致，编号连续",
    "字数达到档位下限",
    "表数按档位，表头带色",
    "板数按档位，挂上不空",
    "代码块按档位，能复制"]
for i,q in enumerate(qs):
    y=428+i*42
    s.rect(950,y,578,36,CARD2,8,None)
    s.text(966,y+25,"✓",15,GREEN,True)
    s.text(992,y+25,q,14,W)
s.rect(72,660,1456,64,CARD2,14,RED)
s.text(100,700,"装错的两个典型：只给一份 md，没有 assets，画板当场画不出来；description 写成「文档整理」，用户说复盘时它永远不触发。",15,RED,True)
s.quote(748,"装 skill 不是复制文件，是让它在正确的时机被叫到。名字和描述写不对，内容再全也用不上。",GOLD)
s.save("b7.svg")
print("b7 ok")

# ---------- b8 风格总规范 ----------
s=S(860)
s.head("风格不是审美，是写死的规则","三栏：文档排版、编号层级、画板视觉","08 / 风格")
cols=[("文档排版",["标题后空一行，段落间空一行","一段最多两句，超了就断段","重点加粗，关键数字再加色","每节开头先一个高亮块结论","图与代码块前后各空一行","并列内容用列表，不写长段"],CYAN),
      ("编号层级",["一级 1、2、3，全篇连续","二级 1.1、1.2，挂在节下","三级 1.1.1，最多到三级","禁中文序号，禁一、二、三","正文与目录编号必须一致","提示词按节号内联，不进附录"],GOLD),
      ("画板视觉",["黑底 #0E1013，宽 1600","卡片加顶部 7px 色条","字号 15–22，不翻倍放大","满版铺满，四周不留白带","板型不重复，不连用","禁止简单卡片列表"],PINK)]
for i,(t,items,c) in enumerate(cols):
    x=72+i*492
    s.rect(x,200,460,300,CARD,14,None)
    s.topbar(x,200,460,c)
    s.text(x+20,244,t,20,c,True)
    for j,it in enumerate(items):
        s.text(x+20,290+j*36,it,15,W)
s.text(72,536,"色板是语义，不是装饰：同一颜色全文只表示一件事",16,G3)
sw=[("金 判断",GOLD),("青 结构",CYAN),("绿 正向",GREEN),("红 警戒",RED),("紫 并列",PURP)]
for i,(nm,c) in enumerate(sw):
    x=72+i*290
    s.rect(x,552,272,58,c,8)
    s.text(x+16,588,nm,16,DARK,True)
s.rect(72,632,1456,62,CARD2,14,G1)
s.text(100,672,"风格统一的作用只有一个：读者不用每翻一页重新适应一次版式，注意力全落在判断上。",16,G1)
s.quote(738,"规则写不死，风格就会漂移；漂移三次，这套产线就没人愿意读了。",GOLD)
s.save("b8.svg")
print("b8 ok")
