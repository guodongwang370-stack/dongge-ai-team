#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小引 · 知识星球发帖官 —— 发稿前自检脚本

用法：
  python3 check_post.py --html 帖子.html --md 群推稿.md
  python3 check_post.py --html 帖子.html --md 群推稿.md --link https://... --names 某甲,某乙

只读文件，不联网，不改文件。
检查项：破折号 / 直角引号 / 咱们 / 固定句 / 三行简介顺序 / 一键复制按钮位置 / 空段落 / 链接 / 姓名残留。
退出码 0 = 全过；1 = 有未通过项。
"""

import argparse
import html as html_mod
import os
import re
import sys

FIXED = "知识创作不容易。如果觉得有收获，欢迎点个赞，也欢迎在评论区留言、收藏，鼓励我继续创作，把更多干货分享给大家。"

# 默认三行署名（服务栋哥时的预设）。换人时改这三行，或用 --bio 传入。
DEFAULT_BIO = [
    "栋哥，企业AI培训与咨询顾问，近15年创业经验深耕To B领域，IP操盘手，栋见会OPC超级个体孵化主理人",
    "近一年约50场企业AI落地服务经验，正在帮助多家企业做FDE陪跑服务。",
    "不只会教工具：结合商业场景与商业思维，把AI赋能到日常工作流与产品设计中，帮用户变现。",
]


def strip_html(s: str) -> str:
    s = re.sub(r"<script.*?</script>", "", s, flags=re.S | re.I)
    s = re.sub(r"<style.*?</style>", "", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = html_mod.unescape(s)
    return s.replace("\xa0", " ")


def extract_copy_region(h: str) -> str:
    """用 div 配对取出 id="copy" 这个 div 的内部 HTML，不被内层标签干扰。"""
    m = re.search(r'<div[^>]*id="copy"[^>]*>', h)
    if not m:
        return ""
    i = m.end()
    depth = 1
    for tag in re.finditer(r"<div\b|</div>", h[i:]):
        if tag.group(0).startswith("</"):
            depth -= 1
        else:
            depth += 1
        if depth == 0:
            return h[i:i + tag.start()]
    return h[i:]


def check_text(name: str, text: str, bio, link, names, require_buttons=None, raw_html=None):
    print(f"== {name} ==")
    ok = True

    def flag(cond, label, detail=""):
        nonlocal ok
        if cond:
            print(f"  [通过] {label}")
        else:
            ok = False
            print(f"  [失败] {label}{(' ' + detail) if detail else ''}")

    dash = text.count("——") + text.count("—")
    print(f"  破折号: {dash}")
    if dash:
        ok = False
    quotes = sum(text.count(c) for c in "「」『』")
    print(f"  直角引号: {quotes}")
    if quotes:
        ok = False
    zan = text.count("咱们")
    print(f"  咱们: {zan}")
    if zan:
        ok = False

    fx = text.count(FIXED)
    print(f"  固定句: {fx}")
    if fx != 1:
        ok = False

    pos = [text.find(b) for b in bio]
    fpos = text.find(FIXED)
    print(f"  简介位置: {pos}")
    if not all(p >= 0 for p in pos):
        ok = False
        print("  [失败] 三行简介缺失")
    elif pos != sorted(pos):
        ok = False
        print("  [失败] 三行简介顺序不对")
    elif not (fpos >= 0 and pos[0] > fpos):
        ok = False
        print("  [失败] 简介不在固定句之后")
    else:
        print("  [通过] 三行简介齐全、顺序对、在固定句后")

    if link:
        n = text.count(link)
        print(f"  链接出现: {n}")
        if n == 0:
            ok = False

    if names:
        for n in [x for x in names if x]:
            c = text.count(n)
            if c:
                ok = False
                print(f"  [失败] 姓名残留 {n} x {c}")
        print("  [通过] 姓名残留检查" if ok else "  [失败] 有姓名残留")

    if require_buttons and raw_html is not None:
        has_btn = 'id="copyBtn"' in raw_html
        copy_i = raw_html.find('id="copy"')
        btn_i = raw_html.find('id="copyBtn"')
        btn_outside = has_btn and copy_i >= 0 and (btn_i < copy_i or btn_i > raw_html.find("</body>"))
        print(f"  一键复制按钮: {has_btn}   按钮在复制区外: {btn_outside}")
        if not (has_btn and btn_outside):
            ok = False
        blank = raw_html.count("&nbsp;</p>")
        print(f"  空段落数: {blank}")

    if require_buttons and raw_html is not None:
        scripts = "ClipboardItem" in raw_html and "execCommand" in raw_html
        print(f"  复制脚本（ClipboardItem + 回落）: {scripts}")
        if not scripts:
            ok = False

    print("  结果:", "全过" if ok else "有未通过项")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--html", required=True)
    ap.add_argument("--md", default="")
    ap.add_argument("--link", default="")
    ap.add_argument("--names", default="", help="不允许出现的姓名，逗号分隔")
    ap.add_argument("--bio", default="", help="三行简介，用 | 分隔；不传用默认三行")
    args = ap.parse_args()

    bio = args.bio.split("|") if args.bio else DEFAULT_BIO
    names = [x.strip() for x in args.names.split(",") if x.strip()]

    all_ok = True

    if args.html:
        if not os.path.exists(args.html):
            print(f"找不到 HTML: {args.html}")
            return 1
        raw = open(args.html, encoding="utf-8").read()
        region = extract_copy_region(raw)
        text = strip_html(region)
        all_ok &= check_text("HTML 正文（复制区）", text, bio, args.link, names, True, raw)

    if args.md:
        if not os.path.exists(args.md):
            print(f"找不到 MD: {args.md}")
            return 1
        md = open(args.md, encoding="utf-8").read()
        all_ok &= check_text("Markdown 群推稿", md, bio, args.link, names)

    print("\n总结果:", "全部通过" if all_ok else "有未通过项，先改再交")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
