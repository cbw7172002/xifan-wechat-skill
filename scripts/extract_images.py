#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
提取图片 URL 工具
从 HTML 中提取所有图片 URL，方便后续上传到微信服务器或替换。
"""

import re
import sys


def extract_image_urls(html: str) -> list:
    """
    从 HTML 中提取所有 <img> 标签的 src URL。

    Args:
        html: HTML 字符串

    Returns:
        URL 列表
    """
    if not html:
        return []

    # 匹配 src="URL" 或 src='URL'
    pattern = r'<img[^>]+?src=["\']([^"\']+)["\'][^>]*?>'
    urls = re.findall(pattern, html, re.IGNORECASE)
    return list(set(urls))  # 去重


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            html = f.read()
    else:
        html = sys.stdin.read()

    urls = extract_image_urls(html)
    for url in urls:
        print(url)
