#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""小立 · 离线测试（15 项，无第三方依赖）

运行：python3 tests/test_employee.py
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_article as ca  # noqa: E402
import install as inst  # noqa: E402

GOOD = """---
title: 一个人带十五个 AI 员工，到底怎么分工
author: 栋哥
---

很多人问我，一个人怎么可能带得动十五个 AI 员工？我先说结论：不是带上岗，是先把活拆成岗位，再给每个岗位一套规则。

## 一、先把活拆开

拆活的标准只有一个，就是这个动作能不能被写清楚。写得清楚，交出去；写不清楚，留给自己。我拿我自己来讲，最早我把写稿也交出去，结果每一篇都要重讲一遍规则，后来把规则写成文件，它才真正接得住。

## 二、规则要能落地

规则不是喊口号，是能验收的标准。比如说一条内容不许用破折号，不许用直角引号，这两条写进文件，谁写都跑不掉。做不到的规则，等于没写。

## 三、你明天就能做的三步

第一步，把你每天重复三次以上的活写下来。第二步，给它配一份验收清单。第三步，交出去，然后只改它改不对的地方。

想系统学这套做法，WorkBuddy 实战训练营正式价 499 元，七节直播带练，课程终身回看，配套资料和飞书知识库一起给。想报名，私信发送 WorkBuddy。
"""


def errs(text):
    _, _, errors, warnings = ca.check(text)
    return errors, warnings


def codes(errors):
    return [e["code"] for e in errors]


class TestCheckArticle(unittest.TestCase):
    def test_01_good_article_passes(self):
        errors, _ = errs(GOOD)
        self.assertEqual(errors, [], f"合格稿不该报 ERROR：{codes(errors)}")

    def test_02_dash_detected(self):
        bad = GOOD.replace("拆活的标准只有一个，", "拆活的标准只有一个\u2014\u2014就是能写清。")
        errors, _ = errs(bad)
        self.assertIn("E004", codes(errors))

    def test_03_corner_quotes_detected(self):
        bad = GOOD.replace("规则要能落地", "规则要能\u300c落地\u300d")
        errors, _ = errs(bad)
        self.assertIn("E005", codes(errors))

    def test_04_halfwidth_punct_detected(self):
        bad = GOOD.replace("做不到的规则，等于没写。", "做不到的规则,等于没写.")
        errors, _ = errs(bad)
        self.assertIn("E006", codes(errors))

    def test_05_blacklist_detected(self):
        bad = GOOD.replace("很多人问我", "洋哥也问过我")
        errors, _ = errs(bad)
        self.assertIn("E007", codes(errors))

    def test_06_student_number_1500_blocked(self):
        bad = GOOD.replace("配套资料和飞书知识库一起给", "已经带过 1500+ 学员")
        errors, _ = errs(bad)
        self.assertIn("E008", codes(errors))

    def test_07_missing_frontmatter(self):
        errors, _ = errs("## 标题\n\n正文一点点。")
        self.assertIn("E002", codes(errors))

    def test_08_wrong_author(self):
        bad = GOOD.replace("author: 栋哥", "author: 小编")
        errors, _ = errs(bad)
        self.assertIn("E003", codes(errors))

    def test_09_empty_body(self):
        errors, _ = errs("---\ntitle: 空\nauthor: 栋哥\n---\n")
        self.assertIn("E001", codes(errors))

    def test_10_local_image_blocked(self):
        bad = GOOD + "\n\n![封面](/Users/YOUR_NAME/Desktop/cover.jpg)\n"
        errors, _ = errs(bad)
        self.assertIn("E010", codes(errors))

    def test_11_ai_cliche_is_warning_not_error(self):
        bad = GOOD.replace("拆活的标准只有一个", "综上所述，拆活的标准只有一个")
        errors, warnings = errs(bad)
        self.assertEqual(errors, [])
        self.assertIn("W002", [w["code"] for w in warnings])

    def test_12_code_block_ignored(self):
        ok = GOOD + "\n\n```python\nprint(\"hi, there: ok\")\n```\n"
        errors, _ = errs(ok)
        self.assertNotIn("E006", codes(errors))

    def test_13_cli_json_output(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = ca.main(["--json", str(self._write(GOOD))])
        self.assertEqual(code, 0)
        data = json.loads(buf.getvalue())
        self.assertEqual(data["errors"], 0)
        self.assertGreater(data["stats"]["chars"], 300)

    def test_14_cli_exit_code_on_error(self):
        bad = GOOD.replace("author: 栋哥", "author: 别人")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = ca.main([str(self._write(bad))])
        self.assertEqual(code, 1)
        self.assertIn("先修 ERROR 再排版", buf.getvalue())

    def test_15_package_structure_complete(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = inst.main(["--check"])
        self.assertEqual(code, 0, buf.getvalue())
        self.assertEqual((ROOT / "SKILL.md").exists(), True)
        texts = "".join(
            (ROOT / name).read_text(encoding="utf-8")
            for name in ["SKILL.md", "岗位说明.md", "references/00-方法论总纲.md"]
        )
        for key in ["小立", "xiaoli-gzh", "摸鱼绿", "草稿箱", "1000+", "499"]:
            self.assertIn(key, texts)

    # ---- 小工具 ----
    def _write(self, text: str) -> Path:
        tmp = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8")
        tmp.write(text)
        tmp.close()
        self.addCleanup(lambda: Path(tmp.name).unlink(missing_ok=True))
        return Path(tmp.name)


if __name__ == "__main__":
    unittest.main(verbosity=2)
