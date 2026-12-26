#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小哨 · 批量创建载荷生成器

把人工整理的条目 JSON 转成飞书多维表格 batch-create 需要的载荷。
好处是中文键、换行转义、选项校验都由脚本兜住，不用手打 JSON。

用法：

  # 热点表，10 条
  python3 gen_payload.py --mode hot --date 2026-12-26 --in hot_items.json --out hot_payload.json

  # 选题表，3 条
  python3 gen_payload.py --mode topic --date 2026-12-26 --in topic_items.json --out topic_payload.json

输入格式，hot 模式：

[
  {
    "title": "腾讯混元开源 Hy4.1 Flash，220B 总参数只激活 12B",
    "source": "AI 主动简报｜https://example.com/a",
    "summary": "第一句。第二句。可衍生方向：新模型与新品发布 + 数字冲击与换算 + 落到企业 AI 落地，重算预算。",
    "directions": ["AI企业落地", "商业变现"]
  }
]

输入格式，topic 模式：

[
  {
    "title": "成本降 83%：你公司那套 AI 预算得重算一遍",
    "directions": ["AI企业落地", "商业变现"]
  }
]

脚本会做四件事：
1. 校验方向是否在七个既定选项内，不在就报错，不静默放过
2. 校验摘要末句是不是「可衍生方向：」，不是就报错
3. 自动补采集日期与使用状态、创建日期与选题状态优先级来源
4. 输出可直接喂给批量创建接口的 JSON
"""

import argparse
import json
import re
import sys

DIRECTIONS = {
    "AI企业落地",
    "Codex实战",
    "AI一人公司",
    "知识库搭建",
    "个人IP",
    "内容获客",
    "商业变现",
}

HOOKS = [
    "数字冲击与换算",
    "反差冲突",
    "反共识",
    "突发加与你有关",
    "信息差",
    "极致排名",
]


def die(msg):
    print(f"[失败] {msg}", file=sys.stderr)
    sys.exit(1)


def check_directions(dirs, idx):
    if not dirs:
        die(f"第 {idx} 条没有填关联选题方向")
    if len(dirs) > 2:
        die(f"第 {idx} 条挂了 {len(dirs)} 个方向，最多 2 个")
    bad = [d for d in dirs if d not in DIRECTIONS]
    if bad:
        die(f"第 {idx} 条方向不在选项内：{bad}，可用的是 {sorted(DIRECTIONS)}")


def check_summary(summary, idx):
    if not summary or "可衍生方向" not in summary:
        die(f"第 {idx} 条摘要缺少「可衍生方向」末句")
    tail = summary.strip().split("可衍生方向")[-1]
    if not any(h in tail for h in HOOKS):
        die(f"第 {idx} 条摘要里没写六种钩子之一，钩子只能是：{HOOKS}")
    if not re.search(r"落到", tail):
        die(f"第 {idx} 条摘要把「落到哪项业务」漏了")


def build_hot(items, date):
    records = []
    for i, it in enumerate(items, 1):
        title = (it.get("title") or "").strip()
        source = (it.get("source") or "").strip()
        summary = (it.get("summary") or "").strip()
        dirs = it.get("directions") or []
        if not title:
            die(f"第 {i} 条没有标题")
        if "http" not in source:
            die(f"第 {i} 条来源里没有可点击链接")
        check_directions(dirs, i)
        check_summary(summary, i)
        records.append(
            {
                "fields": {
                    "热点标题": title,
                    "热点来源": source,
                    "热点摘要": summary,
                    "关联选题方向": dirs,
                    "采集日期": date,
                    "使用状态": ["未使用"],
                }
            }
        )
    return {"create_records": records}


def build_topic(items, date):
    records = []
    for i, it in enumerate(items, 1):
        title = (it.get("title") or "").strip()
        dirs = it.get("directions") or []
        if not title:
            die(f"第 {i} 条选题没有标题")
        if len(title) < 12:
            die(f"第 {i} 条选题标题太短，像空题：{title}")
        if "关于" in title[:4] and ("思考" in title or "启示" in title):
            die(f"第 {i} 条选题是空题格式，重写：{title}")
        check_directions(dirs, i)
        records.append(
            {
                "fields": {
                    "选题标题": title,
                    "选题来源": ["热点追踪"],
                    "选题方向": dirs,
                    "选题状态": ["待创作"],
                    "优先级": ["高"],
                    "创建日期": date,
                }
            }
        )
    return {"create_records": records}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", required=True, choices=["hot", "topic"])
    ap.add_argument("--date", required=True, help="YYYY-MM-DD")
    ap.add_argument("--in", dest="infile", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args.date):
        die("日期格式必须是 YYYY-MM-DD")

    with open(args.infile, encoding="utf-8") as f:
        items = json.load(f)
    if not isinstance(items, list):
        die("输入必须是数组")

    if args.mode == "hot":
        if len(items) > 10:
            die(f"热点最多 10 条，当前 {len(items)} 条")
        payload = build_hot(items, args.date)
    else:
        if len(items) > 3:
            die(f"选题最多 3 条，当前 {len(items)} 条")
        payload = build_topic(items, args.date)

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print(f"[完成] {args.mode} 模式，{len(payload['create_records'])} 条，已写入 {args.out}")


if __name__ == "__main__":
    main()
