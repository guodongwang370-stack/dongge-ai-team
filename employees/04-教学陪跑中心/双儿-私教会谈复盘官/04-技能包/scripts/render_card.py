#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
4K 私教核心卡片渲染器

把一份 JSON 数据渲染成 3840x2400 的黑底六格卡片。

用法：
    python3 render_card.py --data card.json --out card.png
    python3 render_card.py --data card.json --out card.png --chromium /path/to/chrome

后端（自动选择）：
    1. playwright（若已安装）
    2. 无头浏览器直接截图（自动在常见路径里找 chrome-headless-shell / Chromium / Chrome）

JSON 结构见同目录 card.sample.json。

说明：
    1. 视口直接设为 3840x2400，不做截图后放大，保证清晰度。
    2. 输出后会校验 PNG 头里的真实像素尺寸。
    3. 顺手生成一张 1400 宽预览，用来肉眼验中文有没有缺字（macOS 用 sips，其他平台有 pillow 则用 pillow）。
"""

import argparse
import glob
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile

W, H = 3840, 2400

HTML_TMPL = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{
  width:{W}px; height:{H}px; background:#0d1117; color:#e8edf5;
  font-family:"Source Han Sans SC","Noto Sans CJK SC","PingFang SC","Heiti SC","Microsoft YaHei",sans-serif;
  padding:96px 120px 80px; display:flex; flex-direction:column;
}}
.top {{ display:flex; align-items:center; justify-content:space-between; margin-bottom:48px; }}
.pill {{ background:#1b2430; border:1px solid #2b3a4d; color:#9fc4ea;
  font-size:26px; padding:12px 30px; border-radius:40px; letter-spacing:2px; }}
.meta {{ font-size:26px; color:#8b9bb0; letter-spacing:1px; }}
h1 {{ font-size:106px; line-height:1.16; font-weight:800; letter-spacing:-1px; }}
h1 .hl {{ color:{accent}; }}
.sub {{ font-size:33px; color:#9db0c6; margin-top:24px; line-height:1.5; }}
.grid {{ flex:1; display:grid; grid-template-columns:1fr 1fr;
  grid-template-rows:repeat(3,1fr); gap:26px; margin-top:48px; }}
.cell {{ background:#141b24; border-radius:14px; border-left:8px solid var(--c);
  padding:34px 40px 30px; display:flex; flex-direction:column; justify-content:flex-start; }}
.num {{ font-size:42px; font-weight:800; color:var(--c); letter-spacing:1px; }}
.ct {{ font-size:44px; font-weight:700; margin:8px 0 14px; line-height:1.25; }}
.cd {{ font-size:30px; line-height:1.55; color:#a9bacd; }}
.tag {{ margin-top:16px; align-self:flex-start; background:var(--c); color:#0d1117;
  font-size:25px; font-weight:700; padding:8px 22px; border-radius:8px; }}
.bands {{ display:grid; grid-template-columns:repeat(3,1fr); gap:24px; margin-top:30px; }}
.band {{ background:#141b24; border-radius:12px; padding:22px 30px; }}
.band .k {{ font-size:23px; color:#7d8fa4; letter-spacing:2px; }}
.band .v {{ font-size:33px; font-weight:700; margin-top:6px; }}
.quote {{ margin-top:24px; background:#1d1a10; border-left:8px solid {accent};
  padding:24px 38px; font-size:37px; font-weight:700; color:#ffd479; }}
.foot {{ display:flex; justify-content:space-between; align-items:center;
  margin-top:22px; font-size:25px; color:#6e8098; }}
</style>
</head>
<body>
  <div class="top">
    <div class="pill">{pill}</div>
    <div class="meta">{meta}</div>
  </div>
  <h1>{title}</h1>
  <div class="sub">{sub}</div>
  <div class="grid">{cells}</div>
  <div class="bands">{bands}</div>
  <div class="quote">{quote}</div>
  <div class="foot"><div>{fl}</div><div>{fr}</div></div>
</body>
</html>
"""

COLORS = ["#3fb6ff", "#ffcf6e", "#5ee0b0", "#ff9a9a", "#b79bff", "#66d9ef"]


def build_html(d):
    cells = []
    for i, it in enumerate(d["cells"][:6]):
        c = COLORS[i % len(COLORS)]
        cells.append(
            '<div class="cell" style="--c:{c}">'
            '<div class="num">{n:02d}</div>'
            '<div class="ct">{t}</div>'
            '<div class="cd">{b}</div>'
            '<div class="tag">{g}</div>'
            "</div>".format(c=c, n=i + 1, t=it["title"], b=it["body"], g=it["tag"])
        )
    bands = "".join(
        '<div class="band"><div class="k">{k}</div><div class="v">{v}</div></div>'.format(**b)
        for b in d.get("bands", [])
    )
    return HTML_TMPL.format(
        W=W, H=H,
        accent=d.get("accent", "#ffcf6e"),
        pill=d.get("pill", "私教核心总结"),
        meta=d.get("meta", ""),
        title=d.get("title", ""),
        sub=d.get("sub", ""),
        cells="".join(cells),
        bands=bands,
        quote=d.get("quote", ""),
        fl=d.get("foot_left", ""),
        fr=d.get("foot_right", ""),
    )


def find_browser(explicit=None):
    if explicit:
        return explicit
    for name in ("chrome-headless-shell", "chromium", "google-chrome", "chrome"):
        p = shutil.which(name)
        if p:
            return p
    patterns = [
        os.path.expanduser("~/Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell"),
        os.path.expanduser("~/Library/Caches/ms-playwright/chromium-*/chrome-mac*/*.app/Contents/MacOS/*"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
        "/usr/bin/google-chrome",
    ]
    for pat in patterns:
        hits = sorted(glob.glob(pat))
        if hits:
            return hits[-1]
    return None


def render_playwright(html_path, out_path, browser_bin):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        kw = {"args": ["--no-sandbox", "--font-render-hinting=none"]}
        if browser_bin:
            kw["executable_path"] = browser_bin
        b = p.chromium.launch(**kw)
        page = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        page.goto("file://" + os.path.abspath(html_path))
        page.wait_for_timeout(1200)
        page.screenshot(path=out_path, clip={"x": 0, "y": 0, "width": W, "height": H})
        b.close()


def render_headless(html_path, out_path, browser_bin):
    cmd = [
        browser_bin, "--headless", "--disable-gpu", "--hide-scrollbars",
        "--allow-file-access-from-files", "--force-device-scale-factor=1",
        "--window-size=%d,%d" % (W, H),
        "--screenshot=" + out_path,
        "file://" + os.path.abspath(html_path),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    if not os.path.exists(out_path):
        raise RuntimeError("无头浏览器没有产出图片，检查 --chromium 路径")


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise RuntimeError("输出不是 PNG")
    return struct.unpack(">II", head[16:24])


def make_preview(png_path):
    prev = os.path.splitext(png_path)[0] + "_preview.png"
    try:
        from PIL import Image

        im = Image.open(png_path)
        im.thumbnail((1400, 1400))
        im.save(prev)
        return prev
    except ImportError:
        pass
    if shutil.which("sips"):
        subprocess.run(["sips", "-Z", "1400", png_path, "--out", prev],
                       check=True, capture_output=True)
        return prev
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="卡片数据 JSON")
    ap.add_argument("--out", required=True, help="输出 PNG 路径")
    ap.add_argument("--chromium", default=None, help="浏览器可执行文件路径")
    a = ap.parse_args()

    d = json.load(open(a.data, encoding="utf-8"))
    if len(d.get("cells", [])) != 6:
        sys.exit("cells 必须正好 6 条，当前 %d 条" % len(d.get("cells", [])))

    tmp = os.path.join(tempfile.gettempdir(), "card_render.html")
    open(tmp, "w", encoding="utf-8").write(build_html(d))

    browser_bin = find_browser(a.chromium)
    used = None
    try:
        render_playwright(tmp, a.out, browser_bin)
        used = "playwright"
    except ImportError:
        if not browser_bin:
            sys.exit("既没有 playwright，也没找到浏览器。用 --chromium 指定路径。")
        render_headless(tmp, a.out, browser_bin)
        used = "headless:" + browser_bin

    w, h = png_size(a.out)
    if (w, h) != (W, H):
        sys.exit("尺寸不对：%dx%d，应为 %dx%d" % (w, h, W, H))

    print("OK %s  %dx%d  后端 %s" % (a.out, w, h, used))
    prev = make_preview(a.out)
    if prev:
        print("预览 %s（目视检查中文有没有缺字、格子有没有溢出）" % prev)


if __name__ == "__main__":
    main()
