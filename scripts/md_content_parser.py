#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Markdown 内容解析器
解析 Markdown 文件，提取结构化内容并匹配文章分类。

功能：
  1. 解析 Markdown 标题层级（H1-H6）
  2. 提取正文段落、图片链接、列表、引用
  3. 检测音视频嵌入链接
  4. 基于关键词匹配12类文章分类
  5. 分析写作风格特征（口语化/书面化/情感倾向）

使用方式：
  python scripts/md_content_parser.py input.md
  python scripts/md_content_parser.py input.md --json  # JSON 输出
"""

import re
import sys
import json
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple


# 分类关键词映射（参考 AIWriteX template_manager.py）
CATEGORY_KEYWORDS = {
    "健康养生": [
        "健康", "养生", "医疗", "疾病", "运动", "健身", "饮食", "营养",
        "中医", "西医", "药", "保健品", "长寿", "免疫力", "睡眠", "减肥",
        "瑜伽", "太极", "食疗", "体检", "预防", "康复", "穴位", "针灸",
    ],
    "情感心理": [
        "爱情", "婚姻", "心理", "情感", "抑郁", "焦虑", "成长", "人际关系",
        "亲情", "友情", "失恋", "恋爱", "家庭", "亲子", "情绪", "治愈",
        "心灵", "自我", "孤独", "幸福", "沟通", "情商",
    ],
    "教育学习": [
        "教育", "学习", "考试", "学校", "培训", "技能", "知识", "儿童",
        "学生", "高考", "考研", "课程", "自学", "学区房", "早教", "升学",
        "学业", "阅读", "读书", "大学", "留学", "英语",
    ],
    "时尚生活": [
        "时尚", "穿搭", "美妆", "潮流", "生活方式", "家居", "装修", "购物",
        "品牌", "护肤", "美容", "精致生活", "极简", "设计", "收纳",
    ],
    "科技数码": [
        "科技", "数码", "手机", "APP", "人工智能", "AI", "互联网", "芯片",
        "5G", "智能硬件", "软件", "操作系统", "编程", "开发", "区块链",
        "元宇宙", "机器人", "数据", "算法", "大模型",
    ],
    "美食旅行": [
        "美食", "旅行", "旅游", "餐厅", "烹饪", "食谱", "打卡", "景点",
        "攻略", "酒店", "小吃", "奶茶", "咖啡", "烘焙", "自驾游", "探店",
        "米其林",
    ],
    "职场发展": [
        "职场", "求职", "面试", "简历", "升职", "加薪", "管理", "创业",
        "副业", "自由职业", "劳动合同", "离职", "跳槽", "领导力", "效率",
        "时间管理",
    ],
    "财经投资": [
        "财经", "投资", "股票", "基金", "理财", "经济", "金融", "楼市",
        "房地产", "银行", "保险", "债券", "加密货币", "比特币", "A股",
        "美股", "港股", "基金定投", "资产配置",
    ],
    "娱乐八卦": [
        "娱乐", "八卦", "明星", "影视", "综艺", "音乐", "电视剧", "电影",
        "网红", "直播", "偶像", "演唱会", "热搜", "追剧", "票房",
    ],
    "新闻时事": [
        "新闻", "时事", "政策", "国际", "国内", "政治", "军事", "外交",
        "两会", "政府工作报告", "改革", "法规", "社会事件",
    ],
    "其他": [],  # 兜底分类
}

# 负向关键词惩罚
CATEGORY_NEGATIVE = {
    "健康养生": ["八卦", "明星", "娱乐圈", "股票"],
    "科技数码": ["美食", "旅行", "明星", "八卦"],
    "时尚生活": ["股票", "基金", "理财", "医疗"],
    "娱乐八卦": ["政治", "经济", "政策", "养生"],
}

# AI 套话检测模式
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
    r"首先.*其次.*最后",
    r"一方面.*另一方面",
    r"显而易见",
    r"因此我们可以",
    r"这无疑",
    r"无独有偶",
    r"从某种意义上说",
    r"客观来看",
]


@dataclass
class ParsedSection:
    level: int           # 标题层级 1-6
    title: str           # 章节标题
    content: str         # 章节正文
    images: List[str]    # 图片 URL 列表
    is_list: bool        # 是否为列表内容
    has_quote: bool      # 是否包含引用


@dataclass
class WritingDNA:
    colloquial_score: float   # 口语化程度 0-1
    academic_score: float     # 学术化程度 0-1
    emotional_score: float    # 情感浓烈度 0-1
    short_sentence_ratio: float  # 短句比例
    avg_paragraph_len: float  # 平均段落字数
    unique_words: int         # 独特词汇数
    cliche_count: int         # AI套话计数
    common_words: Dict[str, int]  # 高频词统计


@dataclass
class ParsedMarkdown:
    title: str
    subtitle: str
    summary: str
    sections: List[ParsedSection]
    images: List[str]
    video_urls: List[str]
    audio_urls: List[str]
    word_count: int
    category_scores: Dict[str, int]
    best_category: str
    writing_dna: WritingDNA
    raw_text: str
    metadata: Dict[str, any]


class MarkdownParser:
    """Markdown 文件解析器"""

    def __init__(self):
        pass

    def parse_file(self, filepath: str) -> ParsedMarkdown:
        """解析 Markdown 文件"""
        content = Path(filepath).read_text(encoding="utf-8")
        return self.parse(content)

    def parse(self, content: str) -> ParsedMarkdown:
        """解析 Markdown 内容"""
        lines = content.split("\n")
        raw_text = self._strip_markdown_format(content)

        # 提取标题
        title = self._extract_title(lines)
        subtitle = self._extract_subtitle(lines)

        # 提取所有图片
        images = self._extract_images(content)

        # 提取音视频链接
        video_urls = self._extract_video_urls(content)
        audio_urls = self._extract_audio_urls(content)

        # 提取章节
        sections = self._extract_sections(lines)

        # 生成摘要
        summary = self._generate_summary(raw_text)

        # 计算字数
        word_count = len(raw_text)

        # 匹配分类
        category_scores = self._match_category(title + " " + raw_text)
        best_category = max(category_scores, key=category_scores.get) if category_scores else "其他"

        # 分析写作DNA
        writing_dna = self._analyze_writing_dna(raw_text)

        return ParsedMarkdown(
            title=title,
            subtitle=subtitle,
            summary=summary,
            sections=sections,
            images=images,
            video_urls=video_urls,
            audio_urls=audio_urls,
            word_count=word_count,
            category_scores=category_scores,
            best_category=best_category,
            writing_dna=writing_dna,
            raw_text=raw_text,
            metadata={
                "section_count": len(sections),
                "image_count": len(images),
                "has_video": len(video_urls) > 0,
                "has_audio": len(audio_urls) > 0,
            },
        )

    def _extract_title(self, lines: List[str]) -> str:
        """提取主标题"""
        for line in lines:
            line = line.strip()
            if line.startswith("# "):
                return line[2:].strip()
            # 下划线标题
            if len(line) > 5 and not line.startswith("#"):
                # 检查下一行是否是 ======
                idx = lines.index(line)
                if idx + 1 < len(lines) and re.match(r"^=+$", lines[idx + 1].strip()):
                    return line.strip()
        return "Untitled"

    def _extract_subtitle(self, lines: List[str]) -> str:
        """提取副标题（H2 且包含"__"或较短）"""
        for line in lines[1:8]:
            line = line.strip()
            if line.startswith("## "):
                candidate = line[3:].strip()
                if len(candidate) < 60 and candidate not in ("正文", "引言", "内容"):
                    return candidate
        return ""

    def _extract_images(self, content: str) -> List[str]:
        """提取所有图片 URL"""
        # Markdown 图片: ![alt](url)
        md_pattern = r'!\[.*?\]\(([^)]+)\)'
        # HTML 图片: <img src="url">
        html_pattern = r'<img[^>]+?src=["\']([^"\']+)["\']'
        images = []
        images.extend(re.findall(md_pattern, content))
        images.extend(re.findall(html_pattern, content, re.IGNORECASE))
        return list(set(images))

    def _extract_video_urls(self, content: str) -> List[str]:
        """提取视频链接"""
        patterns = [
            r'(https?://(?:www\.)?youtube\.com/watch\?v=[\w-]+)',
            r'(https?://youtu\.be/[\w-]+)',
            r'(https?://(?:www\.)?bilibili\.com/video/[\w]+)',
            r'(https?://v\.qq\.com/[\w/]+)',
            r'(https?://(?:www\.)?ixigua\.com/[\w]+)',
            r'(https?://(?:www\.)?douyin\.com/video/[\w]+)',
            r'(https?://mp\.weixin\.qq\.com/s/[\w-]+)',  # 微信视频号
        ]
        urls = []
        for pat in patterns:
            urls.extend(re.findall(pat, content, re.IGNORECASE))
        return list(set(urls))

    def _extract_audio_urls(self, content: str) -> List[str]:
        """提取音频链接"""
        patterns = [
            r'(https?://[^">\s]+\.mp3[^">\s]*)',
            r'(https?://[^">\s]+\.m4a[^">\s]*)',
            r'(https?://music\.163\.com/[^">\s]+)',
            r'(https?://y\.qq\.com/[^">\s]+)',
            r'(https?://www\.ximalaya\.com/[^">\s]+)',
            r'(https?://www\.qingting\.fm/[^">\s]+)',
        ]
        urls = []
        for pat in patterns:
            urls.extend(re.findall(pat, content, re.IGNORECASE))
        # 也检查 Markdown 音频语法
        urls.extend(re.findall(r'!\[audio\]\(([^)]+)\)', content))
        return list(set(urls))

    def _extract_sections(self, lines: List[str]) -> List[ParsedSection]:
        """提取章节结构"""
        sections = []
        current_section = None

        for line in lines:
            line_stripped = line.strip()

            # 检测标题
            header_match = re.match(r'^(#{1,6})\s+(.+)$', line_stripped)
            if header_match:
                level = len(header_match.group(1))
                title = header_match.group(2).strip()

                # 保存前一个章节
                if current_section and current_section.content.strip():
                    sections.append(current_section)

                current_section = ParsedSection(
                    level=level,
                    title=title,
                    content="",
                    images=[],
                    is_list=False,
                    has_quote=False,
                )
                continue

            if current_section:
                # 检测列表
                if re.match(r'^\s*[-*+]\s', line_stripped) or re.match(r'^\s*\d+\.\s', line_stripped):
                    current_section.is_list = True

                # 检测引用
                if line_stripped.startswith(">"):
                    current_section.has_quote = True

                # 检测图片
                img_match = re.findall(r'!\[.*?\]\(([^)]+)\)', line_stripped)
                if img_match:
                    current_section.images.extend(img_match)

                current_section.content += line_stripped + "\n"

        # 添加最后一个章节
        if current_section and current_section.content.strip():
            sections.append(current_section)

        return sections

    def _generate_summary(self, text: str) -> str:
        """生成文章摘要（取前2-3句）"""
        sentences = re.split(r'[。！？]', text)
        sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 10]
        summary = "。".join(sentences[:3])
        if len(summary) > 200:
            summary = summary[:200] + "..."
        return summary

    def _match_category(self, text: str) -> Dict[str, int]:
        """关键词匹配分类（含负向惩罚）"""
        text_lower = text.lower()
        scores = {}

        for category, keywords in CATEGORY_KEYWORDS.items():
            if not keywords:
                scores[category] = 0
                continue
            score = sum(text_lower.count(kw.lower()) for kw in keywords)
            scores[category] = score

        # 负向惩罚
        for category, negatives in CATEGORY_NEGATIVE.items():
            for neg in negatives:
                penalty = text_lower.count(neg.lower())
                if penalty > 0 and category in scores:
                    scores[category] = max(0, scores[category] - penalty * 2)

        return scores

    def _analyze_writing_dna(self, text: str) -> WritingDNA:
        """分析写作风格 DNA"""
        if not text:
            return WritingDNA(0, 0, 0, 0, 0, 0, 0, {})

        sentences = re.split(r'[。！？.!?\n]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]

        # 口语化指标
        colloquial_patterns = [
            r'吧', r'啦', r'嘛', r'呢', r'哦', r'啊', r'哈',
            r'说实话', r'说实话', r'说真的', r'不得不说',
            r'我觉得', r'我觉得', r'你想想', r'你知道吗',
            r'真的', r'太.*了', r'简直',
        ]
        colloquial_hits = sum(
            1 for s in sentences for p in colloquial_patterns if re.search(p, s)
        )
        colloquial_score = min(1.0, colloquial_hits / max(len(sentences) * 0.3, 1))

        # 学术化指标
        academic_patterns = [
            r'研究', r'分析', r'数据', r'统计', r'理论',
            r'文献', r'实验', r'调查', r'实证', r'结论',
            r'表明', r'证明', r'显示', r'指出',
        ]
        academic_hits = sum(
            1 for s in sentences for p in academic_patterns if re.search(p, s)
        )
        academic_score = min(1.0, academic_hits / max(len(sentences) * 0.3, 1))

        # 情感浓烈度
        emotional_patterns = [
            r'\!+', r'\？', r'\?', r'\！',
            r'震惊', r'惊喜', r'感动', r'愤怒', r'悲伤',
            r'快乐', r'幸福', r'痛苦', r'希望', r'梦想',
            r'竟然', r'居然', r'不可思议', r'太棒了',
        ]
        emotional_hits = sum(
            1 for s in sentences for p in emotional_patterns if re.search(p, s)
        )
        emotional_score = min(1.0, emotional_hits / max(len(sentences) * 0.3, 1))

        # 短句比例
        short_sentence_ratio = sum(1 for s in sentences if len(s) < 15) / max(len(sentences), 1)

        # 平均段落长（按换行分隔）
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        avg_para_len = sum(len(p) for p in paragraphs) / max(len(paragraphs), 1)

        # AI 套话计数
        cliche_count = sum(
            1 for p in AI_CLICHE_PATTERNS if re.search(p, text)
        )

        # 高频词（中文字符2+字的词）
        words = re.findall(r'[\u4e00-\u9fff]{2,4}', text)
        word_freq = {}
        for w in words:
            word_freq[w] = word_freq.get(w, 0) + 1
        # 取前20高频词
        common_words = dict(sorted(word_freq.items(), key=lambda x: -x[1])[:20])

        return WritingDNA(
            colloquial_score=round(colloquial_score, 2),
            academic_score=round(academic_score, 2),
            emotional_score=round(emotional_score, 2),
            short_sentence_ratio=round(short_sentence_ratio, 2),
            avg_paragraph_len=round(avg_para_len, 1),
            unique_words=len(word_freq),
            cliche_count=cliche_count,
            common_words=common_words,
        )

    def _strip_markdown_format(self, content: str) -> str:
        """移除 Markdown 格式符号，返回纯文本"""
        text = content
        # 移除标题标记
        text = re.sub(r'^#{1,6}\s+', '', text, flags=re.MULTILINE)
        # 移除粗体/斜体
        text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
        text = re.sub(r'\*(.*?)\*', r'\1', text)
        # 移除链接
        text = re.sub(r'\[([^\]]*)\]\([^)]+\)', r'\1', text)
        # 移除图片
        text = re.sub(r'!\[.*?\]\([^)]+\)', '', text)
        # 移除代码块
        text = re.sub(r'```[\s\S]*?```', '', text)
        # 移除行内代码
        text = re.sub(r'`([^`]+)`', r'\1', text)
        # 移除列表标记
        text = re.sub(r'^\s*[-*+]\s+', '', text, flags=re.MULTILINE)
        text = re.sub(r'^\s*\d+\.\s+', '', text, flags=re.MULTILINE)
        # 移除引用标记
        text = re.sub(r'^>\s*', '', text, flags=re.MULTILINE)
        # 移除空行
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text.strip()


def main():
    parser = MarkdownParser()

    if len(sys.argv) < 2:
        print("用法: python md_content_parser.py <input.md> [--json]", file=sys.stderr)
        sys.exit(1)

    filepath = sys.argv[1]
    result = parser.parse_file(filepath)

    if "--json" in sys.argv:
        output = {
            "title": result.title,
            "subtitle": result.subtitle,
            "summary": result.summary,
            "sections": [
                {
                    "level": s.level,
                    "title": s.title,
                    "content": s.content[:200],
                    "images": s.images,
                    "is_list": s.is_list,
                    "has_quote": s.has_quote,
                }
                for s in result.sections
            ],
            "images": result.images,
            "video_urls": result.video_urls,
            "audio_urls": result.audio_urls,
            "word_count": result.word_count,
            "category_scores": result.category_scores,
            "best_category": result.best_category,
            "writing_dna": {
                "colloquial_score": result.writing_dna.colloquial_score,
                "academic_score": result.writing_dna.academic_score,
                "emotional_score": result.writing_dna.emotional_score,
                "short_sentence_ratio": result.writing_dna.short_sentence_ratio,
                "avg_paragraph_len": result.writing_dna.avg_paragraph_len,
                "unique_words": result.writing_dna.unique_words,
                "cliche_count": result.writing_dna.cliche_count,
                "common_words": dict(list(result.writing_dna.common_words.items())[:10]),
            },
            "metadata": result.metadata,
        }
        print(json.dumps(output, ensure_ascii=False, indent=2))
    else:
        print(f"标题: {result.title}")
        if result.subtitle:
            print(f"副标题: {result.subtitle}")
        print(f"分类: {result.best_category} ({dict(list(result.category_scores.items())[:3])})")
        print(f"字数: {result.word_count}")
        print(f"章节数: {len(result.sections)}")
        print(f"图片: {len(result.images)} 张")
        if result.video_urls:
            print(f"视频: {len(result.video_urls)} 个")
        if result.audio_urls:
            print(f"音频: {len(result.audio_urls)} 个")
        print(f"\n写作DNA分析:")
        dna = result.writing_dna
        print(f"  口语化: {'█' * int(dna.colloquial_score * 20)}{' ' * (20 - int(dna.colloquial_score * 20))} ({dna.colloquial_score})")
        print(f"  学术化: {'█' * int(dna.academic_score * 20)}{' ' * (20 - int(dna.academic_score * 20))} ({dna.academic_score})")
        print(f"  情感度: {'█' * int(dna.emotional_score * 20)}{' ' * (20 - int(dna.emotional_score * 20))} ({dna.emotional_score})")
        print(f"  短句比: {dna.short_sentence_ratio}")
        print(f"  AI套话: {dna.cliche_count} 处")
        print(f"  独特词: {dna.unique_words}")
        print(f"\n高频词: {', '.join(list(dna.common_words.keys())[:10])}")


if __name__ == "__main__":
    main()
