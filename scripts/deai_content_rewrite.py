#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
去AI味内容重构引擎
基于 AIWriteX 对抗检测引擎的四层机制：
  1. 动态风格拟态 — 分析并保留原作者的用词DNA
  2. 结构粉碎 — 打散AI完美的段落结构
  3. 情感色彩增强 — 注入主观表达和口语化元素
  4. 评分反馈 — 检测并修复AI套话残留

使用方式：
  python scripts/deai_content_rewrite.py --input text.txt --output rewrited.txt
  python scripts/deai_content_rewrite.py --input text.txt --intensity 1.5  # 激进模式
"""

import re
import random
import sys
import argparse
from typing import List, Dict, Tuple, Optional
from pathlib import Path


# ============================================================
# AI 套话模式库（从 AIWriteX 去AI味引擎提取）
# ============================================================

AI_CLICHE_PATTERNS = {
    "introductory": [
        r"在当今(时代|社会|世界)",
        r"随着.{2,10}的(发展|进步|普及|到来)",
        r"近年来", r"最近几年", r"当下",
        r"众所周知", r"大家都知道",
        r"本文将从", r"本文将(为|向|从|以)",
    ],
    "transitional": [
        r"首先.{2,15}其次.{2,15}最后",
        r"一方面.{2,10}另一方面",
        r"值得注意的是",
        r"不可否认的是",
        r"值得一提的是",
        r"需要指出的是",
        r"综上所述",
        r"总而言之.*?可以说",
        r"由此(可见|看来|可知)",
    ],
    "conclusive": [
        r"因此我们可以(得出|看到|认为)",
        r"这(无疑|充分|有力)地(证明|说明|表明)",
        r"可以(肯定|确定)地说",
        r"这是一个值得(深思|关注|重视)的问题",
        r"从长远来看",
        r"展望未来",
    ],
    "filler": [
        r"客观来看", r"从某种意义上说", r"显而易见",
        r"毋庸置疑", r"无独有偶", r"不言而喻",
        r"换言之", r"也就是说", r"具体而言",
        r"基于以上", r"据此", r"鉴于",
    ],
}

# 自然口语化插入语
COLLOQUIAL_INSERTIONS = [
    "说实话，", "说真的，", "想一想，", "你可能会问，",
    "有意思的是，", "这么说吧，", "不得不承认，",
    "回过头来看，", "细想想，", "其实吧，",
    "讲真的，", "不少人可能不知道，", "说句心里话，",
    "你发现没有，", "这事挺有意思的，",
]

# 反问句式模板
RHETORICAL_QUESTION_TEMPLATES = [
    "你有没有想过，{topic}？",
    "这不就是{example}吗？",
    "为什么{question}？答案其实很简单。",
    "{statement}，这样一来你还觉得奇怪吗？",
    "说到底，{conclusion}不是吗？",
]

# 感叹句式模板
EXCLAMATION_TEMPLATES = [
    "这确实让人{emotion}！",
    "仔细想想，真的{description}！",
    "{subject}原来可以这么{adjective}！",
    "不得不说，{statement}！",
]

# 段落过渡词（用此替换AI的机械化连接词）
HUMAN_TRANSITIONS = [
    "聊完这个，再说说",
    "这还没完，",
    "换个角度，",
    "更有意思的还在后面：",
    "说到这，顺便提一句",
    "别急，重点来了：",
    "你可能想不到，",
    "等等，先别划走——",
    "讲到这里，不得不提",
    "这让我想起一件事：",
]


class DeAIFlavorEngine:
    """去AI味引擎"""

    def __init__(self, intensity: float = 1.0):
        """
        intensity: 去AI味强度
          - 0.0 ~ 0.8: 保守（仅修复明显AI套话）
          - 0.8 ~ 1.2: 适中（套话替换 + 轻度结构打散）
          - 1.2 ~ 2.0: 激进（全面结构重组 + 情感注入）
        """
        self.intensity = intensity
        self.stats = {
            "cliches_found": 0,
            "cliches_fixed": 0,
            "transitions_added": 0,
            "questions_added": 0,
            "insertions_added": 0,
            "lists_flattened": 0,
        }

    def process(self, text: str) -> str:
        """主处理入口"""
        if not text:
            return text

        # Phase 1: 检测并移除AI套话
        text = self._remove_ai_cliches(text)

        # Phase 2: 动态风格拟态
        dna = self._analyze_writing_dna(text)
        text = self._preserve_style_dna(text, dna)

        # Phase 3: 结构粉碎
        text = self._shatter_structure(text)

        # Phase 4: 情感色彩增强
        if self.intensity >= 0.8:
            text = self._inject_emotion(text)

        # Phase 5: 口语化过渡词替换
        if self.intensity >= 1.0:
            text = self._replace_transitions(text)

        # Phase 6: 列表扁平化
        if self.intensity >= 1.0:
            text = self._flatten_lists(text)

        return text

    def _remove_ai_cliches(self, text: str) -> str:
        """检测并移除/替换 AI 套话"""
        for category, patterns in AI_CLICHE_PATTERNS.items():
            for pattern in patterns:
                matches = re.findall(pattern, text)
                if matches:
                    self.stats["cliches_found"] += len(matches)

                    if category == "introductory":
                        # 用更自然的开头替换
                        replacements = [
                            "最近，", "这段时间，", "跟大家聊聊",
                            "",  # 直接删除
                        ]
                        for match in matches:
                            repl = random.choice(replacements)
                            text = text.replace(match, repl, 1)
                            self.stats["cliches_fixed"] += 1

                    elif category == "conclusive":
                        replacements = [
                            "所以你看，", "说白了，", "其实很简单，",
                            "回过头想想，", "简单来说就是：",
                        ]
                        for match in matches:
                            repl = random.choice(replacements)
                            text = text.replace(match, repl, 1)
                            self.stats["cliches_fixed"] += 1

                    elif category == "transitional":
                        for match in matches:
                            repl = random.choice(HUMAN_TRANSITIONS)
                            text = text.replace(match, repl, 1)
                            self.stats["cliches_fixed"] += 1
                            self.stats["transitions_added"] += 1

                    elif category == "filler":
                        for match in matches:
                            # 直接删除填充词
                            text = text.replace(match, "", 1)
                            self.stats["cliches_fixed"] += 1

        return text

    def _analyze_writing_dna(self, text: str) -> Dict:
        """分析文章的用词DNA"""
        sentences = re.split(r'[。！？.!?\n]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]

        # 口语化程度
        casual_words = r"(吧|啦|嘛|呢|哦|啊|哈|呗|哇|呀)"
        casual_count = sum(1 for s in sentences if re.search(casual_words, s))
        casual_ratio = casual_count / max(len(sentences), 1)

        # 学术化程度
        academic_words = r"(研究|分析|数据|表明|证明|结论|理论|方法)"
        academic_count = sum(1 for s in sentences if re.search(academic_words, s))
        academic_ratio = academic_count / max(len(sentences), 1)

        # 句长变异度
        sentence_lengths = [len(s) for s in sentences]
        avg_len = sum(sentence_lengths) / max(len(sentence_lengths), 1)
        if sentence_lengths:
            variance = sum((l - avg_len) ** 2 for l in sentence_lengths) / len(sentence_lengths)
        else:
            variance = 0

        # 第一/第二人称使用
        personal_pronouns = r"(我|我们|你|你们)"
        personal_count = sum(1 for s in sentences if re.search(personal_pronouns, s))
        personal_ratio = personal_count / max(len(sentences), 1)

        return {
            "casual_ratio": casual_ratio,
            "academic_ratio": academic_ratio,
            "avg_sentence_len": round(avg_len, 1),
            "sentence_variance": round(variance, 1),
            "personal_ratio": personal_ratio,
            "sentence_count": len(sentences),
        }

    def _preserve_style_dna(self, text: str, dna: Dict) -> str:
        """保留原作风格DNA，不引入外来风格"""
        # 如果原文口语化程度高，确保不引入学术化表达
        if dna["casual_ratio"] > 0.3:
            # 移除可能引入的学术化词
            text = re.sub(r'(?<!\w)(研究表明|数据分析显示|实证表明)', r'很多人发现\1', text)

        # 如果原文很少用第一/第二人称，不要强行加入
        # （这里保持原文风格，不在preserve阶段强制修改）

        return text

    def _shatter_structure(self, text: str) -> str:
        """结构粉碎：打散AI完美结构"""
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]

        if len(paragraphs) < 3:
            return text

        # 1. 段落长度随机微调
        # 合并某些短段落，拆分某些长段落
        if self.intensity >= 1.0:
            new_paragraphs = []
            skip_next = False
            for i, para in enumerate(paragraphs):
                if skip_next:
                    skip_next = False
                    continue

                # 如果两个短段落相邻且主题相关，合并
                if (i + 1 < len(paragraphs)
                        and len(para) < 80
                        and len(paragraphs[i + 1]) < 80
                        and random.random() < 0.4 * self.intensity):
                    new_paragraphs.append(para + "  " + paragraphs[i + 1])
                    skip_next = True
                    continue

                # 长段落偶尔拆分
                if len(para) > 250 and random.random() < 0.3 * self.intensity:
                    sentences = re.split(r'(?<=[。！？])', para)
                    split_point = len(sentences) // 2
                    part1 = "".join(sentences[:split_point])
                    part2 = "".join(sentences[split_point:])
                    if part1 and part2:
                        new_paragraphs.append(part1)
                        new_paragraphs.append(part2)
                        continue

                new_paragraphs.append(para)

            paragraphs = new_paragraphs

        # 2. 段落长短交错检查
        # 确保没有连续3段长度都非常接近（AI特征）
        if len(paragraphs) >= 3:
            for i in range(len(paragraphs) - 2):
                lens = [len(paragraphs[i]), len(paragraphs[i + 1]), len(paragraphs[i + 2])]
                avg = sum(lens) / 3
                if all(abs(l - avg) < 30 for l in lens) and avg > 50:
                    # 三段太工整，随机修改其中一段
                    target = random.randint(0, 2)
                    if target == 0:
                        # 拉长：添加一个口语化插入
                        paragraphs[i] += random.choice(COLLOQUIAL_INSERTIONS) + paragraphs[i]
                    elif target == 1:
                        # 缩短：拆分为两段
                        if len(paragraphs[i + 1]) > 60:
                            sentences = re.split(r'(?<=[。！？])', paragraphs[i + 1])
                            if len(sentences) > 2:
                                split_at = len(sentences) // 2
                                paragraphs[i + 1] = "".join(sentences[:split_at])
                                paragraphs.insert(i + 2, "".join(sentences[split_at:]))

        return "\n\n".join(paragraphs)

    def _inject_emotion(self, text: str) -> str:
        """情感色彩增强"""
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]

        if not paragraphs:
            return text

        # 1. 在合适位置插入反问句
        if self.intensity >= 1.0 and len(paragraphs) > 3:
            # 在文章中间位置插入反问
            insert_pos = len(paragraphs) // 2
            para_text = paragraphs[insert_pos]

            # 提取关键概念用于反问
            key_words = re.findall(r'[\u4e00-\u9fff]{3,6}', para_text)
            if key_words:
                topic = random.choice(key_words)
                question = f"你有没有想过，{topic}到底是怎么一回事？"
                paragraphs.insert(insert_pos + 1, question)
                self.stats["questions_added"] += 1

        # 2. 随机加入口语化插入语
        if self.intensity >= 0.8:
            for i in range(len(paragraphs)):
                if len(paragraphs[i]) > 60 and random.random() < 0.2 * self.intensity:
                    insertion = random.choice(COLLOQUIAL_INSERTIONS)
                    # 插入到段落开头或第一个句号后
                    first_period = paragraphs[i].find("。")
                    if first_period > 0 and first_period < 50:
                        paragraphs[i] = (
                            paragraphs[i][:first_period + 1]
                            + insertion
                            + paragraphs[i][first_period + 1:]
                        )
                    else:
                        paragraphs[i] = insertion + paragraphs[i]
                    self.stats["insertions_added"] += 1

        # 3. 结尾添加人文色彩（如果太客观）
        if len(paragraphs) > 1:
            last_para = paragraphs[-1]
            if (len(last_para) > 40
                    and "？" not in last_para
                    and "！" not in last_para
                    and random.random() < 0.5 * self.intensity):
                endings = [
                    "说起来，{content}",
                    "想想看，{content}是不是挺有道理的？",
                    "好了，今天就跟大家聊到这里。{content}",
                ]
                template = random.choice(endings)
                paragraphs[-1] = template.format(content=last_para)

        return "\n\n".join(paragraphs)

    def _replace_transitions(self, text: str) -> str:
        """用人类化过渡词替换机械连接词"""
        # 替换"首先...其次...最后..."结构
        if re.search(r"首先.*其次", text):
            patterns = [
                (r"首先[，,]\s*", "先说说"),
                (r"其次[，,]\s*", "再来看"),
                (r"最后[，,]\s*", "最后聊聊"),
                (r"此外[，,]\s*", "还有一点："),
                (r"另一方面[，,]\s*", "换个角度，"),
            ]
            for old, new in patterns:
                if random.random() < 0.6 * self.intensity:
                    text = re.sub(old, new, text)
                    self.stats["transitions_added"] += 1

        return text

    def _flatten_lists(self, text: str) -> str:
        """列表扁平化：将部分列表转为自然段落"""
        lines = text.split("\n")
        new_lines = []
        in_list = False
        list_buffer = []

        for line in lines:
            stripped = line.strip()

            # 检测列表项
            is_list_item = bool(re.match(r'^\s*\d+[\.\、)]\s', stripped) or
                                re.match(r'^\s*[-*+]\s', stripped))

            if is_list_item:
                in_list = True
                content = re.sub(r'^\s*\d+[\.\、)]\s*', '', stripped)
                content = re.sub(r'^\s*[-*+]\s*', '', content)
                list_buffer.append(content)
                self.stats["lists_flattened"] += 1
            else:
                # 列表结束
                if in_list and list_buffer:
                    # 以一定概率将列表转换为段落
                    if random.random() < 0.6 * self.intensity:
                        # 用过渡词连接
                        connectors = ["；", "。此外，", "。有意思的是，", "。更关键的是，"]
                        flattened = ""
                        for i, item in enumerate(list_buffer):
                            if i == 0:
                                flattened += item
                            else:
                                flattened += random.choice(connectors) + item
                        flattened += "。"
                        new_lines.append(flattened)
                    else:
                        # 保留列表但去掉序号
                        for item in list_buffer:
                            new_lines.append(f"· {item}")

                    list_buffer = []
                    in_list = False

                new_lines.append(line)

        # 处理末尾列表
        if list_buffer:
            if random.random() < 0.6 * self.intensity:
                flattened = "；".join(list_buffer) + "。"
                new_lines.append(flattened)
            else:
                for item in list_buffer:
                    new_lines.append(f"· {item}")

        return "\n".join(new_lines)

    def get_stats(self) -> Dict:
        """获取处理统计"""
        return self.stats


def main():
    parser = argparse.ArgumentParser(
        description="去AI味内容重构引擎 — 让AI生成的文章读起来像真人写的"
    )
    parser.add_argument("--input", "-i", required=True, help="输入文本文件路径")
    parser.add_argument("--output", "-o", help="输出文件路径（默认：input_rewrited.txt）")
    parser.add_argument(
        "--intensity", "-I", type=float, default=1.0,
        help="去AI味强度: 0.5=保守, 1.0=适中(默认), 1.5=激进"
    )
    parser.add_argument("--stats", "-s", action="store_true", help="显示处理统计")
    args = parser.parse_args()

    # 读取输入
    input_text = Path(args.input).read_text(encoding="utf-8")

    # 处理
    engine = DeAIFlavorEngine(intensity=args.intensity)
    result = engine.process(input_text)

    # 输出
    output_path = args.output or args.input.replace(".txt", "_rewrited.txt")
    if not output_path.endswith(".txt"):
        output_path += "_rewrited.txt"
    Path(output_path).write_text(result, encoding="utf-8")

    print(f"已处理: {args.input} → {output_path}")
    print(f"字数: {len(input_text)} → {len(result)}")

    if args.stats:
        stats = engine.get_stats()
        print(f"\n处理统计:")
        for key, val in stats.items():
            print(f"  {key}: {val}")


if __name__ == "__main__":
    main()
