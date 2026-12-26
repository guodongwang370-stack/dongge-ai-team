#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""转化型 IP 观点文 → 摸鱼绿排版"""
import re, html as _h

FONT = "-apple-system,BlinkMacSystemFont,'PingFang SC','Hiragino Sans GB','Microsoft YaHei',sans-serif"
POSTER = "https://mmbiz.qpic.cn/mmbiz_jpg/ZfX4RHZFHqWlzFtqoYiarBFh3u02Cjoic7WhHGdUCrsXuIflU05zdniaYUTh2xpADDGlicpwzNjsABOF20kQ3ibGDlMWTEPLWqKHazJprTAOTLGc/0?wx_fmt=jpeg"

def leaf(t):
    return f'<span leaf="">{t}</span>'

_MARK = re.compile(r"\*\*(.+?)\*\*|\+\+(.+?)\+\+|==(.+?)==")

def _styled(kind, txt):
    txt = _h.escape(txt, quote=False)
    if kind == 0:
        return f'<strong style="color:#059669;">{leaf(txt)}</strong>'
    if kind == 1:
        return f'<span style="border-bottom:2px solid #A7F3D0;font-weight:600;">{leaf(txt)}</span>'
    return ('<span style="background:linear-gradient(120deg,#FDE68A 0%,rgba(255,255,255,0) 100%);'
            f'padding:0 4px;border-radius:2px;font-weight:600;color:#111827;">{leaf(txt)}</span>')

def inline(t):
    out, pos = [], 0
    for m in _MARK.finditer(t):
        if m.start() > pos:
            out.append(leaf(_h.escape(t[pos:m.start()], quote=False)))
        idx = [i for i, g in enumerate(m.groups()) if g is not None][0]
        out.append(_styled(idx, m.group(idx + 1)))
        pos = m.end()
    if pos < len(t):
        out.append(leaf(_h.escape(t[pos:], quote=False)))
    return ''.join(out)

# ---------- 组件 ----------
def p(t, mb=16):
    return f'<p style="margin-bottom:{mb}px;font-size:14px;line-height:1.9;text-align:justify;">{inline(t)}</p>'

def quote(t):
    return ('<section style="background:#F9FAFB;border:1px dashed #D1D5DB;border-radius:8px;padding:12px 16px;margin-bottom:24px;text-align:justify;">'
            f'<p style="font-size:14px;color:#374151;margin:0;line-height:1.7;">{inline(t)}</p></section>')

def oneliner(text, guide=""):
    g = f'<p style="font-size:12px;color:#9CA3AF;margin:0 0 6px;line-height:1.5;">{leaf(guide)}</p>' if guide else ''
    return ('<section style="background:#FFF;border:1px dashed #BBF7D0;border-radius:8px;padding:14px 16px;margin-bottom:24px;text-align:center;">'
            + g +
            f'<p style="margin:0;line-height:1.6;"><span style="font-size:15px;color:#059669;font-weight:bold;border-bottom:3px solid #FDE68A;padding-bottom:2px;">{leaf(text)}</span></p></section>')

def divider(text):
    return (f'<p style="font-size:14px;margin-bottom:20px;text-align:center;color:#059669;font-weight:700;letter-spacing:1px;'
            f'border-top:1px solid #F3F4F6;border-bottom:1px solid #F3F4F6;padding:12px 0;">{leaf(text)}</p>')

def green_info(t):
    return ('<section style="background:#F0FDF4;padding:12px 16px;border-radius:8px;border:1px solid #BBF7D0;margin-bottom:20px;">'
            f'<p style="font-size:13px;color:#374151;margin:0;line-height:1.7;text-align:justify;">{inline(t)}</p></section>')

def yellow_warn(t):
    return ('<section style="background:#FFFBEB;border:1px solid #FDE68A;border-radius:12px;padding:12px 16px;margin-bottom:20px;">'
            f'<p style="font-size:13px;color:#92400E;margin:0;font-weight:700;line-height:1.7;">{leaf(t)}</p></section>')

def three_col(cards):
    out = []
    for i, (t, d) in enumerate(cards):
        if i == 0:
            out.append('<section style="flex:1;text-align:center;padding:10px 8px;background:linear-gradient(135deg,#059669,#10B981);border-radius:8px;">'
                       f'<p style="font-size:13px;font-weight:800;color:#fff;margin:0 0 3px;">{leaf(t)}</p>'
                       f'<p style="font-size:10px;color:rgba(255,255,255,0.8);margin:0;line-height:1.5;">{leaf(d)}</p></section>')
        else:
            out.append('<section style="flex:1;text-align:center;padding:10px 8px;background:#fff;border:1px solid #E5E7EB;border-radius:8px;">'
                       f'<p style="font-size:13px;font-weight:800;color:#111827;margin:0 0 3px;">{leaf(t)}</p>'
                       f'<p style="font-size:10px;color:#9CA3AF;margin:0;line-height:1.5;">{leaf(d)}</p></section>')
    return ('<section style="background:#F9FAFB;padding:16px;border-radius:12px;border:1px solid #F3F4F6;margin-bottom:24px;">'
            '<section style="display:flex;align-items:stretch;justify-content:center;gap:6px;">'
            + ''.join(out) + '</section></section>')

def flow(steps, footer="", arrow="→"):
    out = []
    for i, (t, d) in enumerate(steps):
        if i:
            out.append(f'<section style="display:flex;align-items:center;color:#D1D5DB;font-size:14px;padding:0 4px;">{leaf(arrow)}</section>')
        if i == 0:
            out.append('<section style="flex:1;text-align:center;padding:10px 8px;background:linear-gradient(135deg,#059669,#10B981);border-radius:8px;">'
                       f'<p style="font-size:13px;font-weight:800;color:#fff;margin:0 0 3px;">{leaf(t)}</p>'
                       f'<p style="font-size:10px;color:rgba(255,255,255,0.8);margin:0;line-height:1.5;">{leaf(d)}</p></section>')
        elif i == len(steps) - 1:
            out.append('<section style="flex:1;text-align:center;padding:10px 8px;background:#fff;border:1px solid #A7F3D0;border-radius:8px;">'
                       f'<p style="font-size:13px;font-weight:800;color:#059669;margin:0 0 3px;">{leaf(t)}</p>'
                       f'<p style="font-size:10px;color:#9CA3AF;margin:0;line-height:1.5;">{leaf(d)}</p></section>')
        else:
            out.append('<section style="flex:1;text-align:center;padding:10px 8px;background:#fff;border:1px solid #E5E7EB;border-radius:8px;">'
                       f'<p style="font-size:13px;font-weight:800;color:#111827;margin:0 0 3px;">{leaf(t)}</p>'
                       f'<p style="font-size:10px;color:#9CA3AF;margin:0;line-height:1.5;">{leaf(d)}</p></section>')
    f = (f'<p style="font-size:12px;color:#9CA3AF;text-align:center;margin:12px 0 0;letter-spacing:0.5px;">{leaf(footer)}</p>') if footer else ''
    return ('<section style="background:#F9FAFB;padding:16px;border-radius:12px;border:1px solid #F3F4F6;margin-bottom:24px;">'
            '<section style="display:flex;align-items:stretch;justify-content:center;gap:6px;">'
            + ''.join(out) + '</section>' + f + '</section>')

def pills(items):
    out = []
    for title, desc in items:
        out.append('<section style="margin-bottom:14px;">'
                   '<p style="margin:0 0 6px;">'
                   '<span style="display:inline-block;font-size:13px;font-weight:700;color:#059669;background:rgba(5,150,105,0.08);padding:3px 10px;border-radius:999px;">'
                   '<span style="display:inline-block;width:6px;height:6px;background:#059669;border-radius:50%;margin-right:5px;vertical-align:middle;"><span leaf=""><br></span></span>'
                   f'{leaf(title)}</span></p>'
                   + (f'<p style="font-size:13px;color:#4B5563;margin:0;line-height:1.7;text-align:justify;">{leaf(desc)}</p>' if desc else '')
                   + '</section>')
    return f'<section style="margin-bottom:10px;">{"".join(out)}</section>'

def ordered(items):
    out = []
    for i, (t, d) in enumerate(items):
        txt = f'<strong style="color:#059669;">{leaf(t)}</strong>' + (('　' + inline(d)) if d else '')
        out.append('<section style="display:flex;align-items:flex-start;gap:10px;margin-bottom:12px;">'
                   f'<span style="display:inline-flex;align-items:center;justify-content:center;width:22px;height:22px;background:#059669;color:#fff;font-size:11px;font-weight:700;border-radius:50%;flex-shrink:0;margin-top:2px;">{leaf(str(i+1))}</span>'
                   f'<p style="font-size:14px;color:#374151;margin:0;line-height:1.9;flex:1;">{txt}</p></section>')
    return f'<section style="margin-bottom:24px;">{"".join(out)}</section>'

def table(headers, rows):
    def nw(t):
        return 'white-space:nowrap;' if len(str(t)) <= 6 else ''
    th = ''.join(f'<th style="background:#059669;color:#fff;font-weight:700;padding:8px 12px;text-align:left;{nw(h)}">{leaf(h)}</th>' for h in headers)
    trs = []
    for i, r in enumerate(rows):
        bg = 'background:#F9FAFB;' if i % 2 else ''
        tds = ''.join(f'<td style="padding:8px 12px;border-bottom:1px solid #E5E7EB;color:#374151;{bg}{nw(c)}">{leaf(c)}</td>' for c in r)
        trs.append(f'<tr>{tds}</tr>')
    return ('<section style="margin-bottom:24px;overflow-x:auto;">'
            '<table style="width:100%;border-collapse:collapse;font-size:13px;">'
            f'<thead><tr>{th}</tr></thead><tbody>{"".join(trs)}</tbody></table></section>')

def sub(t):
    return (f'<p style="font-size:15px;font-weight:900;color:#111827;margin:28px 0 16px;">'
            f'<span style="background:linear-gradient(180deg,transparent 65%,#FDE68A 65%);padding:0 4px;">{leaf(t)}</span></p>')

def case(t, body):
    return ('<section style="margin-bottom:24px;">'
            '<section style="display:flex;align-items:center;gap:8px;margin-bottom:10px;">'
            f'<span style="display:inline-block;background:#E5E7EB;color:#6B7280;font-size:10px;font-weight:700;padding:2px 8px;border-radius:12px;">{leaf("案例")}</span>'
            f'<h4 style="font-size:15px;font-weight:800;color:#111827;margin:0;">{leaf(t)}</h4>'
            '</section>' + body + '</section>')

def img(src, w="100%"):
    return ('<section style="text-align:center;margin-bottom:24px;border-radius:12px;overflow:hidden;">'
            f'<img src="{src}" style="width:{w};display:block;margin:0 auto;border-radius:12px;" /></section>')

def chapter(num, cn, en, body, first=False):
    mt = '16px' if first else '48px'
    pnum = '///' if num == '///' else num
    plabel = 'LAST' if num == '///' else 'PART'
    return (f'<section style="margin-top:{mt};margin-bottom:32px;padding:0 20px;">'
            '<section style="display:flex;align-items:center;gap:16px;margin-bottom:24px;">'
            '<section style="text-align:center;flex-shrink:0;">'
            f'<p style="margin:0;font-size:28px;font-weight:900;color:#059669;line-height:1;letter-spacing:-2px;">{leaf(pnum)}</p>'
            f'<p style="margin:0;font-size:8px;font-weight:700;color:#D1D5DB;letter-spacing:2px;">{leaf(plabel)}</p>'
            '</section>'
            '<span style="width:1px;height:36px;background:#E5E7EB;flex-shrink:0;"><span leaf=""><br></span></span>'
            '<section>'
            f'<p style="margin:0 0 1px;font-size:17px;font-weight:900;color:#111827;letter-spacing:0.3px;">{leaf(cn)}</p>'
            f'<p style="margin:0;font-size:11px;font-weight:600;color:#9CA3AF;letter-spacing:1.5px;">{leaf(en)}</p>'
            '</section></section>'
            + body + '</section>')

def toc(items):
    out = []
    for i, (n, t, s) in enumerate(items):
        if i == 0:
            out.append('<section style="display:inline-block;white-space:normal;vertical-align:top;width:110px;background:linear-gradient(135deg,#059669,#10B981);border-radius:12px;padding:12px;margin-right:8px;">'
                       f'<p style="font-size:9px;font-weight:700;color:rgba(255,255,255,0.7);letter-spacing:1px;margin:0 0 5px;">{leaf("PART "+n)}</p>'
                       f'<p style="font-size:13px;font-weight:800;color:#fff;margin:0 0 3px;">{leaf(t)}</p>'
                       f'<p style="font-size:10px;color:rgba(255,255,255,0.7);margin:0;">{leaf(s)}</p></section>')
        else:
            m = ';margin-right:8px;' if n != '///' else ';'
            lab = 'PART ///' if n == '///' else 'PART '+n
            out.append('<section style="display:inline-block;white-space:normal;vertical-align:top;width:110px;background:#fff;border:1px solid #E5E7EB;border-radius:12px;padding:12px' + m + 'box-shadow:0 2px 6px rgba(0,0,0,0.04);">'
                       f'<p style="font-size:9px;font-weight:700;color:#9CA3AF;letter-spacing:1px;margin:0 0 5px;">{leaf(lab)}</p>'
                       f'<p style="font-size:13px;font-weight:800;color:#111827;margin:0 0 3px;">{leaf(t)}</p>'
                       f'<p style="font-size:10px;color:#9CA3AF;margin:0;">{leaf(s)}</p></section>')
    return ('<section style="margin:0 20px 32px;">'
            '<section style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;">'
            f'<p style="font-size:10px;color:#9CA3AF;margin:0;letter-spacing:2px;font-weight:600;">{leaf(str(len(items)-1)+" Parts + Conclusion")}</p>'
            f'<p style="font-size:10px;color:#9CA3AF;margin:0;">{leaf("👉 滑动")}</p></section>'
            '<section style="overflow-x:scroll;-webkit-overflow-scrolling:touch;white-space:nowrap;padding-bottom:8px;">'
            + ''.join(out) + '</section></section>')

def cover():
    return ('<section style="margin:0 0 32px;background:#fff;border:1.5px solid rgba(5,150,105,0.15);border-radius:20px;overflow:hidden;box-shadow:0 4px 20px rgba(0,0,0,0.06);width:100%;">'
            '<section style="padding:32px 28px 28px;">'
            '<section style="display:flex;align-items:center;gap:8px;margin-bottom:28px;">'
            '<span style="width:6px;height:6px;background:#059669;border-radius:50%;"><span leaf=""><br></span></span>'
            f'<span style="font-size:11px;font-weight:700;letter-spacing:3px;color:#059669;">{leaf("TRUST · 转化型 IP")}</span>'
            '<section style="flex:1;height:1px;overflow:hidden;background:linear-gradient(to right,rgba(5,150,105,0.12),transparent);"><span leaf=""><br></span></section>'
            f'<span style="font-size:10px;color:#D1D5DB;font-weight:600;">{leaf("2026.12")}</span></section>'
            '<section>'
            f'<p style="font-size:15px;color:#D1D5DB;margin:0 0 6px;text-decoration:line-through;letter-spacing:0.5px;">{leaf("粉丝越多越好？")}</p>'
            '<p style="font-size:24px;font-weight:900;color:#111827;margin:0;line-height:1.05;letter-spacing:-2px;">'
            + leaf("粉丝涨了") + f'<span style="color:#059669;">{leaf("钱没来")}</span></p>'
            f'<p style="font-size:24px;font-weight:900;color:#059669;margin:0 0 16px;line-height:1.05;letter-spacing:-2px;">{leaf("你缺的是信任")}</p>'
            '<section style="width:48px;height:3px;background:linear-gradient(to right,#059669,#34D399);border-radius:2px;margin-bottom:12px;"><span leaf=""><br></span></section>'
            f'<p style="font-size:13px;color:#9CA3AF;margin:0;line-height:1.7;letter-spacing:0.5px;">{leaf("被看见 · 被理解 · 被信任 · 被选择")}</p>'
            '</section></section>'
            '<section style="background:linear-gradient(135deg,#059669,#10B981);padding:12px 28px;display:flex;align-items:center;justify-content:space-between;">'
            f'<p style="font-size:12px;color:rgba(255,255,255,0.9);margin:0;font-weight:600;letter-spacing:0.5px;">{leaf("栋哥 · AI 商业化实战")}</p>'
            '<section style="display:flex;gap:4px;">'
            f'<span style="background:rgba(255,255,255,0.2);padding:1px 6px;border-radius:3px;font-size:8px;color:#fff;font-weight:600;">{leaf("做 IP")}</span>'
            f'<span style="background:rgba(255,255,255,0.2);padding:1px 6px;border-radius:3px;font-size:8px;color:#fff;font-weight:600;">{leaf("信任资产")}</span>'
            '</section></section></section>')

def footer_cta():
    return ('<section style="background:radial-gradient(circle at center,#F9FAFB 0%,#FFFFFF 100%);border:1px solid #E5E7EB;border-radius:16px;padding:32px 20px;text-align:center;box-shadow:0 4px 12px rgba(0,0,0,0.03);margin:0 20px 24px;">'
            f'<p style="font-size:13px;font-weight:bold;color:#111827;margin-bottom:20px;line-height:1.6;">{leaf("既然看到这里了，如果觉得有用，随手点个赞、在看、转发三连吧。")}</p>'
            '<section style="display:flex;justify-content:center;gap:24px;margin-bottom:16px;">'
            '<section style="text-align:center;cursor:pointer;color:#4B5563;">'
            '<section style="width:40px;height:40px;display:flex;align-items:center;justify-content:center;margin:0 auto 6px;background:#fff;border-radius:12px;box-shadow:0 2px 4px rgba(0,0,0,0.05);border:1px solid #F3F4F6;">'
            '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M14 9V5a3 3 0 0 0-3-3l-4 9v11h11.28a2 2 0 0 0 2-1.7l1.38-9a2 2 0 0 0-2-2.3zM7 22H4a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2h3"></path></svg></section>'
            f'<span style="font-size:10px;font-weight:600;">{leaf("点赞")}</span></section>'
            '<section style="text-align:center;cursor:pointer;color:#4B5563;">'
            '<section style="width:40px;height:40px;display:flex;align-items:center;justify-content:center;margin:0 auto 6px;background:#fff;border-radius:12px;box-shadow:0 2px 4px rgba(0,0,0,0.05);border:1px solid #F3F4F6;">'
            '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="3"></circle><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path></svg></section>'
            f'<span style="font-size:10px;font-weight:600;">{leaf("在看")}</span></section>'
            '<section style="text-align:center;cursor:pointer;color:#059669;">'
            '<section style="width:40px;height:40px;display:flex;align-items:center;justify-content:center;margin:0 auto 6px;background:#ECFDF5;border-radius:12px;box-shadow:0 2px 4px rgba(5,150,105,0.15);border:1px solid #A7F3D0;">'
            '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 18v-4a8 8 0 0 1 8-8h8"></path><polyline points="16 2 20 6 16 10"></polyline></svg></section>'
            f'<span style="font-size:10px;font-weight:600;">{leaf("转发")}</span></section>'
            '</section>'
            f'<p style="font-size:10px;color:#9CA3AF;letter-spacing:1px;margin:0;">{leaf("THANKS FOR READING")}</p></section>')
