# LLM 提供商配置

## 支持的 LLM 提供商

### OpenRouter
- **类型**: openai (兼容接口)
- **模型**: deepseek-chat-v3-0324:free, qwen3-coder-480b-a35b:free, gpt-oss-120b:free
- **API**: https://openrouter.ai/api/v1
- **特点**: 免费额度大, 多模型选择, 多 key 轮询

### DeepSeek
- **类型**: deepseek
- **模型**: deepseek-chat, deepseek-reasoner, deepseek-r1
- **API**: https://api.deepseek.com
- **特点**: 国产强模型, 推理能力强

### Grok (xAI)
- **类型**: grok
- **模型**: grok-3, grok-4, grok-4.1, grok-4.2
- **API**: https://api.x.ai/v1
- **特点**: 实时网络接入, 幽默风格

### Qwen (通义千问)
- **类型**: openai
- **模型**: qwen-plus
- **API**: https://dashscope.aliyuncs.com/compatible-mode/v1
- **特点**: 阿里达摩院, 中文能力强

### Gemini
- **类型**: gemini
- **模型**: gemini-2.5-flash, gemini-3-pro-preview, gemini-3.0-flash
- **API**: https://generativelanguage.googleapis.com/v1beta/openai/
- **特点**: Google, 多模态强

### Ollama (本地)
- **类型**: ollama
- **模型**: llama3, deepseek-r1:14b, deepseek-r1:7b
- **API**: http://localhost:11434
- **特点**: 完全本地, 隐私安全

### Claude (Anthropic)
- **类型**: claude
- **模型**: claude-4-sonnet
- **API**: https://api.anthropic.com/v1
- **特点**: 高质量推理, 长上下文

### 其他提供商
- **Cohere**: command-r-plus (API: https://api.cohere.ai/v1)
- **Mistral**: mistral-large-latest (API: https://api.mistral.ai/v1)
- **SiliconFlow**: DeepSeek-V3, QwQ-32B, Qwen3-32B
- **Kimi**: kimi-k2.5
- **GLM**: glm-4.7, glm-4.5-flash
- **MiniMax**: MiniMax-M2.5, MiniMax-M2.5-highspeed

## 多 Key 配置

支持多 API key 轮询, 充分利用免费额度:

```yaml
api:
  OpenRouter:
    api_key: [key1, key2, key3]  # 多 key 列表
    key_index: 0                   # 当前使用的 key 索引
    model_index: 0                 # 当前使用的模型索引
    model: [model1, model2]        # 多模型列表
```

## 安全配置

```toml
[security]
execution_timeout = 60        # 执行超时(秒)
memory_limit_mb = 512         # 内存限制
file_descriptor_limit = 64     # 文件描述符限制
max_processes = 10             # 最大进程数

[security.network.domain_filtering]
enabled = true
whitelist = [
  "api.openai.com",
  "api.deepseek.com",
  "openrouter.ai",
  "baidu.com",
  "bing.com",
  "so.com",
  "sogou.com",
  "api.x.ai",
  "dashscope.aliyuncs.com",
  "generativelanguage.googleapis.com",
]
```
