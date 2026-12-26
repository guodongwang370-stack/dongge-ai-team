#!/usr/bin/env python3
"""
视频号助手后台数据采集器
=========================
用途：登录视频号助手（channels.weixin.qq.com），进入「视频数据 → 单篇视频」，
自动翻页抓取指定天数内的作品明细，输出结构化 JSON。

运行前提：
1. browser-agent 服务已启动（在该 skill 目录执行）：
   python scripts/browser_agent.py serve --port 8753 --browser chromium --headless false
2. 视频号助手已登录（首次需微信扫码；本机微信快捷登录可自动通过）

用法：
   python collect_video_data.py --days 30 --out data/posts_last30d.json
   python collect_video_data.py --days 7  --out data/posts_7d.json

字段：标题/发布时间/完播率/平均播放时长/播放/点赞/推荐/评论/关注/分享/转发聊天和朋友圈/...
"""
import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

AGENT_SCRIPT = Path.home() / ".workbuddy/skills/browser-agent/scripts/browser_agent.py"
PYTHON = Path.home() / ".workbuddy/binaries/python/envs/default/bin/python"
PORT = 8753

# 表格列顺序（视频号助手后台「单篇视频」表头）
COLUMNS = [
    "title", "date", "finish_rate", "avg_watch", "views", "likes",
    "recommends", "comments", "follows", "shares", "share_chat",
    "ring", "status", "cover", "wecom_click", "wecom_users",
    "add_contact", "add_contact_users",
]


def call(method: str, params: dict) -> dict:
    """调用 browser-agent 的 JSON-RPC 指令。"""
    cmd = [str(PYTHON), str(AGENT_SCRIPT), "call", method, json.dumps(params, ensure_ascii=False)]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if r.returncode != 0 or not r.stdout.strip():
        raise RuntimeError(f"browser-agent {method} 失败: {r.stderr[:300]}")
    return json.loads(r.stdout.strip().splitlines()[-1])


def eval_js(js: str) -> object:
    """在页面执行 JS，返回 result 字段。"""
    res = call("eval", {"js": js})
    if not res.get("ok"):
        raise RuntimeError(f"eval 失败: {res.get('error')}")
    return res.get("result")


EXTRACT_JS = """(()=>{
const fs=[...document.querySelectorAll('iframe')];
for(const f of fs){
  let d; try{d=f.contentDocument}catch(e){continue}
  if(!d||!d.body)continue;
  const rows=[...d.querySelectorAll('table tr')];
  if(rows.length<3)continue;
  const next=[...d.querySelectorAll('a')].find(a=>a.innerText.trim()==='下一页');
  const data=rows.slice(1).map(r=>[...r.querySelectorAll('td')].map(c=>c.innerText.trim()));
  return JSON.stringify({hasNext:!!next&&!/disabled/.test(next.className),data:data});
}
return JSON.stringify({error:'nf'});
})()"""

CLICK_SINGLE_JS = """(()=>{
const fs=[...document.querySelectorAll('iframe')];
for(const f of fs){let d;try{d=f.contentDocument}catch(e){continue}
if(!d||!d.body)continue;
const a=[...d.querySelectorAll('*')].find(e=>e.childElementCount===0&&e.textContent.trim()==='单篇视频');
if(a){a.click();return 'ok';}}
return 'nf';})()"""

CLICK_NEXT_JS = """(()=>{
const fs=[...document.querySelectorAll('iframe')];
for(const f of fs){let d;try{d=f.contentDocument}catch(e){continue}
if(!d||!d.body)continue;
const a=[...d.querySelectorAll('a')].find(x=>x.innerText.trim()==='下一页');
if(a&&!/disabled/.test(a.className)){a.click();return 'next';}}
return 'no-next';})()"""

INFO_JS = """(()=>{
const fs=[...document.querySelectorAll('iframe')];
for(const f of fs){let d;try{d=f.contentDocument}catch(e){continue}
if(!d||!d.body)continue;
const m=d.body.innerText.match(/共(\\d+)条视频/);
return JSON.stringify({total:m?m[1]:'?',text:d.body.innerText.slice(0,300)});}
return 'nf';})()"""


def in_range(date_str: str, start: datetime, end: datetime) -> bool:
    try:
        dt = datetime.strptime(date_str.strip(), "%Y/%m/%d")
        return start <= dt <= end
    except Exception:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=30, help="采集最近 N 天（默认30）")
    ap.add_argument("--out", required=True, help="输出 JSON 路径")
    ap.add_argument("--url", default="https://channels.weixin.qq.com/platform/statistic/post")
    args = ap.parse_args()

    end = datetime.now()
    start = end - timedelta(days=args.days)

    print(f"[1/5] 打开视频数据页 ...")
    call("goto", {"url": args.url, "wait": "domcontentloaded"})
    import time
    time.sleep(4)  # 等待 iframe 渲染

    print(f"[2/5] 切换到「单篇视频」...")
    single = eval_js(CLICK_SINGLE_JS)
    if single != "ok":
        raise RuntimeError("未找到「单篇视频」标签，可能未登录或页面未加载")
    time.sleep(2)

    info = eval_js(INFO_JS)
    if isinstance(info, str):
        info = json.loads(info)
    total = info.get("total", "?")
    print(f"      后台显示共 {total} 条视频")

    print(f"[3/5] 自动翻页采集 ...")
    all_rows = []
    for page in range(1, 30):
        raw = eval_js(EXTRACT_JS)
        if isinstance(raw, str):
            raw = json.loads(raw)
        rows = [r for r in raw.get("data", []) if len(r) >= 10]
        all_rows.extend(rows)
        print(f"      第 {page} 页: {len(rows)} 条")
        if not raw.get("hasNext"):
            break
        nxt = eval_js(CLICK_NEXT_JS)
        if nxt != "next":
            break
        time.sleep(2)

    print(f"[4/5] 去重 + 日期过滤（{start:%Y-%m-%d} ~ {end:%Y-%m-%d}）...")
    seen, uniq = set(), []
    for r in all_rows:
        key = (r[0], r[1])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(r)
    kept = [r for r in uniq if in_range(r[1], start, end)]
    print(f"      原始 {len(all_rows)} → 去重 {len(uniq)} → 范围内 {len(kept)}")

    posts = []
    for r in kept:
        rec = dict(zip(COLUMNS, r[:len(COLUMNS)]))
        posts.append(rec)

    info_js = """(()=>{let t='';try{t=document.querySelector('title')?.innerText||''}catch(e){}return {url:location.href,title:t}})()"""
    out = {
        "account": "栋哥AI超级个体",
        "source": "视频号助手后台实抓",
        "crawl_date": end.strftime("%Y-%m-%d"),
        "range": f"{start:%Y-%m-%d} ~ {end:%Y-%m-%d}",
        "days": args.days,
        "count": len(posts),
        "posts": posts,
    }
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"[5/5] 完成 → {out_path}")
    print(f"      共 {len(posts)} 条 | 总播放 {sum(int(re.sub(r'[^0-9]','',p['views']) or 0) for p in posts)}")


if __name__ == "__main__":
    main()
