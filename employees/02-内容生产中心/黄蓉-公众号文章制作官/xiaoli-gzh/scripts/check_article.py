#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""小立 · 公众号文稿体检（离线，无第三方依赖）

用法：
    python3 scripts/check_article.py 文稿.md
    python3 scripts/check_article.py 文稿.md --json

退出码：0 通过；1 有 ERROR；2 文件读不到。
只读文件，不改内容。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# 脱敏黑名单：对外文章零出现
BLACKLIST = ["洋哥", "破局", "行动家", "岩岩", "林杰", "旭宇光", "硅基", "曾俊", "黄有璨", "宗刚", "清华"]

# AI 腔套话
AI_CLICHES = [
    "值得注意的是", "综上所述", "总的来说", "由此可见", "在当今",
    "让我们一起来看看", "希望对你有所帮助", "希望对你有帮助",
    "赋能", "抓手", "闭环",
]

# 中文正文里不许出现的半角标点
HALF_WIDTH = ",.;:!?"

CJK = r"\u4e00-\u9fff"

DASHES = ("\u2014", "\u2015")   # 破折号 长横
CORNER_QUOTES = ("\u300c", "\u300d", "\u300e", "\u300f")


def parse_frontmatter(text: str):
    """返回 (meta, body)。没有 frontmatter 时 meta 为空字典。"""
    meta = {}
    if not text.startswith("---"):
        return meta, text
    lines = text.splitlines()
    if lines[0].strip() != "---":
        return meta, text
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return meta, text
    for line in lines[1:end]:
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta, "\n".join(lines[end + 1:])


def strip_code(body: str) -> str:
    """去掉围栏代码块与行内代码，避免误伤代码里的半角符号。"""
    body = re.sub(r"```.*?```", "", body, flags=re.S)
    body = re.sub(r"`[^`\n]*`", "", body)
    return body


def count_chars(body: str) -> int:
    """正文字符数：去掉空白与常见 Markdown 标记。"""
    t = re.sub(r"\s+", "", body)
    t = re.sub(r"[#>*|\-\[\]()!]", "", t)
    return len(t)


def check(text: str):
    issues = []

    def add(level, code, msg, count=None):
        item = {"level": level, "code": code, "msg": msg}
        if count is not None:
            item["count"] = count
        issues.append(item)

    meta, body = parse_frontmatter(text)
    plain = strip_code(body)

    title = meta.get("title", "")
    author = meta.get("author", "")
    chars = count_chars(body)
    paragraphs = [p for p in re.split(r"\n\s*\n", body) if p.strip()]
    headings = re.findall(r"^##\s+.+$", body, flags=re.M)

    # ---- 结构性检查 ----
    if chars == 0:
        add("ERROR", "E001", "正文为空")
    if not meta:
        add("ERROR", "E002", "缺少 frontmatter（需 --- 包裹 title 与 author）")
    else:
        if not title:
            add("ERROR", "E002", "frontmatter 缺少 title")
        if "author" not in meta:
            add("ERROR", "E003", "frontmatter 缺少 author")
        elif author != "栋哥":
            add("ERROR", "E003", f"author 应为「栋哥」，当前为「{author}」")
    if chars and chars < 300:
        add("ERROR", "E009", f"字数偏少（{chars} 字），疑似未写完")
    if title and len(title) > 32:
        add("WARN", "W001", f"标题 {len(title)} 字，超过 32 字在列表里易被截断")
    if chars and len(headings) < 2:
        add("WARN", "W003", f"章节数 {len(headings)}，建议 3 到 5 章")
    if paragraphs:
        avg = sum(count_chars(p) for p in paragraphs) // max(len(paragraphs), 1)
        if avg > 140:
            add("WARN", "W008", f"段落平均 {avg} 字，偏长，手机上读着累")

    # ---- 标点与字符检查 ----
    dash_hits = [d for d in DASHES if d in body]
    dash_count = sum(body.count(d) for d in DASHES)
    if dash_count:
        add("ERROR", "E004", f"出现破折号 {dash_count} 处，必须删改", dash_count)

    corner_count = sum(body.count(q) for q in CORNER_QUOTES)
    if corner_count:
        add("ERROR", "E005", f"出现直角引号 {corner_count} 处，改用加粗或直接写名称", corner_count)

    # 半角标点：只查夹在中文之间的
    half_patterns = [
        re.compile(rf"[{re.escape(HALF_WIDTH)}](?=[{CJK}])"),
        re.compile(rf"(?<=[{CJK}])[{re.escape(HALF_WIDTH)}]"),
    ]
    half_hits = set()
    for pat in half_patterns:
        for m in pat.finditer(plain):
            half_hits.add(m.group(0))
    half_count = 0
    for pat in half_patterns:
        half_count += len(pat.findall(plain))
    if half_count:
        add("ERROR", "E006", f"中文正文出现半角标点 {half_count} 处（{' '.join(sorted(half_hits))}），改全角", half_count)

    # ---- 内容红线 ----
    hits = [w for w in BLACKLIST if w in plain]
    if hits:
        add("ERROR", "E007", f"出现脱敏黑名单词：{'、'.join(hits)}，对外文章零出现", len(hits))

    if re.search(r"1500\s*\+|1500\s*[个名位]", plain):
        add("ERROR", "E008", "学员数写入 1500+，对外口径是 1000+")

    if "咱们" in plain:
        add("WARN", "W005", "出现「咱们」，改用「我们」或「你」")

    local_img = re.findall(r"!\[[^\]]*\]\(([^)]*)\)", plain)
    bad_img = [s for s in local_img if s.startswith(("/Users/", "file://", "./", "../", "http://127.0.0.1"))]
    if bad_img:
        add("ERROR", "E010", f"图片使用本地路径 {len(bad_img)} 处，须换成微信图床地址", len(bad_img))

    cliche_hits = [c for c in AI_CLICHES if c in plain]
    if cliche_hits:
        add("WARN", "W002", f"AI 腔套话：{'、'.join(cliche_hits)}")

    has_question = "？" in plain or "?" in plain
    if chars and not has_question:
        add("WARN", "W009", "全文没有设问，栋哥口吻里适合有一处设问自答")

    stats = {
        "title": title,
        "author": author,
        "chars": chars,
        "paragraphs": len(paragraphs),
        "headings": len(headings),
        "dashes": dash_count,
        "corner_quotes": corner_count,
        "half_width": half_count,
        "blacklist": len(hits),
    }
    errors = [i for i in issues if i["level"] == "ERROR"]
    warnings = [i for i in issues if i["level"] == "WARN"]
    return stats, issues, errors, warnings


def render(stats, issues, errors, warnings, name=""):
    lines = []
    lines.append(f"文稿体检：{name or '(未命名)'}")
    lines.append(
        "字数 {chars}｜段落 {paragraphs}｜章节 {headings}｜"
        "破折号 {dashes}｜直角引号 {corner_quotes}｜半角标点 {half_width}｜黑名单 {blacklist}".format(**stats)
    )
    lines.append("")
    if not issues:
        lines.append("通过：ERROR 0，WARN 0。")
    for i in issues:
        tag = "ERROR" if i["level"] == "ERROR" else "WARN "
        lines.append(f"[{tag}] {i['code']} {i['msg']}")
    lines.append("")
    lines.append(f"结论：ERROR {len(errors)}，WARN {len(warnings)}。" + ("可进排版。" if not errors else "先修 ERROR 再排版。"))
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="小立 · 公众号文稿体检")
    ap.add_argument("file", help="Markdown 文稿路径")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args(argv)

    p = Path(args.file)
    if not p.exists():
        print(f"读不到文件：{p}", file=sys.stderr)
        return 2
    text = p.read_text(encoding="utf-8")
    stats, issues, errors, warnings = check(text)
    if args.json:
        print(json.dumps({"file": str(p), "stats": stats, "issues": issues,
                          "errors": len(errors), "warnings": len(warnings)},
                         ensure_ascii=False, indent=2))
    else:
        print(render(stats, issues, errors, warnings, p.name))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
