#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""框架推荐器

输入选题类型、标题方向、时长，输出推荐的口播框架 + 开头写法 + 字数预算。

用法：
    python3 pick_framework.py --type 热点破圈 --title 反差冲突 --minutes 5
    python3 pick_framework.py --type 痛点 --title 悬疑
    python3 pick_framework.py --list
"""

import argparse
import sys

# 选题类型关键词 -> 标准类型
TYPE_ALIASES = {
    "热点": "热点破圈", "热点破圈": "热点破圈", "破圈": "热点破圈", "新闻": "热点破圈",
    "反认知": "反认知观点", "观点": "反认知观点", "争议": "争议话题", "争议话题": "争议话题",
    "痛点": "痛点解法", "痛点解法": "痛点解法", "方法": "纯干货方法", "干货": "纯干货方法",
    "纯干货方法": "纯干货方法", "教程": "纯干货方法", "清单": "痛点解法",
    "故事": "个人故事", "个人故事": "个人故事", "经历": "个人故事", "自传": "个人故事",
    "种草": "产品种草", "产品种草": "产品种草", "产品": "产品种草",
    "评测": "AI 能力评测", "实测": "AI 能力评测", "对比": "AI 能力评测", "模型": "AI 能力评测",
}

# 选题类型 -> (主框架, 叠加, 理由)
TYPE_RULES = {
    "热点破圈": (
        "A 四段黄金结构",
        "D 反证制开头",
        "热点有时效性，48 小时内会凉，第一段必须抢热点第一波。四段的第一段就是反认知/热点开头，人设段顺势带出「为什么这件事由我讲」。"
    ),
    "反认知观点": (
        "A 四段黄金结构",
        "D 反证制开头（五步全走）",
        "反认知开头本身就是第一段。D 反证制五步负责把开头造扎实：找旧判断 → 给反认知 → 限定条件 → 给出证据 → 落到行动。"
    ),
    "争议话题": (
        "A 四段黄金结构",
        "D 反证制开头 + 正能量底线",
        "争议话题容易两头不讨好。四段结构能在 3 到 10 秒内完成正认知到反认知的翻转，D 保证逻辑站得住。注意守住正能量底线，落点要正向。"
    ),
    "痛点解法": (
        "C 四步黄金钩子",
        "五段式的升华收口段",
        "痛点稿先让用户认出自己的问题（有病），再给药。C 四步的转化率比直接讲方法高。第 4 步配人设证明「只有我能治」，收口用升华段引私域。"
    ),
    "纯干货方法": (
        "B 五段式骨架",
        "无",
        "干货方法内容结构性强，适合 12345 报数展开。五段式的分点段和升华段最顺。加 D 会让开头绕，直接用五段式的钩子六类。"
    ),
    "个人故事": (
        "A 四段黄金结构",
        "E 四轮差（放在人设段）",
        "故事稿靠人设背书建立信任。四段第 2 段用人设背书，E 四轮差把势能差讲清楚（从哪来 → 卡在哪 → 现在在哪），主体用递进干货讲方法。"
    ),
    "产品种草": (
        "B 五段式骨架",
        "E 四轮差（案例放第 3 段）",
        "种草稿需要完整的升华段和收口承接，把人往私域引。注意不要用 E 讲自己的经历，会冲淡产品价值，学员案例放第 3 段分点里。"
    ),
    "AI 能力评测": (
        "B 五段式骨架",
        "无",
        "评测稿核心是「结论 + 事实数字 + 为什么 + 类比 + 判断」，五段式的分点段正好承载。8 分钟以上可在主体加 F 三层递进。"
    ),
}

# 标题方向 -> 开头第一句写法
TITLE_RULES = {
    "数字": ("第一句直接甩数字，数字后立刻给换算", "「腾讯投了 200 亿。但先说清楚，是 200 亿，不是 2000 亿。」"),
    "反差冲突": ("先立正认知，第二句当场打破", "「公司把你裁了，你会干什么？投简历，找工作。我跟你讲，这是最错的一步。」"),
    "悬疑": ("给一个反常现象，不给答案，勾着往下听", "「我失业半年，最后靠 75 块钱翻身。第一反应你肯定想不到。」"),
    "流量关键词": ("第一句里就把关键词抛出来，蹭热点第一波", "「腾讯又出大招了，WorkBuddy 这个动作我看懂了。」"),
    "动词": ("第一个字就是那个动作，带画面感", "「别急着投简历。被裁之后，先做三件事。」"),
    "反共识": ("明确站位，「很多人说 X，我不同意」", "「AI 越学越穷，这话只对了一半。」"),
    "现场感": ("我正在……我一看惊呆了", "「朋友们出大事了，我正在中欧上课，助理发来一条新闻。」"),
    "自曝式反差": ("身份 + 战绩 + 一场硬仗佐证，30 秒内讲完", "「我是主人，80 后创业三次，公司解散，失业半年，2024 年 10 月 all in AI。」"),
    "权威拆解": ("政策或大事件起头，再落到普通人", "「前阵子国务院发的那个 AI 行动意见，先动的就是每个人的工位。」"),
}

TITLE_ALIASES = {
    "数字": "数字", "数字冲击": "数字",
    "反差": "反差冲突", "反差冲突": "反差冲突", "冲突": "反差冲突",
    "悬疑": "悬疑", "悬念": "悬疑",
    "关键词": "流量关键词", "流量关键词": "流量关键词", "热点关键词": "流量关键词",
    "动词": "动词", "短小": "动词",
    "反共识": "反共识",
    "现场感": "现场感", "现场感突发": "现场感",
    "自曝式": "自曝式反差", "自曝式反差": "自曝式反差",
    "权威": "权威拆解", "权威拆解": "权威拆解",
}

# 时长 -> (字数区间, 递进层数, 建议框架补充)
DURATION_RULES = {
    3: ("750-840", 1, "只讲一个核心判断，不要铺三层"),
    5: ("1250-1400", 2, "两层递进最舒服，热点稿和痛点稿首选"),
    10: ("2500-2800", 3, "上 F 三层递进：自媒体 → AI 能力 → 哲学决策"),
}


def norm_type(t):
    if t in TYPE_RULES:
        return t
    return TYPE_ALIASES.get(t)


def norm_title(t):
    if t in TITLE_RULES:
        return t
    return TITLE_ALIASES.get(t)


def recommend(topic_type, title_dir, minutes):
    t = norm_type(topic_type)
    if not t:
        print(f"❌ 未知选题类型「{topic_type}」")
        print("可用类型：" + " / ".join(sorted(set(TYPE_RULES.keys()))))
        print("也接受别名：" + " / ".join(sorted(set(TYPE_ALIASES.keys()))))
        return None

    title = norm_title(title_dir) if title_dir else None
    main, extra, reason = TYPE_RULES[t]

    print("=" * 58)
    print("  口播框架推荐")
    print("=" * 58)
    print(f"  选题类型：{t}")
    print(f"  标题方向：{title_dir or '（未指定）'}")
    print(f"  时长：{minutes} 分钟")
    print("-" * 58)

    print(f"\n  【推荐框架】{main}")
    print(f"  【叠加】{extra}")
    print(f"\n  推荐理由：\n    {reason}")

    if title:
        how, example = TITLE_RULES[title]
        print(f"\n  【开头第一句方向】{title}型标题")
        print(f"    写法：{how}")
        print(f"    示例：{example}")
        print(f"\n    ⚠️ 标题和开头必须咬合。标题承诺的东西，开头就要兑现。")

    if minutes <= 3:
        rng, layers, tip = DURATION_RULES[3]
        print(f"\n  【时长】{minutes} 分钟")
        print(f"    字数预算：{rng} 字")
        print(f"    递进层数：{layers} 层")
        print(f"    注意：{tip}")
        if "D" in extra and minutes <= 3:
            print(f"    ⚠️ 3 分钟稿最多用 D 的前两步（找旧判断 + 给反认知），不要五步全走")
    elif minutes <= 5:
        rng, layers, tip = DURATION_RULES[5]
        print(f"\n  【时长】{minutes} 分钟")
        print(f"    字数预算：{rng} 字")
        print(f"    递进层数：{layers} 层")
        print(f"    注意：{tip}")
    else:
        rng, layers, tip = DURATION_RULES[10]
        print(f"\n  【时长】{minutes} 分钟")
        print(f"    字数预算：{rng} 字")
        print(f"    递进层数：{layers} 层")
        print(f"    注意：{tip}")
        print(f"    建议在主体加 F 递进干货三层：自媒体 → AI 能力 → 哲学决策")
        print(f"    ⚠️ 5 到 10 分钟几乎无对手，但别为凑时长灌水，宁可加案例不加新层")

    print("\n  【下一步你可以选】")
    print("  ① 【推荐】出完整稿 —— 我按这套框架和字数写，落盘草稿目录，写完自动跑自检")
    print("  ② 换框架 —— 我把另外两三套的骨架列出来，你对比着挑")
    print("  ③ 调时长 —— 改成 10 分钟版或压到 3 分钟版，字数和递进层数跟着变")
    print("  ④ 先看开头 —— 我先写前 15 秒给你听，满意了再往下写")
    print("=" * 58)
    return main


def list_all():
    print("=" * 58)
    print("  选题类型（--type）")
    print("=" * 58)
    for t, (main, extra, _) in TYPE_RULES.items():
        print(f"  {t:12s} → {main} + {extra}")
    print()
    print("=" * 58)
    print("  标题方向（--title）")
    print("=" * 58)
    for t, (how, ex) in TITLE_RULES.items():
        print(f"  {t:12s} → {how}")
        print(f"               {ex}")
    print("=" * 58)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="口播框架推荐器")
    p.add_argument("--type", dest="t", help="选题类型")
    p.add_argument("--title", dest="ti", help="标题方向")
    p.add_argument("--minutes", dest="m", type=int, default=5, help="时长（分钟）")
    p.add_argument("--list", action="store_true", help="列出全部规则")
    a = p.parse_args()

    if a.list:
        list_all()
        sys.exit(0)
    if not a.t:
        print("❌ 缺 --type 参数。用 --list 看全部可选值")
        sys.exit(1)

    r = recommend(a.t, a.ti, a.m)
    sys.exit(0 if r else 1)
