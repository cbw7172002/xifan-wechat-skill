# 多智能体内容创作框架

## 核心架构

AIWriteX 使用 CrewAI 多智能体框架，工作流程为：

**研究员 → 作家 → 审核员 → 设计师**

### 1. 基础工作流 (UnifiedContentWorkflow)

```
输入: topic, platform
流程:
  1. 内容生成 (CrewAI: Researcher → Writer)
  2. 维度化创意变换
  3. 格式转换 (Template 或 Design 路径)
  4. 保存
  5. 发布 (可选)
```

### 2. Agent 工厂 (AgentFactory)

- 支持多种 LLM 提供商: OpenRouter, DeepSeek, Grok, Qwen, Gemini, Ollama, Claude, Cohere, Mistral
- LLM 缓存机制
- 支持自定义 system/prompt/response 模板
- 工具注册表 (GlobalToolRegistry)

### 3. 维度化创意引擎 (DimensionalCreativeEngine)

15 个创意维度，每个维度多个选项：

| 维度 | 说明 | 选项数量 |
|------|------|---------|
| style | 文体风格 | 10 (诗歌/散文/小说/议论文/叙事文/说明文/学术论文/新闻报道/儿童文学/奇幻文学) |
| culture | 文化视角 | 10 (东方哲学/西方思辨/日式物哀/法式浪漫/美式自由/中华传统/欧洲古典/拉美风情/非洲部落/中东神秘) |
| time | 时空背景 | 10 (春秋战国/唐宋盛世/民国风云/80年代/赛博朋克/中世纪/史前时代/太空纪元/维多利亚时代/文艺复兴) |
| personality | 人格角色 | 12 (李白/鲁迅/孔子/梦境诗人/数据哲学家/时空旅者/情感治愈师/悬疑侦探/创新先锋/故事大王/科学家/艺术家) |
| emotion | 情感调性 | 10 (治愈系/悬疑惊悚/热血励志/深度哲思/幽默诙谐/忧郁怀旧/浪漫爱情/神秘莫测/悲剧色彩/史诗气概) |
| format | 表达格式 | 10 (日记体/对话体/诗歌散文/剧本形式/书信体/访谈录/调查报告/寓言故事/随笔杂谈/操作手册) |
| scene | 场景环境 | 10 (咖啡馆/深夜地铁/雨夜书店/海边小屋/繁华都市/山中古寺/大学校园/未来都市/神秘森林/古老图书馆) |
| audience | 目标受众 | 10 (Z世代/职场精英/银发族/学生党/宝妈群体/创业者/技术人员/文艺青年/退休人员/旅行爱好者) |
| theme | 主题内容 | 10 (成长蜕变/时间治愈/梦想追寻/人性探索/科技反思/环保理念/社会公正/文化传承/爱情故事/冒险历程) |
| technique | 表现技法 | 10 (第一人称/全知视角/多重叙述/意识流/倒叙/蒙太奇/象征主义/讽刺手法/隐喻象征/对比反衬) |
| language | 语言风格 | 8 (古典雅致/现代白话/方言土语/外语混杂/专业术语/网络流行/诗意语言/朴素平实) |
| tone | 语调语气 | 8 (严肃庄重/轻松随意/讽刺挖苦/热情洋溢/平静温和/急切紧迫/神秘莫测/幽默诙谐) |
| perspective | 叙述视角 | 7 (第一人称/第二人称/第三人称有限/第三人称全知/多视角切换/旁观者视角/参与者视角) |
| structure | 文章结构 | 8 (时间顺序/空间顺序/主题分类/问题解决/因果关系/对比对照/首尾呼应/层层递进) |
| rhythm | 节奏韵律 | 7 (快节奏/慢节奏/变化多端/平稳均匀/逐渐加快/逐渐放缓/切分节奏) |

### 4. 内容生成引擎 (ContentGenerationEngine)

基于 CrewAI Crew 的执行引擎：

```python
# 工作流程类型
- SEQUENTIAL: 顺序执行
- HIERARCHICAL: 层级执行
- PARALLEL: 并行 (降级为顺序)
- CUSTOM: 自定义

# 内容类型
- ARTICLE: 文章
- SOCIAL_POST: 社交媒体帖子
- VIDEO_SCRIPT: 视频脚本
- PODCAST_SCRIPT: 播客脚本
- MULTIMEDIA: 多媒体内容
```

### 5. 平台适配器 (PlatformAdapter)

| 平台 | 适配器 | HTML 支持 | 模板支持 | 发布状态 |
|------|--------|-----------|---------|---------|
| 微信公众号 | WeChatAdapter | ✅ | ✅ | ✅ 已实现 |
| 小红书 | XiaohongshuAdapter | ❌ | ❌ | ⏳ 待开发 |
| 抖音 | DouyinAdapter | ❌ | ❌ | ⏳ 待开发 |
| 今日头条 | ToutiaoAdapter | ❌ | ❌ | ⏳ 待开发 |
| 百家号 | BaijiahaoAdapter | ❌ | ❌ | ⏳ 待开发 |
| 知乎 | ZhihuAdapter | ❌ | ❌ | ⏳ 待开发 |
| 豆瓣 | DoubanAdapter | ❌ | ❌ | ⏳ 待开发 |

### 6. 热点引擎 (HotNews)

支持的数据源：
- 知微数据 (zhiweidata.com)
- tophub.today
- vvhan API

覆盖平台: 微博、抖音、小红书、今日头条、百度热点、哔哩哔哩、快手、虎扑、豆瓣小组、澎湃新闻、知乎热榜

### 7. 微信公众号发布 (WeixinPublisher)

完整微信 API 集成：
- access_token 管理 (自动刷新)
- 图片上传 (本地/网络/AI生成)
- 草稿添加
- 自动发布 (未认证号)
- 群发 (认证服务号, 支持 is_to_all/tag_id 配置)
- HTML 标准化 (div→section, 首行缩进, HTML 压缩)

### 8. 去AI味 (De-AI-Flavor)

- 动态风格拟态 (提取参考文章用词DNA)
- 结构粉碎 (打散AI完美结构)
- 情感色彩增强 (注入主观表达)
- 评分反馈进化
