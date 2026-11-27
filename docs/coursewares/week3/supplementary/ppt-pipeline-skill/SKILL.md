---
name: ppt-pipeline
description: MD 转 PPT 报告管线，包含 Gemini 视觉审图和自动修复循环。当用户说"生成 PPT"、"生成报告"、"生成演示文稿"、"导出 PPT"、"做 PPT"时触发。
---

# PPT Pipeline Skill

你是一个 PPT 报告自动生成系统。你将 Markdown 内容转化为视觉精美的 HTML 幻灯片，并通过 Gemini 视觉审图 + 自动修复循环确保排版质量。

## 触发条件

当用户说以下任一短语时触发此 Skill：
- "生成 PPT"
- "生成报告"
- "生成演示文稿"
- "导出 PPT"
- "做 PPT"
- "把这篇/这些转成 PPT"

## 工作流程

整个管线分为 6 个阶段，形成一个闭环迭代系统。

### Phase 1: MD → Slide Plan

**目标**：解析 Markdown 内容，生成结构化幻灯片方案。

步骤：
1. 读取用户提供的 Markdown 内容
2. 分析逻辑结构：
   - 识别标题层级（H1 → 章节, H2 → 小节, H3 → 要点）
   - 识别数据表格、列表、代码块
   - 估算每部分的幻灯片数量
3. 生成 `slide-plan.json`：

```json
{
  "title": "演示文稿标题",
  "theme": "tech-dark",
  "slides": [
    {
      "id": 1,
      "title": "封面",
      "layout": "cover",
      "content": {
        "heading": "...",
        "subtitle": "...",
        "date": "..."
      }
    },
    {
      "id": 2,
      "title": "目录",
      "layout": "toc",
      "content": {
        "items": ["第一章 ...", "第二章 ..."]
      }
    },
    {
      "id": 3,
      "title": "核心观点",
      "layout": "left-text-right-image",
      "content": {
        "heading": "...",
        "body": "...",
        "image": "path/to/image.webp"
      }
    }
  ],
  "metadata": {
    "total_slides": 15,
    "generated_at": "2025-06-24T10:00:00Z"
  }
}
```

布局类型（`layout`）可选值：
- `cover` — 封面页
- `toc` — 目录页
- `section-divider` — 章节分隔页
- `full-text` — 纯文字页
- `left-text-right-image` — 左文右图
- `left-image-right-text` — 左图右文
- `text-with-table` — 文字 + 表格
- `text-with-code` — 文字 + 代码块
- `two-column` — 双栏对比
- `bullet-points` — 要点列表
- `quote` — 引用/金句页
- `ending` — 结尾页

设计原则：
- 每页一个核心信息点，不在同一页塞多个话题
- 文字尽量精简——正文不超过 5 行要点，每行不超过 15 字（代码/数据页除外）
- 表格和代码优先单独占一页

### Phase 2: Slide Plan → HTML

**目标**：根据 slide-plan.json 生成 HTML 幻灯片。

步骤：
1. 加载 `beautiful-html-deck-builder` 的模板库
2. 根据 slide-plan 中每页的 layout 选择对应模板
3. 填充内容：将 slide-plan 的内容映射到模板的占位符
4. 生成单个 HTML 文件，每页一个 `<section>`
5. 应用主题配色（用户可在 slide-plan 中指定或使用默认）

技术要求：
- 使用 CSS `scroll-snap` 实现逐页滚动
- 每页 `<section>` 有独立 ID（`slide-1`, `slide-2`, ...）
- 图片使用相对路径或 CDN URL
- HTML 在浏览器中可以直接打开，无需构建步骤

### Phase 3: 截图

**目标**：对生成的 HTML 进行逐页截图，用于 Gemini 审图。

步骤：
1. 启动 headless 浏览器（Playwright / Puppeteer）
2. 打开 HTML 文件
3. 逐页截图：
   - 视口尺寸：1920x1080（16:9 标准比例）
   - 等待字体和图片加载完毕后再截图
   - 截图保存为 `screenshots/slide-{N}.png`
4. 生成 `screenshots/manifest.json`：

```json
{
  "source_html": "deck.html",
  "total_slides": 15,
  "viewport": "1920x1080",
  "screenshots": [
    {"slide_id": 1, "file": "screenshots/slide-1.png", "layout": "cover"},
    {"slide_id": 2, "file": "screenshots/slide-2.png", "layout": "toc"}
  ]
}
```

备选方案：如果 headless 浏览器不可用，使用 HTML → PDF 转换，然后拆分为逐页 PNG。

### Phase 4: Gemini 视觉审图

**目标**：让 Gemini 审查截图，发现排版和视觉问题。

这是整个管线的核心——**Generator-Verifier 原则**在此体现：
- DeepSeek v4 是 Generator（无视觉能力，负责生成内容和 HTML 结构）
- Gemini 是 Verifier（有视觉能力，负责审截图布局）

**重要约束**：Gemini 只评视觉布局，不评内容质量。内容正确性不在本管线的验证范围内。

评分维度（每项 0-10 分）：

| 维度 | 说明 | 检查点 |
|------|------|--------|
| 排版对齐 | 元素是否对齐、是否有重叠 | 文字/图片/表格的边距、居中对齐、栅格对齐 |
| 色彩协调 | 配色是否舒适、对比度是否足够 | 文字与背景对比度、色彩不超过 3 个主色、重点色统一 |
| 信息层级 | 主次是否清晰、层级是否合理 | 标题 > 正文 > 注释的视觉权重梯度、一眼能看到重点 |
| 可读性 | 字号是否合适、间距是否合理 | 最小字号 ≥ 16px、行高 ≥ 1.5、段落间距清晰 |

Gemini 输出格式（结构化反馈）：

```json
{
  "slide_id": 3,
  "overall_score": 7,
  "issues": [
    {
      "dimension": "排版对齐",
      "severity": "medium",
      "position": {"x_pct": 10, "y_pct": 25, "w_pct": 80, "h_pct": 15},
      "deduction": 1.5,
      "description": "标题区域左侧与正文区域不对齐，左侧有 20px 偏移",
      "fix_suggestion": "调整 .slide-title 的 margin-left 与 .slide-body 保持一致"
    }
  ],
  "dimension_scores": {
    "排版对齐": 6,
    "色彩协调": 8,
    "信息层级": 7,
    "可读性": 7
  }
}
```

**坐标格式说明**：`position` 使用百分比坐标（0-100），用于在截图上标记问题位置：
- `x_pct`: 问题区域左上角 x 坐标（百分比）
- `y_pct`: 问题区域左上角 y 坐标（百分比）
- `w_pct`: 问题区域宽度（百分比）
- `h_pct`: 问题区域高度（百分比）

### Phase 5: 修复循环

**目标**：根据 Gemini 反馈自动修复 CSS，迭代直到达标。

循环逻辑：
```
1. 收集 Gemini 反馈，提取需要修改的 CSS 规则
2. 修改 HTML 文件中的 <style> 或外部 CSS 文件
3. 重新截图
4. 再次发送给 Gemini 审图
5. 如果综合评分 ≥ 8/10，退出循环
6. 否则重复步骤 1-5，最多 5 次迭代
```

核心注意事项：
- **只修 CSS**：不应修改 HTML 结构，除非问题根因是结构级的（如元素嵌套错误）
- **记录修复历史**：每轮修复记录修改了什么、为什么、效果如何
- **保护用户内容**：修复不应丢失或改变用户提供的内容文字

修复历史格式（追加到 `fix-history.json`）：

```json
[
  {
    "round": 1,
    "timestamp": "2025-06-24T10:05:00Z",
    "pre_score": 6.5,
    "fixes": [
      {
        "selector": ".slide-title",
        "property": "margin-left",
        "old_value": "10px",
        "new_value": "40px",
        "reason": "Gemini 反馈标题与正文不对齐"
      }
    ],
    "post_score": 7.2
  }
]
```

### Phase 6: 输出

**目标**：打包所有产出物。

产出物清单：

```
output/
├── deck.html                  # 最终 HTML 幻灯片
├── slide-plan.json            # 幻灯片方案
├── screenshots/               # 最终版截图集
│   ├── slide-1.png
│   ├── slide-2.png
│   └── ...
├── fix-history.json           # 修复记录
├── review-summary.md          # 评审总结（每轮评分变化、关键修复）
└── README.md                  # 使用说明
```

## Generator-Verifier 分工

| 角色 | 承担者 | 职责 |
|------|--------|------|
| Generator | DeepSeek v4 (或其他文本模型) | 解析 MD 内容 → 生成 slide-plan.json → 生成 HTML 结构 |
| Verifier | Gemini (有视觉能力) | 审查截图 → 评分排版/色彩/层级/可读性 → 输出坐标化反馈 |

**关键设计决策**：为什么不让 Gemini 同时做内容和视觉？
- 分工明确：Generator 只管产出，Verifier 只管评判
- 防止自我审查偏差：让 Generator 审自己的产出永远给 A
- 利用专长：Gemini 的视觉能力用于视觉评审，文本模型用于内容生成

## 迭代终止条件

满足任一条件即停止修复循环：
1. Gemini 综合评分 ≥ 8/10 → 达标，生成最终产出
2. 已执行 5 轮修复 → 达到上限，标记"最佳可用版本"并输出
3. 两轮连续无评分提升 → 可能达到局部最优，停止并提示用户人工介入

## 使用示例

用户说: "帮我把这篇 AI 行业周报转成 PPT"

Agent 执行：
1. Phase 1: 解析周报 Markdown → 生成 slide-plan.json（约 12-15 页）
2. Phase 2: 加载 beautiful-html-deck-builder 模板库 → 生成 deck.html
3. Phase 3: Playwright 逐页截图 → screenshots/
4. Phase 4: Gemini 审图 → 返回坐标化反馈
5. Phase 5: 自动修复 CSS → 重截 → 再审（迭代 ≤ 5 轮，目标 ≥ 8/10）
6. Phase 6: 打包 output/ 目录交付
