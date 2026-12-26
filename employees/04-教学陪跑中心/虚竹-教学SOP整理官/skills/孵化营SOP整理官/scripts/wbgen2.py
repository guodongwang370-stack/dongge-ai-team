# -*- coding: utf-8 -*-
"""深色复杂画板生成器（1280×1280 铺满版 · 容器化排版 · 五版式）

用法示例：
    import wbgen2 as G
    spec = dict(kind="timeline", accent="gold",
        t="第一步：三步走完一条链路",
        s="副标题写这一节的核心判断",
        steps=[("第 1 阶段", "动作名", ["要点一", "要点二"], "teal"), ...],
        c="底部结论条一句话")
    G.write("w01.svg", spec, "./draft")
校验：
    npx -y @larksuite/whiteboard-cli@^0.2.13 -i w01.svg -f svg --check
要求 textOverflow / nodeOverlap / textOcclusion 三项全为 0。

关键约束（白板校验器实测规则）：
1. 每个 text 必须落在足够大的 rect 容器里，wrap 宽度 <= 容器宽 - 2*pad，x = 容器x + pad。
   否则校验器会把文本归给附近最窄的矩形（例如 8px 的色条）并判 textOverflow。
2. 画布铺满：背景 rect 用 100%/100%，内容占 [56, 56] → [1224, 1240]。
3. 卡片内部纵向均分剩余空间，避免大卡片下方大片留白。
4. 禁止同尺寸双层矩形（填充层 + 描边层 = 100% 重叠），渐变合进 fill。
5. 禁止 fill:none 的同心圆/环装饰（bbox 包含关系会被判重叠）。
6. 装饰圆斑必须完全收进画布内；禁止超大背景 rect（会被 fit 成中间一小块）。
"""
import os
import html

W = 1280
M = 56                      # 左右边距
CW = W - 2 * M              # 1168 内容宽
HEAD_Y = 40                 # 标题底板顶
YB = 1128                   # 正文区底
CY = 1152                   # 结论条顶
CH = 88                     # 结论条高 → 1240 收边

BG1, BG2 = "#050816", "#0b1a14"
INK, SUBINK, BODY = "#f8fafc", "#94a3b8", "#e2e8f0"
C = {"teal": "#00e5c3", "rose": "#ff3d71", "purple": "#a855f7",
     "gold": "#fbbf24", "blue": "#4d9bff"}
CARD, LINE, PLATE = "#0e1526", "#23304a", "#0c1322"
FONT = "PingFang SC,Microsoft YaHei,Helvetica Neue,Arial,sans-serif"


def esc(t):
    return html.escape(str(t), quote=True)


def w_of(text, size):
    """文字宽度估算：CJK 按 1.17em，其余按 0.70em。"""
    w = 0.0
    for ch in text:
        w += size * (1.17 if ord(ch) > 0x2E80 else 0.70)
    return w


NOSTART = "，。、；：！？）」』】》%.,;:!?)}"


def units(text):
    """按排版单元切分：英文整词不拆，中文单字，标点单列，换行符保留。"""
    out, buf = [], ""
    for ch in text:
        if ch == "\n":
            if buf:
                out.append(buf); buf = ""
            out.append("\n")
        elif ch.isascii() and ch not in " ":
            buf += ch
        else:
            if buf:
                out.append(buf); buf = ""
            out.append(ch)
    if buf:
        out.append(buf)
    return out


def wrap(text, size, maxw):
    """逐单元试排；标点不顶行首（NOSTART 集合）。"""
    us = units(text)
    lines, cur = [], []
    for u in us:
        if u == "\n":
            lines.append("".join(cur)); cur = []; continue
        if not cur and u == " ":
            continue
        if cur and w_of("".join(cur) + u, size) > maxw:
            if u in NOSTART and len(cur) > 1:
                moved = cur.pop()
                lines.append("".join(cur)); cur = [moved, u]
            else:
                lines.append("".join(cur)); cur = [u]
        else:
            cur.append(u)
    if cur:
        lines.append("".join(cur))
    return lines


def txt(x, y, s, size, color, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" '
            f'text-anchor="{anchor}" font-family="{FONT}">{esc(s)}</text>')


def rect(x, y, w, h, rx=0, fill="none", stroke=None, sw=2, op=None):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"'
    if op is not None:
        s += f' fill-opacity="{op}"'
    if stroke:
        s += f' stroke="{stroke}" stroke-width="{sw}"'
    return s + "/>"


def mix(hexcolor, base, t):
    """把颜色按比例 t 混进底色 base（用于卡片渐变，避免额外覆盖层矩形）"""
    a = hexcolor.lstrip("#"); b = base.lstrip("#")
    out = ""
    for i in (0, 2, 4):
        v = round(int(a[i:i + 2], 16) * t + int(b[i:i + 2], 16) * (1 - t))
        out += f"{v:02x}"
    return "#" + out


def cdefs():
    d = "<defs>"
    d += (f'<linearGradient id="bg" x1="0" y1="0" x2="0.55" y2="1">'
          f'<stop offset="0" stop-color="{BG1}"/><stop offset="1" stop-color="{BG2}"/></linearGradient>')
    for k, v in C.items():
        d += (f'<linearGradient id="gc_{k}" x1="0" y1="0" x2="0" y2="1">'
              f'<stop offset="0" stop-color="{mix(v, CARD, 0.22)}"/>'
              f'<stop offset="0.55" stop-color="{CARD}"/>'
              f'<stop offset="1" stop-color="{CARD}"/></linearGradient>')
        d += (f'<linearGradient id="g_{k}" x1="0" y1="0" x2="0" y2="1">'
              f'<stop offset="0" stop-color="{v}" stop-opacity="0.26"/>'
              f'<stop offset="1" stop-color="{v}" stop-opacity="0.04"/></linearGradient>')
    d += ('<marker id="ah" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto">'
          f'<path d="M0,0 L0,6 L9,3 z" fill="{C["gold"]}"/></marker>')
    d += "</defs>"
    return d


def canvas():
    s = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{W}" viewBox="0 0 {W} {W}">'
    s += cdefs()
    s += '<rect x="0" y="0" width="100%" height="100%" fill="url(#bg)"/>'
    return s


# ---------------- 纵向堆叠排版（先折行，再按剩余高度均分行距） ----------------
def stack(s, x, y, w, h, items, pad=30, maxgap=30):
    """items: [(text, size, color, weight, lineheight, bullet)]"""
    lines = []
    for it in items:
        text, size, color, weight, lh = it[:5]
        bullet = it[5] if len(it) > 5 else False
        body = ("· " + text) if bullet else text
        for ln in wrap(body, size, w - 2 * pad):
            lines.append((ln, size, color, weight, lh))
    n = len(lines)
    total = sum(l[4] for l in lines)
    avail = h - 2 * pad
    gap = 0
    if n > 1 and avail > total:
        gap = min(maxgap, (avail - total) / (n - 1))
    used = total + gap * max(0, n - 1)
    cur = y + pad + max(0.0, (avail - used) / 2)
    for (ln, size, color, weight, lh) in lines:
        s += txt(x + pad, cur + size * 0.84, ln, size, color, weight)
        cur += lh + gap
    return s


def fits(x_w, h, items, pad=30):
    lines = 0
    total = 0
    for it in items:
        text, size, lh = it[0], it[1], it[4]
        bullet = it[5] if len(it) > 5 else False
        body = ("· " + text) if bullet else text
        for _ in wrap(body, size, x_w - 2 * pad):
            lines += 1
            total += lh
    return total <= h - 2 * pad


def shrink(items, d):
    out = []
    for it in items:
        it = list(it)
        it[1] = max(18, it[1] - d)
        it[4] = max(26, it[4] - d - 2)
        out.append(tuple(it))
    return out


def body_items(title, lines, tsz, bsz, tcolor=INK, bcolor=BODY):
    items = [(title, tsz, tcolor, 700, int(tsz * 1.34))]
    for ln in lines:
        if ln.startswith("#"):
            items.append((ln[1:], bsz + 3, INK, 700, int((bsz + 3) * 1.5)))
        else:
            items.append((ln, bsz, bcolor, 400, int(bsz * 1.5), True))
    return items


# ---------------- 标题区 ----------------
def head(title, sub, accent):
    tsz = 56
    maxw = CW - 140
    tl = wrap(title, tsz, maxw)
    while len(tl) > 1 and tsz > 34:
        tsz -= 2
        tl = wrap(title, tsz, maxw)
    sl = wrap(sub, 26, CW - 110) if sub else []
    lh = int(tsz * 1.30)
    pad_top = 26
    title_bottom = HEAD_Y + pad_top + len(tl) * lh
    hh = title_bottom - HEAD_Y + (16 + len(sl) * 36 + 20 if sl else 20)
    s = rect(M, HEAD_Y, CW, hh, 26, PLATE, LINE, 2)
    s += rect(M + 30, HEAD_Y + 26, 8, hh - 52, 4, C[accent])
    ty = HEAD_Y + pad_top + int(tsz * 0.86)
    for ln in tl:
        s += txt(M + 62, ty, ln, tsz, INK, 700); ty += lh
    if sl:
        sy = title_bottom + 16 + 26
        for ln in sl:
            s += txt(M + 64, sy, ln, 26, SUBINK, 400); sy += 36
    return s, HEAD_Y + hh + 36


def concl(text, color):
    col = C[color]
    lines = wrap(text, 28, CW - 130)
    s = rect(M, CY, CW, CH, 20, col, col, 2, 0.10)
    s += rect(M, CY + 10, 8, CH - 20, 4, col)
    ly = CY + (CH + 28) // 2 - (len(lines) - 1) * 18
    for ln in lines:
        s += txt(M + 34, ly, ln, 28, INK, 600); ly += 36
    return s


# ---------------- 版式 1：左右对比 vs ----------------
def v_versus(spec, Y0):
    gap = 112
    w = (CW - gap) // 2
    h = YB - Y0
    s = ""
    for x, item in ((M, spec["left"]), (M + w + gap, spec["right"])):
        title, ck, lines = item
        col = C[ck]
        s += rect(x, Y0, w, h, 22, f"url(#gc_{ck})", col, 2.5)
        s += rect(x, Y0, w, 78, 22, col, None, 0, 0.18)
        s += rect(x, Y0, w, 9, 4.5, col)
        s += txt(x + 30, Y0 + 52, title, 32, col, 700)
        items = body_items("", lines, 32, 27)
        items = items[1:]
        if not fits(w, h - 78, [(i[0], i[1], i[2], i[3], i[4]) + ((i[5] if len(i) > 5 else False),) for i in items], 30):
            items = shrink(items, 1)
        s = stack(s, x, Y0 + 78, w, h - 78, items, 30, 34)
    cx = M + w + gap // 2
    s += f'<circle cx="{cx}" cy="{Y0 + h // 2}" r="52" fill="{PLATE}" stroke="{C["gold"]}" stroke-width="3"/>'
    s += txt(cx, Y0 + h // 2 + 11, "VS", 30, C["gold"], 800, "middle")
    return s


# ---------------- 版式 2：纵向时间轴 ----------------
def v_timeline(spec, Y0):
    steps = spec["steps"]
    n = len(steps)
    gap = 18
    rh = (YB - Y0 - (n - 1) * gap) // n
    ax = M + 32
    s = ""
    s += (f'<line x1="{ax}" y1="{Y0 + rh // 2}" x2="{ax}" y2="{Y0 + (n - 1) * (rh + gap) + rh // 2}" '
          f'stroke="{LINE}" stroke-width="4"/>')
    cx = ax + 34
    cw = W - M - cx
    for i, (label, title, lines, ck) in enumerate(steps):
        y = Y0 + i * (rh + gap)
        col = C[ck]
        s += f'<circle cx="{ax}" cy="{y + rh // 2}" r="27" fill="{col}"/>'
        s += txt(ax, y + rh // 2 + 10, str(i + 1), 27, "#050816", 800, "middle")
        s += rect(cx, y, cw, rh, 18, CARD, col, 2)
        s += rect(cx, y, 9, rh, 4.5, col)
        items = [(label, 23, col, 700, 34)]
        items += [(title, 34, INK, 700, 46)]
        for ln in lines:
            items.append((ln, 26, BODY, 400, 40, True))
        if not fits(cw, rh, items, 26):
            items = shrink(items, 1)
        s = stack(s, cx, y, cw, rh, items, 26, 14)
    return s


# ---------------- 版式 3：中心辐射 ----------------
def v_radial(spec, Y0):
    core = spec["core"]
    cards = spec["cards"]
    n = len(cards)
    cy = Y0 + 196
    r = 150
    s = ""
    s += f'<circle cx="640" cy="{cy}" r="{r}" fill="{PLATE}" stroke="{C["gold"]}" stroke-width="3"/>'
    cl = wrap(core, 31, 262)
    ly = cy - (len(cl) - 1) * 21 + 11
    for ln in cl:
        s += txt(640, ly, ln, 31, INK, 700, "middle"); ly += 42
    gap = 26
    cw = (CW - 2 * gap) // 3
    y = cy + r + 74
    h = YB - y
    for i, (label, title, lines, ck) in enumerate(cards):
        x = M + i * (cw + gap)
        col = C[ck]
        s += (f'<path d="M 640 {cy + r + 4} L {x + cw // 2} {y - 20}" stroke="{col}" stroke-width="2" '
              f'stroke-dasharray="7 7" stroke-opacity="0.75" fill="none"/>')
        s += f'<circle cx="{x + cw // 2}" cy="{y - 20}" r="9" fill="{col}"/>'
        s += rect(x, y, cw, h, 20, f"url(#gc_{ck})", col, 2)
        s += rect(x, y, cw, 9, 4.5, col)
        items = [(label, 23, col, 700, 34)]
        items += [(title, 31, INK, 700, 44)]
        for ln in lines:
            items.append((ln, 25, BODY, 400, 38, True))
        if not fits(cw, h, items, 26):
            items = shrink(items, 1)
        s = stack(s, x, y, cw, h, items, 26, 26)
    return s


# ---------------- 版式 4：阶梯金字塔（核心横幅 + 三柱） ----------------
def v_pyramid(spec, Y0):
    core = spec["core"]
    cards = spec["cards"]
    n = len(cards)
    s = ""
    bw = 620
    s += rect((W - bw) // 2, Y0, bw, 80, 22, C["gold"], C["gold"], 2, 0.13)
    cl = wrap(core, 30, bw - 60)
    if len(cl) > 1:
        cl = wrap(core, 26, bw - 60)
    ly = Y0 + 40 - (len(cl) - 1) * 18 + 10
    for ln in cl:
        s += txt(640, ly, ln, 26 if len(cl) > 1 else 30, INK, 700, "middle"); ly += 40
    top = Y0 + 104
    H = YB - top
    gap = 26
    cw = (CW - 2 * gap) // 3
    ratios = [0.74, 1.0, 0.86] if n == 3 else [0.8 + 0.2 * (i % 2) for i in range(n)]
    for i, (label, title, lines, ck) in enumerate(cards):
        x = M + i * (cw + gap)
        h = int(H * ratios[i])
        y = YB - h
        col = C[ck]
        s += rect(x, y, cw, h, 20, f"url(#gc_{ck})", col, 2)
        s += rect(x, y, cw, 9, 4.5, col)
        items = [(label, 23, col, 700, 34)]
        items += [(title, 32, INK, 700, 44)]
        for ln in lines:
            items.append((ln, 25, BODY, 400, 38, True))
        if not fits(cw, h, items, 26):
            items = shrink(items, 1)
        s = stack(s, x, y, cw, h, items, 26, 24)
    return s


# ---------------- 版式 5：2×2 矩阵 ----------------
def v_matrix(spec, Y0):
    quads = spec["quads"]
    ax, ay = spec.get("ax", ""), spec.get("ay", "")
    s = ""
    ty = Y0
    if ax:
        pw = int(w_of(ax, 21)) + 44
        s += rect(M, ty, pw, 42, 21, C["blue"], C["blue"], 1.5, 0.14)
        s += txt(M + 22, ty + 29, ax, 21, C["blue"], 700)
    if ay:
        pw = int(w_of(ay, 21)) + 44
        s += rect(W - M - pw, ty, pw, 42, 21, C["purple"], C["purple"], 1.5, 0.14)
        s += txt(W - M - pw + 22, ty + 29, ay, 21, C["purple"], 700)
    top = Y0 + 62
    gap = 26
    w = (CW - gap) // 2
    h = (YB - top - gap) // 2
    for i, (label, title, lines, ck) in enumerate(quads):
        r, c = divmod(i, 2)
        x = M + c * (w + gap)
        y = top + r * (h + gap)
        col = C[ck]
        s += rect(x, y, w, h, 20, f"url(#gc_{ck})", col, 2)
        s += rect(x, y, w, 9, 4.5, col)
        items = [(label, 23, col, 700, 34)]
        items += [(title, 34, INK, 700, 46)]
        for ln in lines:
            items.append((ln, 26, BODY, 400, 40, True))
        if not fits(w, h, items, 28):
            items = shrink(items, 1)
        s = stack(s, x, y, w, h, items, 28, 16)
    return s


BUILD = {"timeline": v_timeline, "radial": v_radial, "pyramid": v_pyramid,
         "versus": v_versus, "matrix": v_matrix}


def build(spec):
    s = canvas()
    hsvg, Y0 = head(spec["t"], spec.get("s", ""), spec.get("accent", "gold"))
    s += hsvg
    s += BUILD[spec["kind"]](spec, Y0)
    if spec.get("c"):
        s += concl(spec["c"], spec.get("cc", spec.get("accent", "gold")))
    return s + "</svg>"


def write(name, spec, folder):
    p = os.path.join(folder, name)
    open(p, "w", encoding="utf-8").write(build(spec))
    return p
