# AI 行业信息爬虫（mini 版）

> 面向教学的模块化多源爬虫简化示例，聚焦 AI 行业信源抓取。
> 仅用于教学演示，展示模块化爬虫的设计思路。

## 架构设计

```
crawler-mini/
├── README.md              # 本文件
├── sources.json           # 信源配置（脱敏后的小红书 AI 话题 + 公开 AI 媒体 RSS）
├── parser.py              # 模块化爬虫核心：基类 + 每信源一个子类
├── domain_validator.py    # 域名白名单验证
├── test_parser.py         # parser 单元测试
└── test_domain_validator.py  # domain validator 单元测试
```

### 设计原则

1. **模块化 Parser**：一个抽象基类 `BaseParser`，每个信源类型（小红书、RSS）继承实现各自子类。
2. **多源并行**：使用 `concurrent.futures` 线程池并行抓取各信源，提高效率。
3. **Cache Fallback**：请求失败时自动降级到本地缓存，避免重复请求浪费。
4. **Domain Validation**：白名单机制，非白名单域名的内容自动过滤，防止爬偏。

### 数据流

```
sources.json ──► ParserManager ──► 并行调度 ──► 各 Parser 子类
                     │                              │
                     │                     ┌────────┴────────┐
                     │                     │  HTTP 请求        │
                     │                     │  ↓ 失败           │
                     │                     │  Cache Fallback   │
                     │                     └────────┬────────┘
                     │                              │
                     ▼                              ▼
              DomainValidator             原始内容 + 元数据
                     │
                     ▼
               过滤后结果（仅保留白名单域名内容）
```

## 信源说明

| 信源 | 类型 | 说明 |
|------|------|------|
| 小红书 AI 话题 | `xiaohongshu` | 小红书平台 AI 相关话题的公开内容 |
| MIT Technology Review | `rss` | https://www.technologyreview.com |
| ArXiv AI 论文 | `rss` | https://arxiv.org (cs.AI, cs.CL) |
| Hugging Face Blog | `rss` | https://huggingface.co/blog |
| OpenAI Blog | `rss` | https://openai.com/blog |
| Google AI Blog | `rss` | https://blog.research.google |

> 注：小红书信源为脱敏后的模拟端点，实际教学中通过 browser-use 动态爬取。

## 运行方法

### 环境要求

- Python >= 3.9
- 依赖：`requests`, `feedparser`（见 `requirements.txt` 或直接 pip install）

### 安装依赖

```bash
# 推荐方式：使用 requirements.txt 安装
pip install -r requirements.txt

# 或直接安装
pip install requests feedparser
```

### 运行爬虫

```bash
# 抓取所有配置的信源
python3 parser.py

# 仅抓取指定信源
python3 parser.py --source "MIT Technology Review"

# 忽略缓存（强制重新请求）
python3 parser.py --no-cache
```

### 运行测试

```bash
# 运行所有测试
python3 -m pytest test_parser.py test_domain_validator.py -v

# 或单独运行
python3 -m unittest test_parser.py
python3 -m unittest test_domain_validator.py
```

## 核心设计决策

### 为什么要模块化 Parser？

不同信源的 HTML 结构、API 返回格式不同。用基类定义通用接口（`fetch`、`parse`、`normalize`），子类只需实现信源特有的解析逻辑。新增信源只需新增一个子类，不修改已有代码。

### 为什么要 Cache Fallback？

网络不稳定或信源限流是常态。请求失败时，fallback 到上次成功爬取的本地缓存，确保下游流程（信息整合、对抗验证）有数据可用，避免全链路中断。

### 为什么要 Domain Validation？

爬虫在抓取过程中可能被重定向到非预期的域名（广告页、登录页等）。白名单机制在每个 URL 入库前做域名校验，确保内容来自预期信源，防止脏数据污染下游分析。
