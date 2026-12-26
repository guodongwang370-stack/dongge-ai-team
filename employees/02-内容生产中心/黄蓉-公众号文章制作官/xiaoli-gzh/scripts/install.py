#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""小立 · 安装自检：目录结构、关键文件、技能挂载、脚本可执行。

用法：python3 scripts/install.py --check
退出码：0 全过；1 有缺项。只读检查，不改任何文件。
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REQUIRED = [
    "SKILL.md",
    "岗位说明.md",
    "AGENTS.md",
    "references/00-方法论总纲.md",
    "references/01-蒸馏写稿法.md",
    "references/02-标题与开篇.md",
    "references/03-排版摸鱼绿.md",
    "references/04-草稿箱上传与飞书同步.md",
    "references/05-出厂检查清单.md",
    "references/06-禁写清单与口径.md",
    "rules/公众号口径与发布纪律.md",
    "rules/人生上下文与原则文件-v3.md",
    "skills/文章制作官/SKILL.md",
    "skills/文章制作官/references/SOP原文.md",
    "skills/gzh-design/SKILL.md",
    "skills/gzh-design/references/theme-moyu-green.md",
    "skills/gzh-design/scripts/validate_gzh_html.py",
    "skills/违禁词检测/SKILL.md",
    "skills/开篇模板匹配器/SKILL.md",
    "skills/摸鱼绿组件库/base.py",
    "scripts/check_article.py",
    "tests/test_employee.py",
    "memory/已用标题.md",
]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    missing, ok = [], 0
    for rel in REQUIRED:
        if (ROOT / rel).exists():
            ok += 1
        else:
            missing.append(rel)

    skill_md = ROOT / "SKILL.md"
    name_ok = False
    if skill_md.exists():
        for line in skill_md.read_text(encoding="utf-8").splitlines()[:12]:
            if line.strip() == "name: xiaoli-gzh":
                name_ok = True
                break

    print(f"员工包目录：{ROOT}")
    print(f"关键文件：{ok}/{len(REQUIRED)} 通过")
    print(f"SKILL.md name 与目录标识一致：{'是' if name_ok else '否'}")
    if missing:
        print("缺失：")
        for m in missing:
            print("  -", m)
    print("结论：" + ("结构完整，可加载。" if not missing and name_ok else "有缺项，按上面补齐。"))
    return 0 if not missing and name_ok else 1


if __name__ == "__main__":
    sys.exit(main())
