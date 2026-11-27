# AI Agent 实战教程

面向零基础与跨行业从业者的 AI Agent 实战课程仓库：从终端工具搭建、大模型计价原理、Vibe Coding 基本功，到 Loop Engineering 与自动化工作流落地。

本仓库包含：

- 基于 **MkDocs Material** 构建的完整课程讲义与实战作业
- 第二课终端幻灯片（适配 [slidet](https://github.com/Xpectuer/slidet)）与第三课交互演示（`watt-governor.html`、`crawler-mini` 等）
- 教学配图动画脚本（`scripts/gifs/`）与可视化脚本（`*_viz.py`）
- 课程编写与演示文稿生成 Skills（`.agents/skills/`）及工程经验沉淀（`docs/lessons/`、`docs/rules/`）

---

## 课程目录

| 周次 | 主题 | 文档 | 录播 | 配套作业 / 资料 |
| --- | --- | --- | --- | --- |
| 第 0 周 | 环境搭建（主推 Oh My Pi / 备选 Claude Code） | [安装总览](docs/coursewares/week0/setup.md) | - | [预算建议](docs/coursewares/week0/agent-token-budget.md) |
| 第 1 周 | AI Agent 实战导论 | [课程讲义](docs/coursewares/week1/course.md) | [第一课](https://www.bilibili.com/video/BV1yCoPBZEgw/) | [作业一 · 计价 Skill](docs/coursewares/week1/assignment1.md) · [作业讲解](https://www.bilibili.com/video/BV1MY536nEdo/) |
| 第 2 周 | Vibe Coding 基本功 | [课程讲义](docs/coursewares/week2/course.md) | [第二课](https://www.bilibili.com/video/BV1p2536rECB/) | [作业二 · 个人 LLM Wiki](docs/coursewares/week2/assignment2.md) · [Slides](docs/coursewares/week2/slides/) |
| 第 3 周 | Loop Engineering | [课程讲义](docs/coursewares/week3/course.md) | - | [作业三 · Hooks 与 Skill](docs/coursewares/week3/assignment3.md) · [配套工程示例](docs/coursewares/week3/supplementary/) |
| 客座一 | AI 播客流程自动化 | - | [录播](https://www.bilibili.com/video/BV1gQ7k6JE1S/) | - |
| 客座二 | 在知识工作里运用 Agent | [课程讲义](docs/coursewares/agent-knowledge-work/course.md) | [录播](https://www.bilibili.com/video/BV1bWTj6jEhj/) | - |

---

## 快速开始（本地预览课件站）

### 1. 使用 Python + MkDocs

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

mkdocs serve
```

浏览器打开 <http://127.0.0.1:8000> 即可预览完整课件站。

执行严格构建检查：

```bash
mkdocs build --strict
```

### 2. 使用 Docker

```bash
docker build -t vibe-coding-course .
docker run --rm -p 8080:80 vibe-coding-course
```

随后访问 <http://127.0.0.1:8080>。

---

## 仓库结构

```text
.
├── docs/
│   ├── coursewares/              # MkDocs 站点源码（docs_dir）
│   │   ├── index.md              # 站点首页与课程索引
│   │   ├── llms.txt              # Agent 检索索引（llms.txt 标准）
│   │   ├── week0/                # 环境搭建与预算指南
│   │   ├── week1/                # 第 1 周讲义、配图与作业一
│   │   ├── week2/                # 第 2 周讲义、作业二与终端 slides
│   │   ├── week3/                # 第 3 周讲义、交互模拟与 supplementary 示例
│   │   └── agent-knowledge-work/ # 客座课程整理
│   ├── gifs/                     # 独立动画 GIF 与概念图
│   ├── lessons/                  # 课件制作与排障经验沉淀
│   └── rules/                    # 仓库规范（图片格式、slides 纯 Markdown 等）
├── scripts/
│   ├── gifs/                     # 教学 GIF 动画生成脚本（依赖 slack-gif-creator）
│   ├── compress_images.py        # 课程图片质量优先压缩与 WebP 转换脚本
│   ├── check-slides-md-only.sh   # 校验 slides/ 目录仅包含 Markdown/引用图片
│   ├── convert_video_to_gif.py   # 视频转 GIF 工具
│   └── convert_video_optimized.py
├── .agents/skills/               # 课程创作与排版的 Agent Skills（.claude/skills 软链同步）
├── btc/                          # 第 2 周课堂 Demo：BTC 实时价格监控单页应用
├── examples/                     # 第 1 周课堂 Demo：Prompt 粒度对比网页示例
├── llm_text_to_vector_viz.py     # 文本转向量 & 3D 语义空间可视化脚本
├── text_to_token_viz.py          # Subword 分词机制可视化脚本
├── mkdocs.yml                    # MkDocs Material 配置
├── Dockerfile                    # 多阶段构建静态站点镜像
└── requirements.txt              # Python 依赖
```

---

## 配套脚本说明

### 可视化与 GIF 动画脚本

- 运行静态原理图脚本：

  ```bash
  python3 llm_text_to_vector_viz.py
  python3 text_to_token_viz.py
  ```

- 运行 GIF 生成脚本前，需先安装 `slack-gif-creator` Skill（或通过环境变量指定路径）：

  ```bash
  npx skills add https://github.com/anthropics/skills --skill slack-gif-creator
  # 或者指定本地路径：
  export SLACK_GIF_CREATOR_PATH=/path/to/slack-gif-creator

  python3 scripts/gifs/gif1_token.py
  ```

### 图片压缩与 Slide 校验

```bash
# 将超过阈值的图片无损/高质量转为 WebP 并自动更新 Markdown 引用
python3 scripts/compress_images.py --threshold 200 --directory docs/coursewares

# 检查 slides/ 目录规范
bash scripts/check-slides-md-only.sh
```

### 第 3 周爬虫示例测试

```bash
pip install -r docs/coursewares/week3/supplementary/crawler-mini/requirements.txt
python3 -m unittest discover -s docs/coursewares/week3/supplementary/crawler-mini -p "test_*.py" -v
```

---

## 参与交流与贡献

- 学习提问、作业成果展示与踩坑经验分享：欢迎在 **GitHub Discussions** 或 **Issues** 中交流
- 错别字修正、链接修复、案例补充：欢迎提交 **Pull Request**（提交前请运行 `bash scripts/check-slides-md-only.sh` 与 `mkdocs build --strict`）

---

## 开源协议

本项目采用双协议授权（详见 [LICENSE](LICENSE)）：

- **代码与脚本**（`scripts/`、`*_viz.py`、`btc/`、`examples/`、`crawler-mini/`、部署与前端脚本等）：基于 **[MIT License](https://opensource.org/licenses/MIT)** 开源
- **课件文档与视觉素材**（`docs/`、`.agents/skills/` 中的讲义、幻灯片、图片与 GIF 等）：基于 **[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)**（知识共享署名—非商业性使用—相同方式共享 4.0 国际许可协议）发布

Copyright © 2026 VibeCodingSHTD
