# -*- coding: utf-8 -*-
"""教学 SOP 的 XML 生成模板（复制后只改 D 里的内容）

用法：
    python3 gen_doc.py  → 生成 draft.xml
    lark-cli docs +script --command parse --content "@./draft.xml" --format json --as user

要点：段落之间一个 <p></p>；话术用 pre()；重点 <b>；高亮 HL；表格 table()。
"""
import html

TITLE = "2026年12月25日《主题》SOP：一句利益点副标题"

BLUE = 'background-color="rgb(240,244,255)" border-color="rgb(130,167,252)"'
ORANGE = 'background-color="rgb(255,243,240)" border-color="rgb(240,120,100)"'
YELLOW = 'background-color="rgb(255,250,235)" border-color="rgb(255,197,66)"'
GREEN = 'background-color="rgb(240,255,250)" border-color="rgb(0,212,184)"'
TH = 'background-color="rgba(245,246,247,0.9)" vertical-align="top"'
TD = 'vertical-align="top"'
HL = '<span background-color="light-yellow">%s</span>'


def wb(n):
    return '<whiteboard type="svg" path="@./w%02d.svg"></whiteboard>' % n


def p(s):
    return '<p>%s</p>' % s


def blank():
    return '<p></p>'


def h1(s):
    return '<h1 seq="auto">%s</h1>' % s


def h2(s):
    return '<h2 seq="auto">%s</h2>' % s


def pre(caption, code):
    return ('<pre caption="%s" lang="plaintext" wrap="true"><code>%s</code></pre>'
            % (html.escape(caption, quote=True), html.escape(code, quote=False)))


def callout(emoji, style, s):
    return '<callout %s emoji="%s">%s</callout>' % (style, emoji, p(s))


def table(widths, headers, rows):
    cg = '<colgroup>' + ''.join('<col width="%d"/>' % w for w in widths) + '</colgroup>'
    th = ''.join('<th %s>%s</th>' % (TH, p(h)) for h in headers)
    body = ''
    for r in rows:
        body += '<tr>' + ''.join('<td %s>%s</td>' % (TD, p(c)) for c in r) + '</tr>'
    return ('<table>%s<thead><tr>%s</tr></thead><tbody>%s</tbody></table>'
            % (cg, th, body))


D = []
D.append('<title>%s</title>' % TITLE)
D.append(callout("🎯", BLUE, "<b>这份 SOP 解决什么</b>：一句话说清读者拿到它以后能做成什么。"))
D.append(p('日期：2026年12月25日　·　形式：一对一沟通（1 小时 21 分）'))
D.append(blank())

D.append(h1("心法：这里写全篇最想让人记住的那句话"))
D.append(wb(1))
D.append(blank())
D.append(p("先给结论，再展开理由。<b>关键判断加粗</b>，最重要的那句用高亮。"))
D.append(pre("照抄话术 · 为什么这么做",
            "这里原样放逐字稿里的原句，不润色，不改口气，不出现人名。"))
D.append(blank())
D.append(callout("💡", YELLOW, "<b>心法句。</b>" + HL % "最核心的那一句结论。"))

out = "/Users/YOUR_NAME/Desktop/小简-教学SOP整理官/templates/draft.xml"
open(out, "w", encoding="utf-8").write("".join(D))
print("wrote", out)
