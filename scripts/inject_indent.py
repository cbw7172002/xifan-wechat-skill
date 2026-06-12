#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
首行缩进注入工具
为微信公众号 HTML 正文段落的 <p> 标签注入 text-indent: 2em，
同时排除卡片、列表、引用、表格等不需要缩进的元素。
"""

import sys
from bs4 import BeautifulSoup


def inject_indent(html: str) -> str:
    """
    给正文段落注入首行缩进 text-indent: 2em。

    跳过规则:
    - 空段落或短文本 (< 30 字符)
    - 以特殊符号开头 (/ ● - > • * 1. 2. ...)
    - 在列表/引用/表格/代码块/链接内
    - 祖先元素有 text-align:center/right
    - 祖先元素使用 flex/grid/inline-block 布局
    - 祖先元素有背景色/边框/阴影 (卡片检测)
    - 自身已有 text-indent 样式

    Args:
        html: HTML 字符串

    Returns:
        注入缩进后的 HTML 字符串
    """
    if not html:
        return ""

    try:
        soup = BeautifulSoup(html, "html.parser")

        for p in soup.find_all("p"):
            # 文本内容检查
            text = p.get_text().strip()
            if not text or len(text) < 30:
                continue

            # 特殊符号开头跳过
            if text.startswith(("/", "●", "-", ">", "•", "*", "1.", "2.", "3.", "4.", "5.", "#")):
                continue

            should_skip = False

            # 向上查找 5 层祖先，检查豁免条件
            check_list = [p] + list(p.parents)[:5]

            for node in check_list:
                if not hasattr(node, "name"):
                    continue

                # 结构豁免：列表、引用、表格、代码块、按钮、链接
                if node.name in [
                    "li", "blockquote", "th", "td", "figcaption",
                    "pre", "code", "dt", "dd", "button", "a",
                ]:
                    should_skip = True
                    break

                style = node.get("style", "").lower()

                # 对齐豁免
                if "text-align" in style and ("center" in style or "right" in style):
                    should_skip = True
                    break

                # 布局豁免：Flex/Grid/Inline-Block
                if "display" in style and (
                    "flex" in style or "grid" in style or "inline-block" in style
                ):
                    should_skip = True
                    break

                # 装饰豁免：背景/边框/阴影 (卡片检测)
                if "background" in style or "border" in style or "box-shadow" in style:
                    should_skip = True
                    break

            if should_skip:
                continue

            # 检查自身是否已有缩进
            p_style = p.get("style", "").lower()
            if "text-indent" in p_style:
                continue

            # 注入缩进样式
            current_style = p.get("style", "")
            new_style = f"text-indent:2em; {current_style}".strip()
            p["style"] = new_style

        return str(soup)

    except Exception:
        return html


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            html = f.read()
    else:
        html = sys.stdin.read()

    result = inject_indent(html)
    print(result)
