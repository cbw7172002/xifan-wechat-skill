#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
div 转 section 工具
将 HTML 中的 <div> 标签全部转换为 <section>，以提升微信兼容性。
"""

import sys
from bs4 import BeautifulSoup


def ensure_section_tags(html: str) -> str:
    """
    将所有 <div> 标签转换为 <section>。

    Args:
        html: 包含 div 标签的 HTML 字符串

    Returns:
        所有 div 被替换为 section 的 HTML 字符串
    """
    if not html:
        return html

    try:
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup.find_all("div"):
            tag.name = "section"
        return str(soup)
    except Exception:
        # 解析失败时返回原始内容
        return html


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            html = f.read()
    else:
        html = sys.stdin.read()

    result = ensure_section_tags(html)
    print(result)
