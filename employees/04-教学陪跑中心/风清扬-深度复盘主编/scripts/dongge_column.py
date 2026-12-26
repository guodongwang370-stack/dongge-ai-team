#!/usr/bin/env python3
"""栋哥星球专栏工具：创建专栏、批量发文章并收录到专栏、自动编号。

用法：
  python3 dongge_column.py columns
  python3 dongge_column.py show <专栏名>
  python3 dongge_column.py create <专栏名> [--dry-run]
  python3 dongge_column.py publish <专栏名> <文章目录|清单.json> [--dry-run] [--start N] [--no-number]
  python3 dongge_column.py update <专栏名> <topic_id> <md文件>

标题编号格式：01 → 【01】标题，02 → 【02】标题（两位补零，已有编号不重复添加）
已有专栏续写时自动读取最大【NN】序号，从 NN+1 接着排

文章目录：按文件名排序读取 *.md，首行 "# 标题" 作为标题（否则用文件名）。
清单 JSON：[{"title": "标题", "file": "/abs/path.md"}, ...]
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

GROUP_CONFIG = Path.home() / ".dongge-planet" / "config"
NUM_PREFIX = re.compile(r"^\s*(?:【\d{1,2}】|\[\d{1,2}\]|\d{1,2}\s*[.|、|｜\-])\s*")


def run_cli(args, check=True):
    proc = subprocess.run(
        ["zsxq-cli"] + args,
        capture_output=True,
        text=True,
    )
    out = (proc.stdout or "").strip()
    if check and proc.returncode != 0:
        raise RuntimeError(f"命令失败: zsxq-cli {' '.join(args)}\n{out}\n{proc.stderr}")
    start = out.find("{")
    if start < 0:
        if check:
            raise RuntimeError(f"未解析到 JSON: {out}\n{proc.stderr}")
        return {}
    try:
        return json.loads(out[start:])
    except json.JSONDecodeError:
        if check:
            raise RuntimeError(f"JSON 解析失败: {out[:800]}")
        return {}


def get_group_id():
    if not GROUP_CONFIG.exists():
        raise RuntimeError("未配置默认星球，请先运行 dongge init")
    text = GROUP_CONFIG.read_text(encoding="utf-8")
    m = re.search(r"^DONGGE_GROUP_ID\s*=\s*(\S+)", text, re.M)
    if not m:
        raise RuntimeError("config 中缺少 DONGGE_GROUP_ID")
    return m.group(1)


def api_raw(method, path, body=None, query=None):
    args = ["api", "raw", "--method", method, "--path", path]
    if body is not None:
        args += ["--body", json.dumps(body, ensure_ascii=False)]
    if query is not None:
        args += ["--query", json.dumps(query, ensure_ascii=False)]
    return run_cli(args)


def list_columns(group_id):
    data = api_raw("GET", f"/v2/groups/{group_id}/columns")
    return data.get("body", {}).get("resp_data", {}).get("columns", [])


def get_column_topics(group_id, column_id):
    topics = []
    index = None
    for _ in range(10):
        query = {"count": 100}
        if index:
            query["index"] = index
        data = api_raw("GET", f"/v2/groups/{group_id}/columns/{column_id}/topics", query=query)
        resp = data.get("body", {}).get("resp_data", {})
        batch = resp.get("topics", [])
        for t in batch:
            if not t.get("title"):
                first = (t.get("text") or "").lstrip().splitlines()
                if first:
                    t["title"] = first[0].lstrip("# ").strip()
        topics.extend(batch)
        next_index = resp.get("index")
        if not batch or not next_index or next_index == index:
            break
        index = next_index
    return topics


def max_seq(topics):
    best = 0
    for t in topics:
        m = re.search(r"【(\d+)】", t.get("title", "") or "")
        if m:
            best = max(best, int(m.group(1)))
    return best


def find_column(columns, name):
    hits = [c for c in columns if c.get("name") == name]
    if len(hits) > 1:
        raise RuntimeError(f"找到 {len(hits)} 个同名专栏「{name}」，请确认 column_id")
    return hits[0] if hits else None


def create_column(group_id, name, dry_run=False):
    columns = list_columns(group_id)
    existing = find_column(columns, name)
    if existing:
        return existing, False
    if dry_run:
        return {"column_id": "DRY_RUN", "name": name, "statistics": {"topics_count": 0}}, False
    data = api_raw("POST", f"/v2/groups/{group_id}/columns", {"name": name})
    if not data.get("success", False):
        raise RuntimeError(f"创建专栏失败: {json.dumps(data, ensure_ascii=False)[:600]}")
    col = data.get("body", {}).get("resp_data", {}).get("column", {})
    if not col.get("column_id"):
        raise RuntimeError(f"创建专栏未返回 column_id: {json.dumps(data, ensure_ascii=False)[:600]}")
    return col, True


def find_key(obj, key):
    if isinstance(obj, dict):
        if key in obj:
            return obj[key]
        for v in obj.values():
            got = find_key(v, key)
            if got is not None:
                return got
    elif isinstance(obj, list):
        for item in obj:
            got = find_key(item, key)
            if got is not None:
                return got
    return None


def load_articles(src):
    src = Path(src).expanduser().resolve()
    if src.is_dir():
        files = sorted(src.glob("*.md"))
        articles = []
        for f in files:
            first = f.read_text(encoding="utf-8").splitlines()[0] if f.read_text(encoding="utf-8").strip() else ""
            title = first.lstrip("# ").strip() if first.startswith("#") else f.stem
            articles.append({"title": title, "file": str(f)})
        return articles
    if src.is_file() and src.suffix.lower() == ".json":
        items = json.loads(src.read_text(encoding="utf-8"))
        for it in items:
            if not os.path.isabs(it["file"]):
                it["file"] = str((src.parent / it["file"]).resolve())
        return items
    raise RuntimeError(f"输入路径不存在或类型不支持: {src}")


def numbered_title(title, idx, number=True):
    clean = NUM_PREFIX.sub("", title).strip()
    return f"【{idx:02d}】{clean}" if number else title


def attach_to_column(topic_id, column_id, dry_run=False):
    if dry_run:
        return {"ok": True, "existing": []}
    current = api_raw("GET", f"/v2/topics/{topic_id}/attached_columns")
    cols = current.get("body", {}).get("resp_data", {}).get("columns", [])
    existing = [str(c["column_id"]) for c in cols]
    final = existing + [str(column_id)]
    final = list(dict.fromkeys(final))
    data = api_raw("POST", f"/v2/topics/{topic_id}/attached_columns", {"column_ids": final})
    if not data.get("success", False):
        raise RuntimeError(f"收录失败: {json.dumps(data, ensure_ascii=False)[:600]}")
    return {"ok": True, "existing": existing, "final": final}


def publish_article(group_id, title, file_path, dry_run=False):
    body = Path(file_path).read_text(encoding="utf-8")
    lines = body.splitlines()
    if lines and lines[0].startswith("#"):
        lines[0] = f"# {title}"
        content = "\n".join(lines)
    else:
        content = f"# {title}\n\n{body}"
    if dry_run:
        return {"title": title, "topic_id": "DRY_RUN", "content": content}
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as tmp:
        tmp.write(content)
        tmp_path = tmp.name
    try:
        data = run_cli([
            "topic", "+create",
            "--group-id", group_id,
            "--markdown-file", tmp_path,
            "--json",
        ])
        topic_id = find_key(data, "topic_id")
        if not topic_id:
            raise RuntimeError(f"发帖未返回 topic_id: {json.dumps(data, ensure_ascii=False)[:600]}")
        return {"title": title, "topic_id": str(topic_id), "content": content}
    finally:
        os.unlink(tmp_path)


def main():
    parser = argparse.ArgumentParser(description="栋哥星球专栏工具")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("columns", help="列出当前星球全部专栏")

    p_show = sub.add_parser("show", help="查看某个专栏已有文章与编号")
    p_show.add_argument("name")

    p_create = sub.add_parser("create", help="创建专栏（已存在则复用）")
    p_create.add_argument("name")
    p_create.add_argument("--dry-run", action="store_true")

    p_pub = sub.add_parser("publish", help="批量发文章并收录进专栏（已有专栏自动续号）")
    p_pub.add_argument("name")
    p_pub.add_argument("src", help="文章目录或 JSON 清单")
    p_pub.add_argument("--start", type=int, default=None, help="起始序号，默认自动续号")
    p_pub.add_argument("--no-number", action="store_true")
    p_pub.add_argument("--dry-run", action="store_true")

    p_upd = sub.add_parser("update", help="更新专栏内已有文章正文")
    p_upd.add_argument("name")
    p_upd.add_argument("topic_id")
    p_upd.add_argument("file", help="新的 .md 正文文件")

    args = parser.parse_args()
    group_id = get_group_id()

    if args.cmd == "columns":
        cols = list_columns(group_id)
        for c in cols:
            print(f"{c['column_id']}\t{c['name']}\t{c.get('statistics', {}).get('topics_count', 0)} 篇")
        return

    if args.cmd == "show":
        cols = list_columns(group_id)
        col = find_column(cols, args.name)
        if not col:
            raise RuntimeError(f"未找到专栏「{args.name}」，用 dongge column columns 查看全部")
        cid = str(col["column_id"])
        topics = get_column_topics(group_id, cid)
        print(f"专栏：{col['name']} (column_id={cid})，共 {len(topics)} 篇，当前最大序号 {max_seq(topics):02d}")
        for t in topics:
            print(f"  {t.get('title', '')}\t[topic_id={t.get('topic_id', '')}]")
        return

    if args.cmd == "create":
        col, created = create_column(group_id, args.name, args.dry_run)
        action = "将创建" if args.dry_run else ("已创建" if created else "已存在，直接复用")
        print(f"{action}：{col['name']} (column_id={col['column_id']})")
        return

    if args.cmd == "update":
        cols = list_columns(group_id)
        col = find_column(cols, args.name)
        if not col:
            raise RuntimeError(f"未找到专栏「{args.name}」")
        cid = str(col["column_id"])
        current = api_raw("GET", f"/v2/topics/{args.topic_id}/attached_columns")
        attached = [str(c["column_id"]) for c in current.get("body", {}).get("resp_data", {}).get("columns", [])]
        if cid not in attached:
            raise RuntimeError(f"主题 {args.topic_id} 不属于专栏「{args.name}」")
        text = Path(args.file).read_text(encoding="utf-8")
        data = run_cli(["topic", "+edit", "--topic-id", args.topic_id, "--text", text, "--json"])
        if data.get("success", True) is False:
            raise RuntimeError(f"更新失败: {json.dumps(data, ensure_ascii=False)[:600]}")
        print(f"✅ 已更新「{args.name}」中的文章 [topic_id={args.topic_id}]")
        return

    if args.cmd == "publish":
        articles = load_articles(args.src)
        if not articles:
            raise RuntimeError("没有找到可发布的 .md 文章")
        col, created = create_column(group_id, args.name, args.dry_run)
        cid = str(col["column_id"])
        start = args.start
        if start is None:
            if created or cid == "DRY_RUN":
                start = 1
            else:
                start = max_seq(get_column_topics(group_id, cid)) + 1
        print(f"专栏：{col['name']} (column_id={cid})，共 {len(articles)} 篇，起始序号 {start:02d}"
              + ("（自动续号）" if args.start is None else ""))
        if args.dry_run:
            print("[DRY RUN] 仅预览，不写入星球")
        results = []
        for i, art in enumerate(articles):
            idx = start + i
            title = numbered_title(art["title"], idx, not args.no_number)
            pub = publish_article(group_id, title, art["file"], args.dry_run)
            if not args.dry_run:
                time.sleep(2)
                att = attach_to_column(pub["topic_id"], cid, args.dry_run)
                time.sleep(2)
            else:
                att = attach_to_column(pub["topic_id"], cid, True)
            results.append({"idx": idx, "title": title, "topic_id": pub["topic_id"], "attached": att["ok"]})
            print(f"  {idx:02d}. ✅ {title}  [topic_id={pub['topic_id']}]")
        print(f"\n完成：{len(results)}/{len(articles)} 篇已发布并收录到「{col['name']}」")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"❌ {e}", file=sys.stderr)
        sys.exit(1)
