#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
移除 header/footer 标签
将 HTML 中的 <header> 和 <footer> 标签替换为 <section>，
因为微信公众号发布时不建议使用这两个标签。
"""

import sys
from bs4 import BeautifulSoup


def remove_header_footer(html: str) -> str:
    """
    将 <header> 和 <footer> 标签替换为 <section>。

    Args:
        html: HTML 字符串

    Returns:
        替换后的 HTML 字符串
    """
    if not html:
        return html

    try:
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup.find_all(["header", "footer"]):
            tag.name = "section"
        return str(soup)
    except Exception:
        return html


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            html = f.read()
    else:
        html = sys.stdin.read()

    result = remove_header_footer(html)
    print(result)
