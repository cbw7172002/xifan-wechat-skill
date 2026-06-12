#!/usr/bin/env python3
"""wechat_publisher.py — 微信公众号文章发布工具（集成 xifan-wechat-skills）

功能：
  1. 读取 .env 配置（微信 AppID/AppSecret/Author）
  2. 获取 access_token
  3. 上传图片到微信服务器（缩略图 + 正文图片）
  4. 引导用户选择封面图 / 输入自定义封面
  5. 引导用户确认/输入标题和摘要
  6. 创建草稿

.env 配置格式：
  WECHAT_APPID=wx1d0fdb7c313d9235
  WECHAT_APPSECRET=30b7633866d153620d1dbeea86e6c87b
  WECHAT_AUTHOR=饭哥

  # 可选：封面图配置（逗号分隔，用于自动选择）
  COVER_ICONS=祝贺,恭喜,🎉,🏆,🎊,👏,🌟,🔥

  # 可选：文章摘要限制（微信摘要限制 120 字节 = 40 中文字）
  WECHAT_SUMMARY_LIMIT=40

注意：此脚本在 AI 交互环境中通过 Python 子进程调用，
      用户输入由 AI 代为收集后传入。
"""

import json
import os
import re
import sys
import time
import urllib.request
import urllib.error


# ==================== 默认配置 ====================

DEFAULT_COVER_ICONS = ["祝贺", "恭喜", "🎉", "🏆", "🎊", "👏", "🌟", "🔥"]
DEFAULT_AUTHOR = "饭哥"
SUMMARY_MAX_BYTES = 40  # 微信摘要 120 字节 = 40 中文字


# ==================== 工具函数 ====================

def load_env(env_file):
    """从 .env 文件读取配置。"""
    config = {}
    if os.path.exists(env_file):
        with open(env_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, _, value = line.partition("=")
                    config[key.strip()] = value.strip()
    return config


def find_config():
    """查找 .env 配置文件。"""
    env_paths = [
        os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"),
        os.path.join(os.getcwd(), ".env"),
        os.path.join(os.path.expanduser("~"), ".claude", "projects", "-opt-claudeProjects", "wechat-credentials.env"),
    ]
    for p in env_paths:
        if os.path.exists(p):
            config = load_env(p)
            if "WECHAT_APPID" in config or "appid" in config:
                print(f"[config] 从 {p} 读取配置")
                return config
    return {}


# ==================== 微信 API ====================

def get_access_token(appid, appsecret):
    """获取 access_token（有效期2小时）。"""
    url = (
        f"https://api.weixin.qq.com/cgi-bin/token?"
        f"grant_type=client_credential&appid={appid}&secret={appsecret}"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "access_token" not in data:
        print(f"[ERROR] 获取 access_token 失败: {data}")
        sys.exit(1)
    print(f"[token] access_token 获取成功")
    return data["access_token"]


def upload_thumb(access_token, local_path, img_type="image/jpg"):
    """上传永久图片素材（缩略图），返回 media_id。"""
    url = f"https://api.weixin.qq.com/cgi-bin/material/add_material?access_token={access_token}&type=image"

    boundary = "----WeChatFormBoundary"
    with open(local_path, "rb") as f:
        image_data = f.read()

    body = []
    body.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"media\"; filename=\"thumb.jpg\"\r\nContent-Type: {img_type}\r\n\r\n".encode())
    body.append(image_data)
    body.append(f"\r\n--{boundary}--\r\n".encode())

    post_data = b"".join(body)
    req = urllib.request.Request(
        url, data=post_data,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}", "User-Agent": "Mozilla/5.0"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "media_id" not in data:
        print(f"[upload_thumb ERROR] {data}")
        return None
    print(f"[upload_thumb] media_id: {data['media_id']}")
    return data.get("media_id")


def upload_news_image(access_token, local_path):
    """上传图片到文章素材库，返回可引用的 url。"""
    url = f"https://api.weixin.qq.com/cgi-bin/media/uploadimg?access_token={access_token}"

    boundary = "----WeChatFormBoundary"
    ext = os.path.splitext(local_path)[1].lower()
    img_type = "image/jpeg" if ext in (".jpg", ".jpeg") else "image/png"

    with open(local_path, "rb") as f:
        image_data = f.read()

    body = []
    body.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"media\"; filename=\"img{ext}\"\r\nContent-Type: {img_type}\r\n\r\n".encode())
    body.append(image_data)
    body.append(f"\r\n--{boundary}--\r\n".encode())

    post_data = b"".join(body)
    req = urllib.request.Request(
        url, data=post_data,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}", "User-Agent": "Mozilla/5.0"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "url" not in data:
        print(f"[upload_news_image ERROR] {data}")
        return None
    return data["url"]


def create_draft(access_token, title, content, author, thumb_media_id):
    """创建草稿。

    注意：json.dumps 必须用 ensure_ascii=False，否则中文会被编码成 \\uXXXX。
    同时不能做 html.escape()，否则 HTML 标签 < > 会被转义。
    """
    url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={access_token}"

    news_item = {
        "title": title,
        "author": author,
        "content": content,
        "content_docversion": 4,  # 新版富文本格式
        "thumb_media_id": thumb_media_id,
    }

    # 关键：ensure_ascii=False 保留原始中文和 HTML 标签，不做转义
    payload = json.dumps({"articles": [news_item]}, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url, data=payload,
        headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "media_id" not in data:
        print(f"[ERROR] 创建草稿失败: {data}")
        sys.exit(1)
    print(f"[draft] 草稿创建成功! media_id: {data['media_id']}")
    return data["media_id"]


def extract_summary_from_html(html_code, max_bytes=SUMMARY_MAX_BYTES):
    """从 HTML 正文中提取摘要（前 N 个中文字）。

    微信摘要限制：120 字节（约 40 个中文字）。
    提取策略：去掉 HTML 标签，取前 N 个中文字。
    """
    import re
    # 去掉 HTML 标签
    text = re.sub(r'<[^>]+>', ' ', html_code)
    # 去掉多余空白
    text = re.sub(r'\s+', '', text)
    # 取前 max_bytes 字节
    summary = text[:max_bytes]
    # 截断到完整中文字
    summary_bytes = summary.encode("utf-8")[:max_bytes].decode("utf-8", errors="ignore")
    return summary_bytes


def suggest_cover_icons(config):
    """从配置获取封面图标/表情列表。"""
    icons_str = config.get("COVER_ICONS", "")
    if icons_str:
        return [x.strip() for x in icons_str.split(",") if x.strip()]
    return DEFAULT_COVER_ICONS[:]


# ==================== 交互式引导 ====================

def prompt_cover_icon(cover_icons, user_input=None):
    """引导用户选择封面图标/表情。

    返回用户选择的字符串，用于生成封面。
    """
    icons = suggest_cover_icons(cover_icons)
    print()
    print("=" * 50)
    print("📸 封面图/表情选择")
    print("=" * 50)
    print()
    print("可用的封面图标/表情：")
    for i, icon in enumerate(icons, 1):
        print(f"  {i}. {icon}")
    print()
    print("请选择（输入编号 / 输入自定义文字 / 说「随机」）：")

    if user_input is not None:
        user_input = user_input.strip()
        # 编号选择
        if user_input.isdigit():
            idx = int(user_input) - 1
            if 0 <= idx < len(icons):
                return icons[idx]
            return user_input  # 无效编号，原样返回
        # 随机
        if user_input in ("随机", "random", "r"):
            import random
            chosen = random.choice(icons)
            print(f"[cover] 随机选择: {chosen}")
            return chosen
        # 自定义文字
        return user_input
    return None  # 交互式场景


def truncate_for_wechat(text, max_bytes):
    """截断文本到微信字节限制。"""
    encoded = text.encode("utf-8")[:max_bytes]
    return encoded.decode("utf-8", errors="ignore")


def prompt_draft_config(html_file, config, title_input=None, summary_input=None, icon_input=None):
    """引导用户配置标题、摘要、封面，返回创建草稿所需的全部参数。

    在非交互环境（脚本调用）中，使用默认值。
    """
    with open(html_file, "r", encoding="utf-8") as f:
        html_code = f.read()

    # 1. 自动提取摘要
    auto_summary = extract_summary_from_html(html_code)
    print()
    print("=" * 50)
    print("📝 草稿配置")
    print("=" * 50)
    print()
    print(f"自动提取摘要: {auto_summary}")
    print(f"摘要限制: {SUMMARY_MAX_BYTES} 个中文字 ({SUMMARY_MAX_BYTES*3} 字节)")

    if summary_input is not None:
        summary = summary_input
        if len(summary.encode("utf-8")) > SUMMARY_MAX_BYTES * 3:
            summary = truncate_for_wechat(summary, SUMMARY_MAX_BYTES * 3)
            print(f"[summary] 摘要已截断: {summary}")
        else:
            print(f"[summary] 用户指定: {summary}")
    else:
        summary = auto_summary
        print(f"[summary] 使用自动提取的摘要")

    # 2. 封面图标
    cover_icon = prompt_cover_icon(config, icon_input)
    if cover_icon:
        print(f"[cover] 封面图标: {cover_icon}")

    return {
        "html_code": html_code,
        "summary": summary,
        "cover_icon": cover_icon,
    }


# ==================== 主流程 ====================

def main():
    if len(sys.argv) < 3:
        print("用法: python wechat_publisher.py <HTML文件路径> <文章标题>")
        print("可选参数:")
        print("  --summary <摘要>          自定义摘要")
        print("  --icon <图标/表情>         封面图标或表情")
        print("  --interactive              交互式选择（默认行为）")
        print("")
        print("示例:")
        print('  python wechat_publisher.py article.html "周报202623期"')
        print('  python wechat_publisher.py article.html "周报" --summary "本周亮点" --icon "🎉"')
        sys.exit(1)

    html_file = sys.argv[1]
    title = sys.argv[2]

    # 解析可选参数
    extra_args = sys.argv[3:]
    summary_input = None
    icon_input = None
    for i, arg in enumerate(extra_args):
        if arg == "--summary" and i + 1 < len(extra_args):
            summary_input = extra_args[i + 1]
        elif arg == "--icon" and i + 1 < len(extra_args):
            icon_input = extra_args[i + 1]

    # 读取配置
    config = find_config()
    if not config:
        print("[ERROR] 未找到 .env 配置文件")
        print("请先在技能目录或当前目录创建 .env 文件")
        print("参考配置:")
        print("  WECHAT_APPID=wx1d0fdb7c313d9235")
        print("  WECHAT_APPSECRET=你的appsecret")
        print("  WECHAT_AUTHOR=饭哥")
        sys.exit(1)

    appid = config.get("WECHAT_APPID") or config.get("appid")
    appsecret = config.get("WECHAT_APPSECRET") or config.get("appsecret")
    author = config.get("WECHAT_AUTHOR") or config.get("author") or DEFAULT_AUTHOR
    # 微信 author 字段限制 4 字节 = 2 个中文字符
    if len(author.encode("utf-8")) > 6:
        author = author[:2]
        print(f"[author] 作者已截断至 2 字: {author}")

    print(f"[author] 作者: {author}")

    # 截断标题（微信标题限制 64 字节 = 约 21 中文字）
    title_max_bytes = 64
    if len(title.encode("utf-8")) > title_max_bytes:
        title = truncate_for_wechat(title, title_max_bytes)
        print(f"[title] 标题已截断: {title}")

    # 读取 HTML
    if not os.path.exists(html_file):
        print(f"[ERROR] 找不到 HTML 文件: {html_file}")
        sys.exit(1)
    with open(html_file, "r", encoding="utf-8") as f:
        content_code = f.read()

    # 获取 token
    access_token = get_access_token(appid, appsecret)

    # 上传图片到微信服务器（替换所有本地图片 URL）
    print("[upload] 正在上传文章图片到微信服务器...")
    all_imgs = re.findall(r'src="([^"]+)"', content_code)
    replaced_count = 0
    for img_url in all_imgs:
        if img_url.startswith("http"):
            continue
        img_local = os.path.join(os.getcwd(), img_url)
        if os.path.exists(img_local):
            remote_url = upload_news_image(access_token, img_local)
            if remote_url:
                content_code = content_code.replace(
                    f'src="{img_url}"', f'src="{remote_url}"', 1
                )
                replaced_count += 1
    print(f"[upload] 已上传并替换 {replaced_count} 张图片")

    # 封面图处理
    thumb_media_id = None
    img_match = re.search(r'src="([^"]+)"', content_code)
    if img_match:
        thumb_local = img_match.group(1)
        if not thumb_local.startswith("http"):
            thumb_local = os.path.join(os.getcwd(), thumb_local)
        if os.path.exists(thumb_local):
            print(f"[upload] 正在上传缩略图: {thumb_local}")
            thumb_media_id = upload_thumb(access_token, thumb_local)
            if not thumb_media_id:
                print("[WARN] 缩略图上传失败")

    # 摘要配置
    summary = summary_input if summary_input else extract_summary_from_html(content_code)
    if len(summary.encode("utf-8")) > SUMMARY_MAX_BYTES * 3:
        summary = truncate_for_wechat(summary, SUMMARY_MAX_BYTES * 3)

    print()
    print("=" * 50)
    print("📋 发布预览")
    print("=" * 50)
    print(f"  标题: {title}")
    print(f"  摘要: {summary}")
    print(f"  作者: {author}")
    print(f"  图片: {replaced_count} 张已上传")
    if thumb_media_id:
        print(f"  封面: 已上传缩略图")
    else:
        print(f"  封面: 无（HTML 中未找到图片）")
    print()
    print("确认发布？回复 YES 继续（脚本自动确认）")
    print()

    # 创建草稿
    print("[draft] 正在创建草稿...")
    media_id = create_draft(access_token, title, content_code, author, thumb_media_id or "")

    print()
    print("=" * 50)
    print("✅ 发布完成！")
    print("=" * 50)
    print(f"   标题: {title}")
    print(f"   摘要: {summary}")
    print(f"   草稿 media_id: {media_id}")
    print("   可在微信公众号后台查看草稿")


if __name__ == "__main__":
    main()
