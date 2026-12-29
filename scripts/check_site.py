#!/usr/bin/env python3
"""静态站点构建前校验：检查 HTML 本地链接/资源是否存在、标签是否闭合。"""
from __future__ import annotations

import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Checker(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.errors: list[str] = []
        self.refs: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append(tag)
        for k, v in attrs:
            if k in ("href", "src") and v:
                self.refs.append(v)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"unexpected </{tag}> (open: {self.stack[-3:]})")
            return
        self.stack.pop()


def check_page(page: Path) -> list[str]:
    problems: list[str] = []
    c = Checker()
    try:
        c.feed(page.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        return [f"{page}: 无法解析 HTML: {exc}"]
    c.close()
    if c.stack:
        problems.append(f"{page}: 标签未闭合 {c.stack[:5]}")
    for e in c.errors:
        problems.append(f"{page}: {e}")
    for ref in c.refs:
        parts = urlsplit(ref)
        if parts.scheme in ("http", "https", "mailto", "data") or parts.netloc:
            continue
        if ref.startswith("#"):
            continue
        path = unquote(parts.path)
        target = (page.parent / path).resolve()
        if not target.exists():
            problems.append(f"{page}: 引用的本地文件不存在 -> {ref}")
    return problems


def main() -> int:
    pages = sorted(p for p in ROOT.rglob("*.html") if ".git" not in p.parts)
    if not pages:
        print("没有找到 HTML 页面", file=sys.stderr)
        return 1
    problems: list[str] = []
    for p in pages:
        problems += check_page(p)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    print(f"站点校验通过：{len(pages)} 个页面，全部本地引用可解析")
    for p in pages:
        print(" -", p.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
