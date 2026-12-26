#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import zipfile
from html import escape as html_escape, unescape as html_unescape
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree

# 单次检测最大字符数
MAX_CONTENT_LENGTH = 3000

# 检测服务地址
API_URL = "https://redfox.hk/story/api/cozeSkill/sensitiveWordSearch"

# 服务方预置的访问凭证名称
ENV_KEY_NAME = "REDFOX_API_KEY"

# 额度不足的业务码
QUOTA_CODES = {3210, 3201}

WORD_TYPE_NAMES = {
    "banned-word": "禁用词",
    "sensitive-word": "敏感词",
    "industry-banned-word": "行业禁用词",
}

SPAN_PATTERN = re.compile(
    r'<span class="(banned-word|sensitive-word|industry-banned-word)">(.*?)</span>',
    re.DOTALL,
)

TEXT_EXTENSIONS = {".txt", ".csv", ".md", ".log", ".json", ".xml"}
HTML_EXTENSIONS = {".html", ".htm"}

BLOCK_TAGS = {
    "address", "article", "aside", "blockquote", "br", "dd", "div", "dl",
    "dt", "fieldset", "figcaption", "figure", "footer", "form", "h1", "h2",
    "h3", "h4", "h5", "h6", "header", "hr", "li", "main", "nav", "ol", "p",
    "pre", "section", "table", "tbody", "td", "tfoot", "th", "thead", "tr", "ul",
}

SKIP_TAGS = {"head", "script", "style", "noscript", "template", "svg"}


class QuotaExceeded(Exception):
    pass


class HtmlTextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self._skip_depth = 0
        self._parts = []

    def handle_starttag(self, tag, attrs):
        if tag in SKIP_TAGS:
            self._skip_depth += 1
        elif tag in BLOCK_TAGS:
            self._parts.append("\n")

    def handle_startendtag(self, tag, attrs):
        if tag in BLOCK_TAGS:
            self._parts.append("\n")

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS:
            if self._skip_depth:
                self._skip_depth -= 1
        elif tag in BLOCK_TAGS:
            self._parts.append("\n")

    def handle_data(self, data):
        if not self._skip_depth:
            self._parts.append(data)

    def text(self):
        raw = "".join(self._parts)
        raw = re.sub(r"[ \t\r\f\v]+", " ", raw)
        raw = re.sub(r" *\n *", "\n", raw)
        raw = re.sub(r"\n{3,}", "\n\n", raw)
        return raw.strip()


def _decode_bytes(data, charset=None):
    for encoding in (charset, "utf-8-sig", "gb18030"):
        if not encoding:
            continue
        try:
            return data.decode(encoding)
        except (UnicodeDecodeError, LookupError):
            continue
    return data.decode("utf-8", errors="replace")


def _extract_docx(file_path):
    try:
        with zipfile.ZipFile(file_path) as archive:
            document_xml = archive.read("word/document.xml")
    except (zipfile.BadZipFile, KeyError, OSError) as exc:
        raise Exception(f"Word 文档解析失败: {exc}")

    try:
        root = ElementTree.fromstring(document_xml)
    except ElementTree.ParseError as exc:
        raise Exception(f"Word 文档内容异常: {exc}")

    namespace = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    paragraphs = []
    for paragraph in root.iter(f"{namespace}p"):
        text = "".join(
            node.text or "" for node in paragraph.iter(f"{namespace}t")
        ).strip()
        if text:
            paragraphs.append(text)
    return "\n".join(paragraphs).strip()


def _html_to_text(html):
    parser = HtmlTextExtractor()
    try:
        parser.feed(html)
        parser.close()
    except Exception:
        return re.sub(r"<[^>]+>", " ", html).strip()
    return parser.text()


def extract_from_file(file_path):
    """从文件中提取文本（DOCX 与常见文本类型）"""
    path = Path(file_path)
    if not path.is_file():
        raise Exception(f"文件不存在: {file_path}")

    suffix = path.suffix.lower()
    if suffix == ".docx":
        return _extract_docx(path)
    if suffix == ".doc":
        raise Exception("暂不支持旧版 .doc 文件，请另存为 .docx 或 TXT 后重试")
    if suffix in HTML_EXTENSIONS:
        return _html_to_text(_decode_bytes(path.read_bytes())).strip()
    if suffix in TEXT_EXTENSIONS:
        return _decode_bytes(path.read_bytes()).strip()
    raise Exception(
        f"不支持的文件类型: {suffix or '未知'}，支持 DOCX、TXT、CSV、MD、LOG、JSON、XML、HTML"
    )


def _fetch_url(url, timeout=30):
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        },
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        raw = response.read()
        charset = response.headers.get_content_charset()
    return _decode_bytes(raw, charset)


def extract_from_web(url):
    """从网页中提取正文文字"""
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    try:
        html = _fetch_url(url)
    except urllib.error.HTTPError as exc:
        raise Exception(f"网页访问失败: HTTP {exc.code}")
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise Exception(f"网页访问失败: {exc}")

    text = _html_to_text(html)
    if not text:
        raise Exception("网页中未提取到可检测的文字内容")
    return text


def _get_api_key():
    api_key = os.getenv(ENV_KEY_NAME, "").strip()
    if not api_key:
        raise ValueError(
            f"未配置检测服务凭证 {ENV_KEY_NAME}，请联系服务提供方完成配置后重试"
        )
    return api_key


def _call_api(content, platform="公众号", source="公众号违禁词查询", max_retries=2):
    """调用违禁词检测服务（POST + JSON）"""
    payload = json.dumps(
        {"content": content, "platform": platform, "source": source},
        ensure_ascii=False,
    ).encode("utf-8")
    headers = {
        "Content-Type": "application/json; charset=utf-8",
        "Accept": "application/json",
        "X-API-KEY": _get_api_key(),
    }

    last_error = None
    for attempt in range(max_retries + 1):
        try:
            request = urllib.request.Request(
                API_URL, data=payload, headers=headers, method="POST"
            )
            with urllib.request.urlopen(request, timeout=30) as response:
                body = response.read().decode("utf-8", errors="replace")
            resp = json.loads(body)

            api_code = resp.get("code", 0)
            if api_code in QUOTA_CODES:
                raise QuotaExceeded(resp.get("msg") or "检测服务额度不足")
            if api_code != 2000:
                raise Exception(
                    f"检测服务返回异常: code={api_code}, msg={resp.get('msg', '未知')}"
                )
            return resp.get("data") or {}

        except QuotaExceeded:
            raise
        except urllib.error.HTTPError as exc:
            if exc.code >= 500 and attempt < max_retries:
                time.sleep(1 * (attempt + 1))
                continue
            raise Exception(f"检测请求失败: HTTP {exc.code}")
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_error = exc
            if attempt < max_retries:
                time.sleep(1 * (attempt + 1))
                continue
            raise Exception(f"检测服务连接失败，已重试{max_retries}次: {exc}")
        except json.JSONDecodeError:
            raise Exception("检测服务返回内容异常，请稍后重试")

    raise Exception(f"检测服务连接失败: {last_error}")


def _repair_api_html(html):
    """修复检测服务在英文子串命中时插入到 HTML 标签内部的标注，避免标签结构被破坏。"""
    pattern = re.compile(
        r'(<[^<>]*?)'
        r'(<span class="(?:banned-word|sensitive-word|industry-banned-word)">)'
        r'([^<>]*)'
        r'(</span>)'
        r'([^<>]*?>)'
    )
    previous = None
    while previous != html:
        previous = html
        html = pattern.sub(r"\1\3\5", html)
    return html


def _find_english_false_positives(content, words):
    """找出仅作为更长英文单词子串出现的命中词。"""
    false_words = set()
    for word in words:
        if not (word.isascii() and word.isalpha()):
            continue
        pattern = re.compile(re.escape(word), re.IGNORECASE)
        has_standalone = False
        for match in pattern.finditer(content):
            start, end = match.span()
            before = content[start - 1] if start > 0 else ""
            after = content[end] if end < len(content) else ""
            if not (before.isascii() and before.isalpha()) and not (
                after.isascii() and after.isalpha()
            ):
                has_standalone = True
                break
        if not has_standalone:
            false_words.add(word.lower())
    return false_words


def _highlight_words(content, words):
    escaped = html_escape(content)
    if not words:
        return escaped

    patterns = []
    for word in sorted(words, key=len, reverse=True):
        escaped_word = html_escape(word)
        if word.isascii() and word.isalpha():
            patterns.append(
                rf"(?<![A-Za-z]){re.escape(escaped_word)}(?![A-Za-z])"
            )
        else:
            patterns.append(re.escape(escaped_word))

    combined = re.compile("|".join(patterns), re.IGNORECASE)
    return combined.sub(
        lambda match: f'<span style="color:red">{match.group(0)}</span>',
        escaped,
    )


def check_sensitive_words(content):
    """检测文案中的违禁词，返回命中词、类型与标注结果"""
    if len(content) > MAX_CONTENT_LENGTH:
        return {
            "status": "error",
            "platform": "公众号",
            "original_content": content[:200] + "...",
            "error": f"文案内容过长（{len(content)}字符），单次上限为{MAX_CONTENT_LENGTH}字符，请缩减后重试",
        }

    try:
        api_data = _call_api(content)

        api_content = _repair_api_html(api_data.get("content") or "")
        original_content = api_data.get("originalContent") or content
        match_pairs = [
            (css_class, html_unescape(word_text).strip())
            for css_class, word_text in SPAN_PATTERN.findall(api_content)
        ]
        match_pairs = [(css_class, word) for css_class, word in match_pairs if word]

        all_words = list(dict.fromkeys(word for _, word in match_pairs))
        false_positive_words = _find_english_false_positives(original_content, all_words)

        sensitive_words = []
        derived_types = []
        seen_types = set()
        for css_class, word in match_pairs:
            if word.lower() in false_positive_words:
                continue
            if word not in sensitive_words:
                sensitive_words.append(word)
            type_name = WORD_TYPE_NAMES.get(css_class)
            if type_name and type_name not in seen_types:
                seen_types.add(type_name)
                derived_types.append(type_name)

        api_types = api_data.get("prohibitedWordsType") or []
        prohibited_words_type = [t for t in api_types if t in seen_types]
        for type_name in derived_types:
            if type_name not in prohibited_words_type:
                prohibited_words_type.append(type_name)

        html_content = _highlight_words(original_content, sensitive_words)

        return {
            "status": "success",
            "platform": "公众号",
            "original_content": original_content,
            "sensitive_words": sensitive_words,
            "prohibited_words_type": prohibited_words_type,
            "word_count": len(sensitive_words),
            "html_content": html_content,
        }

    except QuotaExceeded as exc:
        return {
            "status": "error",
            "platform": "公众号",
            "original_content": content,
            "error": f"{exc}，请联系服务提供方补充额度后重试",
        }
    except ValueError as exc:
        return {
            "status": "error",
            "platform": "公众号",
            "original_content": content,
            "error": str(exc),
        }
    except Exception as exc:
        return {
            "status": "error",
            "platform": "公众号",
            "original_content": content,
            "error": f"处理失败: {exc}",
        }


def main():
    parser = argparse.ArgumentParser(description="公众号违禁词检测工具")

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--content", help="直接传入文案文本")
    group.add_argument("--file", help="文件路径（支持 DOCX 与常见文本类型）")
    group.add_argument("--url", help="网页地址")

    parser.add_argument(
        "--extract-only",
        action="store_true",
        help="仅提取文本不检测，返回提取的文本内容和长度",
    )

    args = parser.parse_args()

    try:
        if args.content is not None:
            text = args.content
        elif args.file is not None:
            text = extract_from_file(args.file)
        elif args.url is not None:
            text = extract_from_web(args.url)
        else:
            print(json.dumps({"status": "error", "error": "请指定输入方式：--content、--file 或 --url"}, ensure_ascii=False))
            return
    except Exception as exc:
        print(json.dumps({"status": "error", "error": f"文本提取失败: {exc}"}, ensure_ascii=False))
        return

    if not text:
        print(json.dumps({"status": "error", "error": "未提取到文本内容"}, ensure_ascii=False))
        return

    if args.extract_only:
        print(json.dumps({"status": "extracted", "content": text, "length": len(text)}, ensure_ascii=False))
        return

    result = check_sensitive_words(text)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
