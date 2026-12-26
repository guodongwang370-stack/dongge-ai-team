# -*- coding: utf-8 -*-
"""4K 核心卡片模板：2×2 四块，标题 + 每块一句主张加两行要点。

用法：改 title / sub / cards 后 python3 gen_card.py → card4k.svg
校验：npx -y @larksuite/whiteboard-cli@^0.2.13 -i card4k.svg -f svg --check
"""
import os

W = 1680
BG = "#0d0d13"
C = {"gold": "#fbbf24", "rose": "#ff3d71", "teal": "#00e5c3", "purple": "#a855f7"}
SUB = "#9AA0A6"
FONT = "PingFang SC,Microsoft YaHei,Helvetica Neue,Arial,sans-serif"

title = "主题 · 核心总结"
sub = "2026.12.25 · 一句副标题"

cards = [
    ("最重要的三个判断", "gold", [
        "#第一句主张",
        "支撑事实一。",
        "支撑事实二。",
        "#第二句主张",
        "支撑事实一。",
    ]),
    ("做法与物料", "rose", [
        "#第一步",
        "动作一。",
        "动作二。",
        "#第二步",
        "动作一。",
    ]),
    ("边界与红线", "teal", [
        "#必须守的线",
        "不能做什么。",
        "为什么。",
        "#可以放开的",
        "鼓励做什么。",
    ]),
    ("定位与本周动作", "purple", [
        "#一句话定位",
        "先打哪个点。",
        "#本周就做的三件事",
        "今天做什么，最迟哪天做完。",
    ]),
]


def _w(text, size):
    return sum(size * (1.17 if ord(ch) > 0x2E80 else 0.70) for ch in text)


def wrap(text, size, maxw):
    lines, cur = [], ""
    for ch in text:
        if cur and _w(cur + ch, size) > maxw:
            lines.append(cur); cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def txt(x, y, s, size, color, weight=400):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" '
            f'font-family="{FONT}">{s}</text>')


M, GAP, cols = 70, 32, 2
cw = (W - M * 2 - GAP * (cols - 1)) // cols


def card_h(lines):
    n = 0
    for ln in lines:
        if ln.startswith("#"):
            n += len(wrap(ln[1:], 38, cw - 76)) * 52 + 8
        else:
            n += len(wrap(ln, 31, cw - 76)) * 44 + 4
    return n + 150


chs = [card_h(c[2]) for c in cards]
rows = (len(cards) + cols - 1) // cols
row_h = [max(chs[i * cols:(i + 1) * cols]) for i in range(rows)]
hh = 40 + 82 + 46 + 20
top = 30 + hh + 40
H = top + sum(row_h) + GAP * (rows - 1) + 60

s = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
s += f'<rect x="0" y="0" width="{W}" height="{H}" fill="{BG}"/>'
s += f'<rect x="40" y="30" width="{W - 80}" height="{hh}" rx="24" fill="#101018"/>'
s += f'<rect x="72" y="50" width="9" height="{hh - 52}" rx="4.5" fill="{C["gold"]}"/>'
s += txt(104, 108, title, 76, "#FFFFFF", 700)
s += txt(108, 30 + hh - 26, sub, 34, SUB, 400)

y = top
for r in range(rows):
    x = M
    for c in range(cols):
        i = r * cols + c
        if i >= len(cards):
            break
        label, ck, lines = cards[i]
        col = C[ck]
        ch = row_h[r]
        s += (f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="20" fill="#16161f" '
              f'stroke="{col}" stroke-width="2"/>')
        s += f'<rect x="{x}" y="{y}" width="{cw}" height="7" rx="3.5" fill="{col}"/>'
        ly = y + 74
        for w2 in wrap(label, 44, cw - 76):
            s += txt(x + 34, ly, w2, 44, col, 700); ly += 58
        ly += 14
        for ln in lines:
            if ln.startswith("#"):
                for w2 in wrap(ln[1:], 38, cw - 76):
                    s += txt(x + 34, ly, w2, 38, "#FFFFFF", 700); ly += 52
                ly += 8
            else:
                for w2 in wrap(ln, 31, cw - 76):
                    s += txt(x + 34, ly, w2, 31, "#C9CDD2", 400); ly += 44
                ly += 4
        x += cw + GAP
    y += row_h[r] + GAP

s += "</svg>"
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "card4k.svg")
open(out, "w", encoding="utf-8").write(s)
print("wrote", out, "H =", H)
