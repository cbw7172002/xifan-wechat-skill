#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信公众号 HTML 模板管理器
功能：
  1. 扫描 templates/ 目录，列出可用模板（按分类）
  2. 根据文章标题/主题关键词匹配推荐分类，随机选择模板
  3. 用户手动指定分类或具体模板文件
  4. 读取模板 HTML，替换标题和正文内容
  5. 输出填充后的完整 HTML

使用方式：
  # 交互式：输入文章标题和正文，自动选模板
  python scripts/template_manager.py

  # 命令行参数模式
  python scripts/template_manager.py --title "文章标题" --content "正文段落1\n正文段落2" --category "健康养生"
  python scripts/template_manager.py --title "文章标题" --content "正文" --random  # 随机分类
  python scripts/template_manager.py --list  # 列出所有模板
  python scripts/template_manager.py --template "健康养生/t1.html"  # 只加载模板不填充
"""

import os
import re
import sys
import json
import random
import argparse
from pathlib import Path

# 模板目录（相对于本脚本所在目录）
SCRIPT_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = SCRIPT_DIR / "assets" / "templates"

# AV 占位关键词（用于检测模板是否支持音视频）
AV_PLACEHOLDER_PATTERNS = [
    r"min-height:\s*\d+px;.*background-color:\s*#0b0a0a",  # 视频占位
    r"音频", r"视频", r"VIDEO", r"AUDIO",
    r"点击欣赏", r"视频建议WIFI",
]

# 分类 → 主题关键词映射（用于智能匹配）
CATEGORY_KEYWORDS = {
    "健康养生": ["健康", "养生", "医疗", "疾病", "运动", "健身", "饮食", "营养", "养生", "中医", "西医", "药", "保健品", "长寿", "免疫力", "睡眠", "减肥", "瑜伽", "太极", "食疗"],
    "情感心理": ["爱情", "婚姻", "心理", "情感", "心理咨询", "抑郁", "焦虑", "成长", "人际关系", "亲情", "友情", "失恋", "恋爱", "家庭", "亲子", "情绪", "治愈", "心灵", "自我"],
    "教育学习": ["教育", "学习", "考试", "学校", "培训", "技能", "知识", "儿童", "学生", "高考", "考研", "课程", "自学", "学区房", "早教", "升学", "学业"],
    "时尚生活": ["时尚", "穿搭", "美妆", "潮流", "生活方式", "家居", "装修", "购物", "品牌", "潮流", "护肤", "美容", "穿搭", "精致生活", "极简"],
    "科技数码": ["科技", "数码", "手机", "APP", "人工智能", "AI", "互联网", "芯片", "5G", "智能硬件", "数码", "软件", "操作系统", "编程", "开发", "区块链", "元宇宙"],
    "美食旅行": ["美食", "旅行", "旅游", "餐厅", "烹饪", "食谱", "美食", "打卡", "景点", "攻略", "酒店", "小吃", "奶茶", "咖啡", "烘焙", "自驾游"],
    "职场发展": ["职场", "求职", "面试", "简历", "升职", "加薪", "职场技巧", "办公", "管理", "创业", "副业", "自由职业", "面试技巧", "劳动合同", "离职"],
    "财经投资": ["财经", "投资", "股票", "基金", "理财", "经济", "金融", "楼市", "房地产", "银行", "保险", "基金", "债券", "加密货币", "比特币"],
    "娱乐八卦": ["娱乐", "八卦", "明星", "影视", "综艺", "音乐", "电视剧", "电影", "网红", "直播", "偶像", "演唱会", "热搜", "明星"],
    "新闻时事": ["新闻", "时事", "政策", "国际", "国内", "政治", "社会事件", "财经新闻", "军事", "外交", "两会", "政府工作报告", "改革"],
    "其他": [],  # 兜底分类
}

# 负向关键词（匹配这些词时降低对应分类优先级）
CATEGORY_NEGATIVE = {
    "健康养生": ["八卦", "明星", "娱乐圈"],
    "科技数码": ["美食", "旅行", "明星", "八卦"],
    "时尚生活": ["股票", "基金", "理财", "医疗"],
    "娱乐八卦": ["政治", "经济", "政策", "养生"],
}

# AI 套话检测模式（用于检测模板填充后是否重新引入AI套话）
AI_CLICHE_PATTERNS = [
    r"在当今社会",
    r"随着.*的发展",
    r"本文将从.*角度",
    r"综上所述.*?可以得出结论",
    r"值得注意的是",
    r"不可否认的是",
    r"众所周知",
    r"毋庸置疑",
    r"总而言之",
    r"显而易见",
    r"这无疑",
    r"无独有偶",
    r"从某种意义上说",
]


def discover_templates() -> dict:
    """
    扫描 templates/ 目录，返回 {分类: [(模板文件名, 相对路径), ...]}
    """
    templates = {}
    if not TEMPLATES_DIR.exists():
        print(f"错误：模板目录不存在: {TEMPLATES_DIR}")
        return templates

    for category_dir in sorted(TEMPLATES_DIR.iterdir()):
        if not category_dir.is_dir():
            continue
        category = category_dir.name
        templates[category] = []
        for html_file in sorted(category_dir.glob("*.html")):
            rel_path = f"{category}/{html_file.name}"
            templates[category].append((html_file.name, rel_path))

    return templates


def list_templates(templates: dict):
    """格式化列出所有模板"""
    print("=" * 50)
    print(f"{'分类':<12} {'模板文件':<20}")
    print("=" * 50)
    for category, files in templates.items():
        for filename, relpath in files:
            print(f"{category:<12} {relpath:<20}")
    print(f"\n共 {sum(len(f) for f in templates.values())} 个模板，"
          f"{len(templates)} 个分类")
    print("=" * 50)


def match_category_by_topic(title: str, content: str = "") -> list:
    """
    根据标题和正文中的关键词，返回匹配的分类列表（从高到低排序）
    返回 [(category, score), ...]
    """
    text = (title + " " + content).lower()
    if not text.strip():
        return []

    scores = {}
    for category, keywords in CATEGORY_KEYWORDS.items():
        if not keywords:
            continue
        score = 0
        for kw in keywords:
            count = text.count(kw.lower())
            score += count
        if score > 0:
            scores[category] = score

    # 负向惩罚
    for category, negative_kws in CATEGORY_NEGATIVE.items():
        for neg in negative_kws:
            penalty = text.count(neg.lower())
            if penalty > 0:
                scores[category] = max(0, scores.get(category, 0) - penalty * 2)

    if not scores:
        return [("其他", 0)]  # 兜底

    # 按分数降序
    ranked = sorted(scores.items(), key=lambda x: -x[1])
    # 返回所有有分数的分类
    return ranked if ranked else [("其他", 0)]


def random_select_template(templates: dict, title: str = "", content: str = "",
                           prefer_category: str = "") -> str:
    """
    随机选择一个模板。
    如果 prefer_category 非空，从该分类中随机选。
    否则根据标题/内容关键词匹配分类，优先从最佳匹配分类中随机选。
    如果匹配到多个分类，有 60% 概率从最佳分类选，40% 概率加权随机。

    返回: 模板相对路径，如 "健康养生/t1.html"
    """
    # 如果指定了分类
    if prefer_category and prefer_category in templates:
        files = templates[prefer_category]
        if files:
            return random.choice(files)[1]

    # 根据主题匹配
    if title or content:
        ranked = match_category_by_topic(title, content)
        if ranked:
            best_cat = ranked[0][0]
            # 60% 概率从最佳分类选
            if len(ranked) > 1 and random.random() < 0.4:
                # 40% 概率：从所有有分数的分类中加权随机
                cats_with_scores = [(c, s) for c, s in ranked]
                weights = [s for _, s in cats_with_scores]
                total = sum(weights)
                if total > 0:
                    selected_cat = random.choices(
                        [c for c, _ in cats_with_scores],
                        weights=weights,
                        k=1
                    )[0]
                    files = templates.get(selected_cat, [])
                    if files:
                        return random.choice(files)[1]

            # 从最佳分类选
            files = templates.get(best_cat, [])
            if files:
                return random.choice(files)[1]

    # 兜底：从所有模板中随机选
    all_files = []
    for files in templates.values():
        all_files.extend(files)
    if all_files:
        return random.choice(all_files)[1]

    return ""


def has_av_placeholder(html: str) -> dict:
    """
    检测模板是否支持音视频嵌入。

    返回: {"video": bool, "audio": bool, "patterns": [匹配到的模式]}
    """
    matched = []
    has_video = False
    has_audio = False

    for pattern in AV_PLACEHOLDER_PATTERNS:
        if re.search(pattern, html):
            matched.append(pattern)
            if "视频" in pattern or "VIDEO" in pattern or "#0b0a0a" in pattern:
                has_video = True
            if "音频" in pattern or "AUDIO" in pattern:
                has_audio = True

    return {"video": has_video, "audio": has_audio, "patterns": matched}


def check_deai_quality(html: str) -> dict:
    """
    检查 HTML 中是否还残留有 AI 套话。

    返回: {"cliche_count": int, "cliche_details": [匹配到的套话列表]}
    """
    cliches = []
    for pattern in AI_CLICHE_PATTERNS:
        matches = re.findall(pattern, html)
        for m in matches:
            if isinstance(m, str):
                cliches.append(m)
            elif isinstance(m, tuple):
                cliches.append(str(m[0]))

    return {"cliche_count": len(cliches), "cliche_details": cliches[:10]}


def load_template(template_path: str) -> str:
    """读取模板 HTML 文件"""
    full_path = TEMPLATES_DIR / template_path
    if not full_path.exists():
        raise FileNotFoundError(f"模板文件不存在: {template_path} (完整路径: {full_path})")
    return full_path.read_text(encoding="utf-8")


def fill_template(html: str, title: str, content: str) -> str:
    """
    将文章内容填入模板 HTML。

    替换策略：
    1. <title> 标签 → 文章标题
    2. 主标题 <h1> → 文章标题
    3. 副标题 <h2> → 文章标题的副标题
    4. 引言卡片的第一段 <p>（引言卡片通常是第一个卡片）
    5. 正文段落 → 替换模板中的占位段落
       - 如果模板中有 <p> 正文段落（带 text-indent: 2em 或 line-height: 1.8 等样式），替换前 N 个
       - 如果模板是结构化内容（每个 section 有标题+内容），将正文分段放入各 section
    6. 图片 src → 可以替换为自定义图片（预留）

    注意：不修改模板的结构设计，只替换文字内容。
    """
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, "html.parser")
    body = soup.body if soup.body else soup

    # 1. 替换 <title>
    if soup.title:
        soup.title.string = title

    # 2. 替换主标题 <h1>
    h1 = body.find("h1")
    if h1:
        h1.string = title

    # 3. 替换副标题 <h2>
    h2 = body.find("h2")
    if h2:
        h2.string = f"—— {title}"

    # 4. 替换正文段落
    paragraphs = body.find_all("p", string=True)

    # 分离引言段落和正文段落
    intro_p = None
    body_ps = []
    for p in paragraphs:
        text = p.get_text(strip=True)
        # 跳过纯数字、日期、SVG 内的文本
        if not text or text.isdigit():
            continue
        # 检查是否在引言卡片内（第一个卡片样式中的 p）
        parent = p.parent
        is_intro = False
        depth = 0
        while parent and depth < 3:
            style = parent.get("style", "")
            if "max-width" in style or "box-shadow" in style:
                is_intro = True
                break
            parent = parent.parent
            depth += 1
        if is_intro:
            intro_p = p
        else:
            body_ps.append(p)

    # 替换引言
    if intro_p and content:
        lines = [line.strip() for line in content.split("\n") if line.strip()]
        if lines:
            intro_p.string = lines[0]

    # 替换正文段落：最多替换 len(content_lines) 个段落
    content_lines = [line.strip() for line in content.split("\n") if line.strip()]
    # 如果正文行数少于模板段落数，也适当替换一些
    replace_count = min(max(len(content_lines), 3), len(body_ps))

    for i in range(replace_count):
        if i < len(content_lines):
            body_ps[i].string = content_lines[i]
        elif body_ps[i]:
            # 多余的模板段落清空（可选：也可以保留）
            # body_ps[i].string = ""
            pass

    return str(soup)


def interactive_mode():
    """交互式模式：通过终端对话"""
    templates = discover_templates()
    if not templates:
        print("未找到任何模板，请先下载模板文件。")
        return

    print("\n" + "=" * 50)
    print("   微信公众号 HTML 模板选择器")
    print("=" * 50)

    # Step 1: 获取文章内容
    print("\n请输入文章内容：\n")
    title = input("  标题: ").strip()
    if not title:
        print("标题不能为空！")
        return
    print("  正文（每行一段，输入空行结束）:")
    content_lines = []
    while True:
        line = input("    > ")
        if not line.strip() and content_lines:
            break
        if not line.strip():
            continue
        content_lines.append(line.strip())
    content = "\n".join(content_lines)

    # Step 2: 推荐分类
    ranked = match_category_by_topic(title, content)
    print(f"\n推荐分类: {', '.join(f'{c}({s}分)' for c, s in ranked[:5])}")

    # Step 3: 选择模板
    print("\n选择方式:")
    print("  1. 🎲 随机选择（根据主题匹配）")
    print("  2. 📂 手动指定分类")
    print("  3. 📋 指定具体模板文件")
    print("  4. 📑 列出所有模板供选择")
    print()
    choice = input("  选择 (1-4): ").strip()

    template_path = ""
    if choice == "1":
        template_path = random_select_template(templates, title, content)
    elif choice == "2":
        print(f"\n可用分类: {', '.join(templates.keys())}")
        cat = input("  输入分类名: ").strip()
        if cat in templates:
            template_path = random_select_template(templates, prefer_category=cat)
        else:
            print(f"分类 '{cat}' 不存在！")
            return
    elif choice == "3":
        tpl = input("  输入模板路径 (如 健康养生/t1.html): ").strip()
        if load_template_safe(tpl):
            template_path = tpl
        else:
            return
    elif choice == "4":
        list_templates(templates)
        tpl = input("  输入模板路径: ").strip()
        template_path = tpl if load_template_safe(tpl) else ""
    else:
        print("无效选择！")
        return

    if not template_path:
        print("未选择模板！")
        return

    # Step 4: 填充内容
    try:
        html = load_template(template_path)
        result = fill_template(html, title, content)
        print(f"\n✅ 模板 '{template_path}' 已填充完成！")
        print("-" * 50)
        print(result)
        print("-" * 50)

        # 询问是否保存文件
        save = input("\n是否保存到文件? (y/n): ").strip().lower()
        if save == "y":
            output_name = re.sub(r'[^\w\u4e00-\u9fff]', '_', title[:20]) + "_output.html"
            output_path = Path(output_name)
            output_path.write_text(result, encoding="utf-8")
            print(f"已保存到: {output_path.resolve()}")
    except FileNotFoundError as e:
        print(f"错误: {e}")


def load_template_safe(template_path: str) -> bool:
    """安全检查模板路径是否存在"""
    full_path = TEMPLATES_DIR / template_path
    if not full_path.exists():
        print(f"错误：模板文件不存在: {template_path}")
        return False
    return True


def cli_mode(args):
    """命令行参数模式"""
    templates = discover_templates()

    if args.list:
        list_templates(templates)
        return

    if not args.title:
        print("错误：--title 是必需的参数")
        print("用法: template_manager.py --title '标题' --content '正文'")
        return

    # 加载模板
    if args.template:
        template_path = args.template
    else:
        print(f"🔍 正在分析主题: '{args.title}' ...")
        template_path = random_select_template(
            templates,
            title=args.title,
            content=args.content or "",
            prefer_category=args.category or ""
        )
        print(f"✅ 选中模板: {template_path}")

    try:
        html = load_template(template_path)
    except FileNotFoundError as e:
        print(f"错误: {e}")
        return

    # 填充内容
    result = fill_template(html, args.title, args.content or "")

    if args.output:
        Path(args.output).write_text(result, encoding="utf-8")
        print(f"\n✅ 已输出到: {args.output}")
    else:
        print(f"\n{'=' * 50}")
        print(f"模板: {template_path}")
        print(f"标题: {args.title}")
        print(f"{'=' * 50}")
        print(result)


def main():
    parser = argparse.ArgumentParser(
        description="微信公众号 HTML 模板管理器 - 选择模板并填充内容",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 列出所有模板
  python scripts/template_manager.py --list

  # 命令行模式
  python scripts/template_manager.py --title "健康养生指南" --content "第一段正文\n第二段正文"

  # 指定分类
  python scripts/template_manager.py --title "AI发展趋势" --category "科技数码"

  # 指定具体模板
  python scripts/template_manager.py --title "标题" --content "正文" --template "健康养生/t1.html"

  # 交互式模式（无参数）
  python scripts/template_manager.py
        """
    )
    parser.add_argument("--title", type=str, help="文章标题")
    parser.add_argument("--content", type=str, help="文章正文（每行一段，用 \\n 分隔）")
    parser.add_argument("--category", type=str, help="指定模板分类（自动随机选择该分类下的模板）")
    parser.add_argument("--template", type=str, help="指定具体模板路径（如 健康养生/t1.html）")
    parser.add_argument("--random", action="store_true", help="随机选择模板（忽略主题匹配）")
    parser.add_argument("--list", action="store_true", help="列出所有可用模板")
    parser.add_argument("--output", "-o", type=str, help="输出文件路径")

    args = parser.parse_args()

    # 如果没有提供任何参数，进入交互模式
    if not any([args.list, args.title, args.template, args.random]):
        interactive_mode()
    else:
        cli_mode(args)


if __name__ == "__main__":
    main()
