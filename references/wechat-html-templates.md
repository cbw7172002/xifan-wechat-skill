# 微信 HTML 模板参考

## 微信公众号 HTML 模板设计规范

### 基本结构

```html
<section style="max-width:750px;margin:0 auto;padding:20px 10px;">
  <section style="display:flex;align-items:center;justify-content:center;padding:20px 0;">
    <section style="width:60%;height:2px;background:linear-gradient(90deg,transparent,#3a7bd5,transparent);"></section>
  </section>
  <!-- 内容区域 -->
  <p style="font-size:15px;line-height:1.8;color:#333;">正文内容</p>
</section>
```

### 排版规范

1. **容器**: `max-width: 750px`, 使用 `section` 标签（非 `div`）
2. **字体**: 正文 15-16px, 行高 1.6-1.8
3. **颜色**: 最多3色系, 主色 #3a7bd5, 辅助色 #00b09b
4. **卡片**: `border-radius: 12px`, 阴影 `0 4px 16px rgba(0,0,0,0.06)`
5. **图片**: 圆角 8px, 阴影, 宽度 100%
6. **禁止**: 无 `<header>`, 无 `<footer>`, 无 `<style>` 标签
7. **内联样式**: 所有样式写在 `style` 属性中
8. **禁止**: 不可使用 `position: absolute`

### 卡片样式

```html
<card-block>
  <section style="background:#fff;border-radius:12px;box-shadow:0 4px 16px rgba(0,0,0,0.06);padding:24px;margin:16px 0;">
    <p style="font-size:16px;font-weight:bold;color:#333;margin:0 0 12px 0;">卡片标题</p>
    <p style="font-size:15px;line-height:1.8;color:#333;">卡片内容</p>
  </section>
</card-block>
```

### 标题层级

```html
<p style="font-size:20px;font-weight:bold;color:#333;padding:16px 0 8px 0;border-left:4px solid #3a7bd5;padding-left:12px;">一级标题</p>
<p style="font-size:18px;font-weight:bold;color:#333;padding:12px 0 6px 0;">二级标题</p>
<p style="font-size:16px;font-weight:bold;color:#3a7bd5;">三级标题</p>
```

### 列表样式

```html
<ul style="list-style:none;padding:0;margin:8px 0;">
  <li style="padding:6px 0 6px 20px;position:relative;color:#333;font-size:15px;line-height:1.8;">
    <span style="position:absolute;left:0;color:#3a7bd5;">●</span>
    列表项内容
  </li>
</ul>
```

### 引用块

```html
<blockquote style="margin:16px 0;padding:12px 16px;background:#f7f9fc;border-left:3px solid #3a7bd5;border-radius:4px;">
  <p style="font-size:14px;color:#666;line-height:1.8;margin:0;">引用文字内容</p>
</blockquote>
```
