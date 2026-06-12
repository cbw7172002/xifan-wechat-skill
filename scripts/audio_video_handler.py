#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
音视频嵌入处理器
检测 Markdown 内容中的音视频链接，匹配 section 素材，生成微信兼容的占位 HTML。

功能：
  1. 从 Markdown 文本中提取视频/音频 URL
  2. 在 section/图文/音频_视频/ 中找到合适的视频/音频占位模板
  3. 生成带播放器框架的微信兼容 HTML
  4. 支持扫描 assets/section/ 中的音视频素材并列出

使用方式：
  python scripts/audio_video_handler.py --content "视频: https://bilibili.com/video/xxx" --video
  python scripts/audio_video_handler.py --list  # 列出可用的音视频素材
"""

import re
import sys
import json
import random
import argparse
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass


# section 素材目录
SECTION_DIR = Path(__file__).resolve().parent.parent / "assets" / "section"
AUDIO_VIDEO_DIR = SECTION_DIR / "图文" / "音频_视频"


@dataclass
class AVTemplate:
    id: str
    name: str
    code: str
    assets: List[str]


class AudioVideoHandler:
    """音视频嵌入处理器"""

    def __init__(self):
        self._templates_cache: Optional[List[AVTemplate]] = None

    def get_templates(self) -> List[AVTemplate]:
        """获取可用的音视频模板列表"""
        if self._templates_cache:
            return self._templates_cache

        templates = []
        if not AUDIO_VIDEO_DIR.exists():
            return templates

        for item_dir in sorted(AUDIO_VIDEO_DIR.iterdir()):
            if not item_dir.is_dir():
                continue
            data_file = item_dir / "data.json"
            if not data_file.exists():
                continue

            try:
                data = json.loads(data_file.read_text(encoding="utf-8"))
                templates.append(AVTemplate(
                    id=item_dir.name,
                    name=data.get("style_name", item_dir.name),
                    code=data.get("code", ""),
                    assets=data.get("asset", []),
                ))
            except (json.JSONDecodeError, IOError):
                continue

        self._templates_cache = templates
        return templates

    def extract_urls(self, content: str) -> Tuple[List[str], List[str]]:
        """从内容中提取视频和音频 URL"""
        video_patterns = [
            r'(https?://(?:www\.)?youtube\.com/watch\?v=[\w-]+)',
            r'(https?://youtu\.be/[\w-]+)',
            r'(https?://(?:www\.)?bilibili\.com/video/[\w]+)',
            r'(https?://(?:www\.)?bilibili\.com/video/BV[\w]+)',
            r'(https?://v\.qq\.com/[\w/]+)',
            r'(https?://(?:www\.)?ixigua\.com/[\w]+)',
            r'(https?://(?:www\.)?douyin\.com/video/[\w]+)',
            r'(https?://channels\.weixin\.qq\.com/[\w/]+)',
        ]
        audio_patterns = [
            r'(https?://[^">\s]+\.mp3[^">\s]*)',
            r'(https?://[^">\s]+\.m4a[^">\s]*)',
            r'(https?://music\.163\.com/[^">\s]+)',
            r'(https?://y\.qq\.com/[^">\s]+)',
            r'(https?://www\.ximalaya\.com/[^">\s]+)',
            r'!\[audio\]\(([^)]+)\)',
        ]

        videos = []
        for pat in video_patterns:
            videos.extend(re.findall(pat, content, re.IGNORECASE))

        audios = []
        for pat in audio_patterns:
            audios.extend(re.findall(pat, content, re.IGNORECASE))

        return list(set(videos)), list(set(audios))

    def generate_video_placeholder(self, video_url: str, title: str = "视频") -> str:
        """为视频生成微信兼容的占位 HTML"""
        templates = self.get_templates()

        # 选择合适的模板（优先用简单视频模板）
        # 89056 = 平板电脑黑白边框模板（通用视频框架）
        # 70193 = 电脑形状边框立体阴影视频模板
        # 13459 = 影视电影胶片视频卡片模板
        # 90027 = 简约视频下划线（有点击提示）
        preferred_ids = ["89056", "70193", "13459", "90027"]

        selected_template = None
        for tid in preferred_ids:
            for t in templates:
                if t.id == tid:
                    selected_template = t
                    break
            if selected_template:
                break

        if not selected_template and templates:
            selected_template = random.choice(templates)

        if not selected_template:
            # 无模板时生成基础占位
            return self._generate_basic_placeholder(video_url, title, "video")

        # 替换模板占位内容
        code = selected_template.code

        # 替换视频名称
        code = re.sub(r'>视频名称<', f'>{title}<', code)
        code = re.sub(r'>（视频建议.*?）<', f'>（点击查看视频）<', code)

        # 添加视频链接提示
        if video_url:
            # 在视频占位区域添加链接信息（微信中视频通常需要手动插入）
            code = code.replace(
                'min-height:150px;',
                f'min-height:150px;cursor:pointer;',
            )
            # 添加 data 属性存储视频 URL
            code = code.replace('<section style="padding:10px 10px; height:auto; background-color:#0b0a0a;',
                              f'<section data-video-url="{video_url}" title="{title}" style="padding:10px 10px; height:auto; background-color:#0b0a0a;')

        return code

    def generate_audio_placeholder(self, audio_url: str, title: str = "音频") -> str:
        """为音频生成微信兼容的占位 HTML"""
        # 微信对音频的支持有限，生成基础占位
        return f"""<section style="padding:16px;background:#f5f5f5;border-radius:8px;margin:12px 0;text-align:center;">
<p style="font-size:14px;color:#666;margin:0 0 8px 0;">🎵 {title}</p>
<p style="font-size:12px;color:#999;margin:0;">请在公众号后台插入音频素材</p>
</section>"""

    def _generate_basic_placeholder(self, url: str, title: str, media_type: str) -> str:
        """生成基础占位 HTML（无模板时）"""
        if media_type == "video":
            return f"""<section style="padding:20px;background:#000;border-radius:8px;margin:16px 0;min-height:200px;display:flex;align-items:center;justify-content:center;">
<section style="text-align:center;color:white;">
<svg width="48" height="48" viewBox="0 0 24 24" fill="white"><path d="M8 5v14l11-7z"/></svg>
<p style="color:white;font-size:14px;margin:12px 0 0;">{title}</p>
</section>
</section>"""
        else:
            return f"""<section style="padding:16px;background:#f5f5f5;border-radius:8px;margin:12px 0;text-align:center;">
<section style="display:flex;align-items:center;justify-content:center;gap:12px;">
<svg width="32" height="32" viewBox="0 0 24 24" fill="#666"><path d="M12 3v9.28c-.47-.17-.97-.28-1.5-.28C8.01 12 6 14.01 6 16.5S8.01 21 10.5 21c2.31 0 4.2-1.75 4.45-4H15V6h4V3h-7z"/></svg>
<p style="font-size:14px;color:#666;">{title}</p>
</section>
</section>"""

    def detect_and_generate(self, content: str) -> str:
        """检测内容中的音视频并生成 HTML 占位片段"""
        video_urls, audio_urls = self.extract_urls(content)

        if not video_urls and not audio_urls:
            return ""

        results = []

        for v_url in video_urls:
            # 尝试从 URL 提取名称
            title = self._guess_title_from_url(v_url)
            html = self.generate_video_placeholder(v_url, title)
            results.append(f"<!-- 视频: {v_url} -->\n{html}")

        for a_url in audio_urls:
            title = self._guess_title_from_url(a_url)
            html = self.generate_audio_placeholder(a_url, title)
            results.append(f"<!-- 音频: {a_url} -->\n{html}")

        return "\n".join(results)

    def _guess_title_from_url(self, url: str) -> str:
        """从 URL 推测内容标题"""
        if "bilibili" in url:
            return "B站视频"
        elif "youtube" in url or "youtu.be" in url:
            return "YouTube 视频"
        elif "v.qq.com" in url:
            return "腾讯视频"
        elif "douyin" in url:
            return "抖音视频"
        elif "ximalaya" in url:
            return "喜马拉雅音频"
        elif "music.163" in url:
            return "网易云音乐"
        elif "y.qq.com" in url:
            return "QQ音乐"
        return "视频" if "video" in url.lower() else "音频"


def main():
    parser = argparse.ArgumentParser(
        description="音视频嵌入处理器 — 为微信公众号文章生成音视频占位 HTML"
    )
    parser.add_argument("--content", "-c", help="包含音视频链接的内容文本")
    parser.add_argument("--file", "-f", help="读取内容文件")
    parser.add_argument("--list", "-l", action="store_true", help="列出所有可用的音视频模板")
    parser.add_argument("--video", "-v", help="为单个视频 URL 生成占位 HTML")
    parser.add_argument("--audio", "-a", help="为单个音频 URL 生成占位 HTML")
    parser.add_argument("--title", "-t", default="媒体内容", help="音视频标题")
    args = parser.parse_args()

    handler = AudioVideoHandler()

    if args.list:
        templates = handler.get_templates()
        print(f"共 {len(templates)} 个音视频模板：\n")
        for t in templates:
            asset_info = f" ({len(t.assets)} 个素材)" if t.assets else ""
            print(f"  [{t.id}] {t.name}{asset_info}")
        return

    if args.video:
        html = handler.generate_video_placeholder(args.video, args.title)
        print(html)
        return

    if args.audio:
        html = handler.generate_audio_placeholder(args.audio, args.title)
        print(html)
        return

    if args.file:
        content = Path(args.file).read_text(encoding="utf-8")
    elif args.content:
        content = args.content
    else:
        print("请提供 --content 或 --file 参数", file=sys.stderr)
        sys.exit(1)

    video_urls, audio_urls = handler.extract_urls(content)
    print(f"检测到 {len(video_urls)} 个视频, {len(audio_urls)} 个音频\n")

    result = handler.detect_and_generate(content)
    if result:
        print(result)
    else:
        print("未检测到音视频链接")


if __name__ == "__main__":
    main()
