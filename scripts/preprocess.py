#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整 HTML 预处理流水线
按顺序执行所有微信兼容处理步骤：
  div→section → 移除 header/footer → 移除绝对定位 → 首行缩进 → HTML 压缩
  额外：去AI味质量检查（检测最终HTML中是否残留AI套话）
"""

import sys
import re

from compress_html import compress_html
from div_to_section import ensure_section_tags
from remove_header_footer import remove_header_footer
from remove_absolute import remove_absolute_position
from inject_indent import inject_indent


# AI 套话检测模式
AI_CLICHE_PATTERNS = [
    r"在当今社会", r"随着.{2,10}的(发展|进步|普及)",
    r"本文将从.*角度", r"综上所述.*?可以得出结论",
    r"值得注意的是", r"不可否认的是", r"众所周知",
    r"毋庸置疑", r"总而言之", r"显而易见",
    r"这无疑", r"无独有偶", r"从某种意义上说",
    r"首先.{2,15}其次.{2,15}最后",
    r"一方面.{2,10}另一方面",
]


def check_deai_quality(html: str) -> dict:
    """检测 HTML 中残留的 AI 套话"""
    cliches = []
    for pattern in AI_CLICHE_PATTERNS:
        matches = re.findall(pattern, html)
        for m in matches:
            cliches.append(str(m) if isinstance(m, str) else str(m[0]))

    return {"cliche_count": len(cliches), "cliches": cliches[:10]}


def preprocess_wechat_html(html: str, check_deai: bool = False) -> str:
    """
    完整预处理流水线。

    执行顺序:
    1. div → section (确保所有容器为 section)
    2. 移除 header/footer (替换为 section)
    3. 移除 position: absolute (微信不支持)
    4. 首行缩进 (为正文段落注入 text-indent: 2em)
    5. HTML 压缩 (去除换行和幽灵空格)

    Args:
        html: 原始 HTML 字符串
        check_deai: 是否进行去AI味质量检查并报告

    Returns:
        预处理后的 HTML 字符串
    """
    if not html:
        return html

    # Step 1: div → section
    html = ensure_section_tags(html)

    # Step 2: 移除 header/footer
    html = remove_header_footer(html)

    # Step 3: 移除绝对定位
    html = remove_absolute_position(html)

    # Step 4: 首行缩进
    html = inject_indent(html)

    # Step 5: HTML 压缩
    html = compress_html(html)

    # Step 6 (可选): 去AI味质量检查
    if check_deai:
        result = check_deai_quality(html)
        if result["cliche_count"] > 0:
            print(f"⚠️  检测到 {result['cliche_count']} 处疑似AI套话:", file=sys.stderr)
            for c in result["cliches"][:5]:
                print(f"   - \"{c[:50]}...\"", file=sys.stderr)
            print("   建议运行 deai_content_rewrite.py 进一步处理", file=sys.stderr)

    return html


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="HTML 预处理流水线（微信兼容 + 去AI味检查）")
    parser.add_argument("input", nargs="?", help="输入 HTML 文件路径（可选，默认从 stdin 读取）")
    parser.add_argument("--check-deai", action="store_true", help="检查并报告AI套话残留")
    args = parser.parse_args()

    if args.input:
        with open(args.input, "r", encoding="utf-8") as f:
            html = f.read()
    else:
        html = sys.stdin.read()

    result = preprocess_wechat_html(html, check_deai=args.check_deai)
    print(result)
