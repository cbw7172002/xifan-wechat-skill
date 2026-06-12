#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
移除绝对定位
将 HTML 中所有 position: absolute 替换为 position: relative，
因为微信发布时会移除 position: absolute。
"""

import re
import sys


def remove_absolute_position(html: str) -> str:
    """
    移除所有 position: absolute 声明。

    Args:
        html: HTML 字符串

    Returns:
        移除绝对定位后的 HTML 字符串
    """
    if not html:
        return html

    # 移除 position: absolute (大小写不敏感)
    html = re.sub(r'position\s*:\s*absolute\s*;', '', html, flags=re.IGNORECASE)
    # 清理可能留下的多余分号
    html = re.sub(r';;', ';', html)
    # 清理尾部多余分号
    html = re.sub(r';\s*([\";])', r'\1', html)

    return html


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            html = f.read()
    else:
        html = sys.stdin.read()

    result = remove_absolute_position(html)
    print(result)
