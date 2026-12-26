#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""口播稿自检工具

检查项：
1. 破折号违规（正文禁「——」）
2. 字数与时长换算
3. 开头是否自我介绍
4. 段落重复度（12 字滑动窗口）
5. 结尾是否有召唤动作
6. 配图标记数量是否达标
7. 常见 AI 腔词汇

用法：
    python3 check_draft.py <文件路径>
    python3 check_draft.py <文件路径> --minutes 5
"""

import re
import sys
import os

# AI 腔敏感词（这些词出现会削弱活人感）
AI_TONE_WORDS = [
    "赋能", "抓手", "闭环", "颗粒度", "对齐", "拉通", "沉淀", "打法",
    "组合拳", "护城河", "心智", "势能", "【当事人】", "颠覆", "重塑",
    "方法论体系", "底层逻辑", "顶层设计", "生态位",
]

SELF_INTRO_PATTERNS = [
    r"^#+\s*大家好[，,、]",
    r"^#+\s*我是[^，。\n]{0,4}[，。]",
    r"大家好[，,]我是",
    r"我是一名",
    r"我是一位",
]

# 结尾召唤关键词
CTA_KEYWORDS = [
    "评论区", "私信", "关注", "扣", "领取", "清单", "手册", "链接",
    "说说你的", "你怎么看", "留言",
]

# 配图标记（序号可能是全角圈码 ①②③ 或半角数字）
IMG_PATTERN = re.compile(r"【(?:配图|截图|录屏|动录|本地截图)[^】]{0,4}[:：]")

# 12 字滑动窗口
WIN = 12


def count_words(text):
    return len(re.findall(r"[\u4e00-\u9fff0-9A-Za-z]", text))


def split_body(raw):
    """去掉一级标题，返回正文"""
    lines = raw.split("\n")
    if lines and lines[0].startswith("#"):
        return "\n".join(lines[1:]).lstrip("\n")
    return raw


def get_paragraphs(body):
    return [p.strip() for p in body.split("\n\n") if p.strip() and not p.strip().startswith("【")]


def slide_windows(text):
    clean = re.sub(r"[\s\uff0c\u3002\uff01\uff1f\uff1b\uff1a\u201c\u201d]", "", text)
    return {clean[i:i + WIN] for i in range(max(0, len(clean) - WIN + 1))}


def check(path, target_minutes=None):
    if not os.path.isfile(path):
        print(f"❌ 文件不存在：{path}")
        return 1

    with open(path, encoding="utf-8") as f:
        raw = f.read()

    body = split_body(raw)
    paras = get_paragraphs(body)
    issues = []
    warns = []

    print("=" * 58)
    print("  口播稿自检报告")
    print("=" * 58)
    print(f"  文件：{os.path.basename(path)}")
    print("-" * 58)

    # 1 破折号
    dash = re.findall(r"——|--", body)
    if dash:
        issues.append(f"破折号 {len(dash)} 处。正文禁用「——」，改用逗号或句号")
    else:
        print("  ✅ 破折号：0 处")

    # 2 字数时长
    words = count_words(body)
    m250 = words / 250
    m280 = words / 280
    print(f"  📊 有效字数：{words}")
    print(f"     时长：250字/分 ≈ {m250:.1f} 分钟 | 280字/分 ≈ {m280:.1f} 分钟")
    if target_minutes:
        lo, hi = target_minutes - 1, target_minutes + 1
        if not (lo <= m250 <= hi):
            warns.append(
                f"目标时长 {target_minutes} 分钟，按 250字/分 实际 {m250:.1f} 分钟，超出区间")
    else:
        if m250 < 2.5:
            warns.append(f"字数偏少（{m250:.1f} 分钟）。视频号按时长比推荐，1-2 分钟是红海，建议做 3 分钟以上")
        elif m250 > 12:
            warns.append(f"时长 {m250:.1f} 分钟偏长，观众流失风险高")

    # 3 开头自我介绍
    head = body[:200]
    self_intro = False
    for pat in SELF_INTRO_PATTERNS:
        if re.search(pat, head, re.M):
            self_intro = True
            break
    if self_intro:
        issues.append("开头疑似自我介绍。铁律：不要开场做自我介绍，「大家好我是某某」用掉 5 秒人早跑了")
    else:
        print("  ✅ 开头：无自我介绍")

    # 4 段落重复度
    if len(paras) >= 2:
        seen = {}
        dup_pairs = []
        for i, p in enumerate(paras):
            w = slide_windows(p)
            for j in range(i):
                prev = slide_windows(paras[j])
                if not w or not prev:
                    continue
                inter = len(w & prev)
                ratio = inter / len(w)
                if ratio > 0.30:
                    dup_pairs.append((i + 1, j + 1, ratio))
        if dup_pairs:
            worst = max(dup_pairs, key=lambda x: x[2])
            warns.append(
                f"段落重复：第 {worst[0]} 段与第 {worst[1]} 段重复度 {worst[2]*100:.0f}%，建议改写")
        else:
            print("  ✅ 段落重复：无明显重复")

    # 5 结尾召唤
    tail = body[-300:]
    cta = [k for k in CTA_KEYWORDS if k in tail]
    if cta:
        print(f"  ✅ 结尾召唤：命中「{cta[0]}」")
    else:
        warns.append("结尾没看到召唤动作（评论区扣关键词 / 私信 / 关注 / 开放式提问）")

    # 6 配图标记
    imgs = IMG_PATTERN.findall(body)
    n = len(imgs)
    if words <= 1000:
        need = (1, 2)
    elif words <= 2000:
        need = (2, 3)
    else:
        need = (3, 5)
    if need[0] <= n <= need[1]:
        print(f"  ✅ 配图标记：{n} 处（建议 {need[0]}-{need[1]} 处）")
    else:
        warns.append(f"配图标记 {n} 处，建议 {need[0]}-{need[1]} 处")

    # 7 AI 腔
    found_ai = []
    for w in AI_TONE_WORDS:
        c = body.count(w)
        if c >= 3:
            found_ai.append(f"{w}×{c}")
    if found_ai:
        warns.append(f"AI 腔词偏多：{'、'.join(found_ai)}。活人感要靠具体案例和口语，不是靠黑话")
    else:
        print("  ✅ AI 腔词：未过量")

    # 8 结构标记
    print("-" * 58)
    structure = []
    if re.search(r"第[一二三四五六七八九十\d]+[层点]", body):
        structure.append("有逐层报数")
    if re.search(r"我跟你讲|说白了|翻译成大白话", body):
        structure.append("有口语连接词")
    if re.search(r"\d", body):
        structure.append("有数字")
    if structure:
        print("  📌 结构特征：" + " / ".join(structure))
    else:
        warns.append("没检测到逐层报数和口语连接词，口播感会偏弱")

    # 结论
    print("=" * 58)
    if not issues and not warns:
        print("  🎉 全部通过，可以发")
    else:
        if issues:
            print(f"  ❌ 必须改（{len(issues)} 项）：")
            for i in issues:
                print(f"     · {i}")
        if warns:
            print(f"  ⚠️  建议改（{len(warns)} 项）：")
            for w in warns:
                print(f"     · {w}")
    print("=" * 58)

    return len(issues)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    mins = None
    if "--minutes" in sys.argv:
        i = sys.argv.index("--minutes")
        mins = float(sys.argv[i + 1])
        sys.argv.pop(i)
        sys.argv.pop(i)
    sys.exit(0 if check(sys.argv[1], mins) == 0 else 1)
