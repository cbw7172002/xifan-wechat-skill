#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HTML 压缩工具
移除 HTML 中的换行、缩进空格和注释，消除微信排版中的"幽灵空隙"。
"""

import re
import sys


def compress_html(content: str) -> str:
    """
    智能压缩 HTML。

    - 移除 HTML 注释
    - 移除标签间的换行和缩进空格
    - 移除标签之间的纯空白
    - 清理所有换行符

    Args:
        content: 原始 HTML 字符串

    Returns:
        压缩后的 HTML 字符串
    """
    if not content:
        return content

    # 1. 移除注释
    content = re.sub(r"<!--.*?-->", "", content, flags=re.DOTALL)

    # 2. 核心修复：移除 ">" 后的换行符和缩进空格
    content = re.sub(r">[\n\r]+\s*", ">", content)

    # 3. 移除 "<" 前面的换行和缩进
    content = re.sub(r"\s+<", "<", content)

    # 4. 移除标签之间的纯空白
    content = re.sub(r">\s+<", "><", content)

    # 5. 清理剩余换行符
    content = content.replace("\n", "").replace("\r", "")

    return content


if __name__ == "__main__":
    # 支持从 stdin 或文件读取
    if len(sys.argv) > 1:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            html = f.read()
    else:
        html = sys.stdin.read()

    result = compress_html(html)
    print(result)
