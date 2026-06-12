# xifan-wechat-skill

> Claude Code Skill: WeChat Official Account HTML Layout Design Expert

Transform **Markdown articles** into **beautiful, publish-ready HTML** for WeChat Official Account publishing — with AI-undetection rewriting, intelligent template matching, and a 10-phase professional workflow.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Files](https://img.shields.io/badge/files-2000+-purple)
![Templates](https://img.shields.io/badge/templates-2000+-orange)

## Table of Contents

- [What This Skill Does](#what-this-skill-does)
- [Quick Start](#quick-start)
- [10-Phase Workflow](#10-phase-workflow)
- [Architecture](#architecture)
- [Template Categories](#template-categories)
- [Asset Library](#asset-library)
- [WeChat Publishing Tool](#wechat-publishing-tool)
- [Scripts](#scripts)
- [Configuration](#configuration)
- [Usage](#usage)
- [Output Quality Checklist](#output-quality-checklist)

## What This Skill Does

When you provide a Markdown article, this skill automatically:

1. **Analyzes** the article structure and content (10+ categories)
2. **Rewrites** content to read naturally (3-layer AI undetection engine)
3. **Matches** the best template from 2000+ options across 12 categories
4. **Recommends** section-level assets (titles, paragraphs, images, dividers, CTA)
5. **Handles** images intelligently (quantity matching, color adaptation, layout alignment)
6. **Highlights** keywords with WeChat search links
7. **Inserts** special areas (opening intro, follow-CTA, custom code blocks)
8. **Validates** WeChat compatibility (inline styles only, no `<style>` tags)
9. **Outputs** a single, clean HTML file ready for WeChat Official Account publishing
10. **Creates drafts** on WeChat Official Account platform via `wechat_publisher.py`

## Quick Start

Just tell Claude what you want:

> "帮我排版这篇文章：`article.md`，结尾放二维码引导关注"

The skill handles everything else automatically — template selection, asset matching, content rewriting, image handling, and WeChat compatibility.

## 10-Phase Workflow

```
Phase 1    Read & Parse Markdown          ← Analyze structure, writing DNA
Phase 1.5  Auto-read .env config          ← Skip repeated input
Phase 2    Article Classification         ← 10+ categories (tech, health, emotion, ...)
Phase 3    Special Requirements           ← Keywords, CTAs, custom code
Phase 4    Template Recommendation ── Confirm ✅
Phase 5    Asset Recommendation    ── Confirm ✅
Phase 6    Final Plan Summary      ── Confirm ✅
Phase 7    AI-Undetection Rewriting    ← 3-layer engine (style mimicry, structure smash, emotion)
Phase 8    Fill Template + Special Areas ← Openings, closings, custom HTML
Phase 8.5  Image Matching & Adaptation ── Confirm ✅ (if quantity mismatch)
Phase 9    Keyword Highlighting         ← WeChat search links + styled badges
Phase 10   Style Unification + Validation → Output HTML
```

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    User Input                           │
│             Markdown article + requirements             │
└────────────────────────────┬────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────┐
│  Phase 1-2: Content Analysis & Classification           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ md_parser.py │  │DNA Analysis  │  │Category Match│  │
│  │ (structure)  │  │(style score) │  │(10+ types)   │  │
│  └──────────────┘  └──────────────┘  └──────┬───────┘  │
└─────────────────────────────────────────────┼───────────┘
                                              │
                                              ▼
┌─────────────────────────────────────────────────────────┐
│  Phase 4-5: Template & Asset Recommendation             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ templates/   │  │ section/     │  │ templates/   │  │
│  │ 12 categories│  │ 8 categories │  │ 1000+ HTML   │  │
│  │ 20+ templates│  │ 2000+ items  │  │ asset cards  │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└────────────────────────────┬────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────┐
│  Phase 7: AI Undetection Rewriting                      │
│  ┌──────────────────────────────────────────────────┐   │
│  │ Layer 1: Style Mimicry  │ Layer 2: Structure    │   │
│  │ (preserve author voice) │ (break AI patterns)   │   │
│  └─────────────────────────┴───────────────────────┘   │
│  ┌──────────────────────────────────────────────────┐   │
│  │ Layer 3: Emotion Enhancement │ Audio/Video       │   │
│  │ (add rhetorical questions)   │ placeholder gen   │   │
│  └──────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────┐
│  Phase 10: Post-processing & WeChat Validation          │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────────┐ │
│  │div→sect  │ │auto-indent│ │compress  │ │color unify │ │
│  │(BS4)     │ │(smart)   │ │(remove   │ │(≤3 scheme) │ │
│  │          │ │          │ │ghosts)   │ │            │ │
│  └──────────┘ └──────────┘ └──────────┘ └────────────┘ │
└────────────────────────────┬────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────┐
│  Output: Single HTML file                               │
│  ✓ Inline styles only  ✓ <section> tags                 │
│  ✓ WeChat compatible   ✓ 100% content preserved         │
│  ✓ Ready to publish                               ─────┘
```

## Template Categories

Templates are organized by article category. Choose the category that matches your content:

| Category | Description | Examples |
|----------|-------------|----------|
| `健康养生` | Health & wellness | Diet, exercise, TCM, sleep, immunity |
| `情感心理` | Emotions & psychology | Relationships, family, healing, mental health |
| `教育学习` | Education & learning | Exams, courses, self-study, reading |
| `时尚生活` | Fashion & lifestyle | Clothing, beauty, home, minimalism |
| `科技数码` | Tech & digital | AI, apps, programming, 5G, big models |
| `美食旅行` | Food & travel | Restaurants, recipes, spots, food guides |
| `职场发展` | Career & development | Jobs, interviews, management, startups |
| `财经投资` | Finance & investment | Stocks, funds, real estate, Bitcoin |
| `娱乐八卦` | Entertainment | Movies, TV shows, celebrities, livestreams |
| `新闻时事` | Current events | Policy, international, social events |
| `其他` | General purpose | 10 universal templates |

## Asset Library

The skill ships with 2000+ section-level HTML assets organized by module type:

```
assets/section/
├── 标题/          Titles       ~200 items across 10 styles
│   ├── 编号标题/   Numbered     ┐
│   ├── 图片标题/   Image title  ┘
│   ├── 极简标题/   Minimal
│   └── ...
├── 正文/          Paragraphs   ~311 items across 16 styles
│   ├── 卡片段落/   Card style   ┐
│   ├── 引用段落/   Quote style  ┘
│   ├── 分割线/     Dividers     ~15 items
│   └── ...
├── 图文/          Images       ~334 items across 17 styles
│   ├── 1图居中/     Single center      ┐
│   ├── 2图并排/     Two side-by-side   ┐
│   ├── 3图横排/     Three horizontal   ┐
│   ├── 2上1下/      Masonry layout     ┤ Layout options
│   ├── 4宫格/        4-grid             ┘
│   ├── 轮播图/        Carousel (CSS)   ┐
│   ├── 图+引用/       Image + quote    ┤ Mixed
│   ├── 图+数据/       Image + stats    ┘
│   ├── 音频_视频/      Audio/Video        ~10 items
│   └── ...
├── 引导/          CTA/Guidance   ~177 items
│   ├── 引导关注/    Follow CTA     ~30 items
│   ├── End_结束/    Closing modules  ~20 items
│   └── ...
├── 节日/          Holiday          ~160 items (8 festivals)
├── 行业/          Industry         ~540 items (28 sectors)
├── 布局/          Layout           ~60 items
└── 小元素/         Small elements   ~280 items (14 sub-categories)
```

Each asset is stored as a JSON file (`data.json`) with:
- `style_name` — human-readable style description
- `code` — complete inline-style HTML ready for insertion
- `asset` — list of image references (preserved during replacement)

## WeChat Publishing Tool

After generating the HTML article, use `scripts/wechat_publisher.py` to publish it directly to your WeChat Official Account as a draft.

### Features

1. **Auto-configuration** — Reads `WECHAT_APPID`, `WECHAT_APPSECRET`, `WECHAT_AUTHOR` from `.env`
2. **Access token management** — Automatically fetches and caches the 2-hour valid token
3. **Image upload** — Uploads cover thumbnail + article body images to WeChat servers
4. **Cover selection** — Prompts user to choose a cover icon/emoji from configured options
5. **Smart summary** — Auto-extracts article summary from HTML, respects 120-byte WeChat limit
6. **Draft creation** — Creates a draft with title, content, cover, author, and summary

### Usage

```python
import subprocess, sys

# In your Claude Code session, after generating HTML:
result = subprocess.run(
    ["python3", "scripts/wechat_publisher.py"],
    capture_output=True, text=True
)
# The script will prompt for title, summary, cover choice
# Then creates a draft on your Official Account
```

### .env Configuration

```env
# WeChat Official Account credentials
WECHAT_APPID=wx_your_app_id
WECHAT_APPSECRET=your_app_secret
WECHAT_AUTHOR=饭哥

# Optional: cover icon options (comma-separated)
COVER_ICONS=祝贺,恭喜,🎉,🏆,🎊,👏,🌟,🔥

# Optional: summary character limit (default: 40 Chinese chars)
WECHAT_SUMMARY_LIMIT=40
```

### Workflow

```
Generate HTML Article
        │
        ▼
  python scripts/wechat_publisher.py
        │
        ├─ Read .env → AppID/AppSecret/Author
        │
        ├─ Get access_token (2hr expiry)
        │
        ├─ Upload cover thumbnail → thumb_media_id
        │
        ├─ Upload article images
        │
        ├─ Prompt: Choose cover icon
        │
        ├─ Prompt: Confirm title & summary
        │
        └─ Create draft → media_id
```

## Scripts

| Script | Purpose | Phase |
|--------|---------|-------|
| `md_content_parser.py` | Markdown parsing, structure analysis, category matching, writing DNA detection | 1-2 |
| `deai_content_rewrite.py` | AI-undetection content rewriting (3-layer engine: style mimicry, structure smash, emotion) | 7 |
| `audio_video_handler.py` | Audio/video URL detection + placeholder HTML generation | 7b |
| `template_manager.py` | Template discovery, keyword matching, content filling | 4, 8 |
| `preprocess.py` | Complete post-processing pipeline (div→section + smart indent + compression) | 10 |
| `compress_html.py` | HTML compression (remove newlines and ghost spaces) | 10 |
| `inject_indent.py` | Smart paragraph indentation (skips cards, flex, lists) | 10 |
| `div_to_section.py` | Convert all `<div>` to `<section>` via BeautifulSoup | 10 |
| `remove_absolute.py` | Remove `position: absolute` (not supported in WeChat) | 10 |
| `remove_header_footer.py` | Convert `<header>`/`<footer>` to `<section>` | 10 |
| `extract_images.py` | Extract image URLs from Markdown (debugging) | — |
| `wechat_publisher.py` | Publish HTML to WeChat OA as draft (upload, cover, title, summary) | — |

## Configuration

Use `.env` file to skip confirmation steps:

```env
# Article opening HTML (paste <section> code directly)
OPENING_HTML=<section style="...">Your intro here</section>

# Article closing HTML
CLOSING_HTML=<section style="...">QR code follow prompt</section>

# Keywords for highlighting (comma or newline separated)
KEYWORDS=大模型,AI Agent,RAG,Transformer,大语言模型

# Highlight styles (one-to-one with KEYWORDS)
HIGHLIGHT_STYLE=blue_bg,blue_bg,blue_bg,blue_bg,blue_bg

# Color scheme override (optional)
COLOR_PRIMARY=#3a7bd5
COLOR_SECONDARY=#00b09b
COLOR_BG=#f8f9fa
```

## Usage

This skill activates automatically when your conversation mentions:

- WeChat Official Account article layout (微信公众号文章排版)
- HTML typesetting for WeChat (微信 HTML 排版)
- Markdown to WeChat HTML conversion
- Article typesetting, card UI design, indentation
- HTML compression, image extraction, AI-undetection rewriting
- Audio/video embedding in WeChat articles

No manual invocation needed — just describe what you want and Claude handles the rest.

## Output Quality Checklist

Before outputting HTML, the skill verifies:

- [ ] Content rewritten (no AI clichés, natural structure, human-like)
- [ ] User-confirmed template applied
- [ ] User-confirmed assets applied
- [ ] Color unified (≤ 3 color schemes)
- [ ] Special areas correctly inserted (opening / closing / fixed sections / custom code)
- [ ] Keywords highlighted with WeChat search links
- [ ] Image quantities matched, replacement modules color/layout adapted
- [ ] No `position: absolute`, no `<style>` tags
- [ ] All `<div>` converted to `<section>`
- [ ] Paragraph indentation correctly applied
- [ ] HTML compressed (no ghost spaces)
- [ ] Directly pasteable into WeChat Official Account backend
