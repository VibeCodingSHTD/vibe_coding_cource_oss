---
title: "beautiful-html-deck-builder — 可移植 Skill Prompt"
description: >
  这份文档是对 beautiful-html-deck-builder 技能的完整设计描述。
  它的目的是让任何 AI 编码助手（Claude Code、Cursor、Windsurf 等）在读取此文档后，
  能够完全复现该技能的全部行为和交互体验，无需参考原始代码。
  这是 vibe coding 时代的真正 portability：一份 prompt 即一个完整的 skill。
type: skill-prompt
created: 2026-05-25
---

# beautiful-html-deck-builder

## 一句话定义

一个 AI 驱动的 HTML 幻灯片生成器。用户描述内容和风格意图，AI 从一个 34 套设计模板的库中匹配合适的模板，克隆模板并替换内容，生成完整的 HTML 课件/演示文稿。

---

## Part 1: 设计哲学

### 1.1 这个技能解决什么问题

用户想要一份漂亮的 HTML 幻灯片，但：
- 不想从零设计排版和配色
- 不知道什么样的视觉风格适合自己的内容
- 需要 AI 帮助匹配"感觉对了"的模板
- 最终产物是一个可打开的 `.html` 文件，无需任何软件即可播放

### 1.2 核心设计原则

1. **Taste-first, not rule-first.** 模板匹配以用户的主观感受为准，不是机械的行业映射。一个"自信的社论风"模板可以承载科技演讲，一个"温暖的粉彩"模板可以承载财务回顾——只要用户有意打破常规。

2. **Template as closed design system.** 每个模板是一个封闭的视觉系统。你可以扩展它（新增一个 slide layout），但不能混搭两个模板的元素。不能换字体，不能改配色。

3. **Preview before commit.** 在生成完整 deck 之前，用户必须看到候选模板的封面预览。标题页是最快让用户感受"这个模板适不适合"的方式。

4. **Chinese-first, but template-agnostic.** 主要受众为中文用户，但模板本身是英文设计的。处理中文内容时，字体和行高需要适配，但模板的设计系统不改变。

5. **No external dependencies for the user.** 用户只需要一个浏览器。所有服务端的复杂性由 AI agent 处理。

---

## Part 2: 静态资源

### 2.1 模板库（34 套 HTML 模板）

每个模板是一个目录，位于 `templates/<slug>/`，包含：

| 文件 | 用途 |
|------|------|
| `template.html` | 完整的模板 HTML，包含 8-22 页 demo slide、所有 CSS 和 JS |
| `template.json` | 元数据（slug、name、mood、tone 等，与 index.json 中的条目一致） |
| `deck-stage.js` | 导航运行时（键盘翻页、滚轮吸附、进度条等） |
| `design.md` | 设计系统文档（颜色、字体、布局规则、装饰元素说明） |

template.html 的结构特征：
- 所有样式内联在 `<style>` 标签中，使用 CSS 自定义属性（`--bg`, `--text`, `--accent` 等）
- Google Fonts 通过 `<link>` 引入
- Slide 由带有特定 class 的 `<section>` 或 `<div>` 组成（如 `.s-toc`, `.slide--quote`, `.layout-cover`）
- 页面数字格式通常为 `NN / TT`
- 包含装饰性元素（SVG、CSS 伪元素、边框、纹理）

### 2.2 模板索引文件

`index.json` 包含所有 34 个模板的结构化元数据。格式如下：

```jsonc
{
  "schema_version": 1,
  "generated_at": "<ISO timestamp>",
  "template_count": 34,
  "templates": [
    {
      "slug": "neo-grid-bold",          // URL-safe 唯一标识
      "name": "Neo-Grid Bold",           // 人类可读名称
      "tagline": "Editorial neo-brutalism with...",  // 一行描述
      "mood": ["confident","punchy",...],  // 情绪形容词（用于筛选和匹配）
      "occasion": ["product launch",...],  // 适用场景（软信号，不是硬规则）
      "tone": ["bold","minimal",...],    // 语调/个性
      "formality": "medium",             // low | medium-low | medium | medium-high | high
      "density": "high",                 // low | medium | high（每页内容密度）
      "scheme": "light",                 // light | dark | mixed
      "best_for": "Anything that...",    // 最佳适配描述
      "avoid_for": "Contexts where...",  // 不推荐场景
      "slide_count": 12,                 // demo deck 的 slide 数量
      "palette": ["#ECECE8","#0A0A0A",...] // 主色调（3-5 个 hex）
    }
  ]
}
```

**字段使用优先级**（从高到低）：
1. `mood` + `tone` — 情绪匹配，最重要
2. `formality` — 正式度，用于排除明显不合适的
3. `density` — 内容密度，匹配用户的内容量
4. `scheme` — 如果用户明确要求亮/暗色，这是硬约束
5. `best_for` / `avoid_for` — 辅助参考，不是硬规则
6. `occasion` — 最弱的信号，仅作参考

### 2.3 中文字体适配参考

在 `references/chinese-font-guide.html` 中。当模板的 Latin 字体对中文渲染不佳时使用。包含：
- Google Fonts 可用的中文字体声明
- 系统字体 fallback 栈：`"PingFang SC", "Microsoft YaHei", "Noto Sans SC"`
- 中文行高调整建议（比 Latin 多 0.1-0.2）

---

## Part 3: Web Server（运行时架构）

### 3.1 职责

一个轻量 HTTP Server，提供：
1. 静态文件服务（gallery.html、34 个模板的 template.html、previews/ 下的预览文件）
2. 模板选择状态管理的 REST API
3. 阻塞等待机制，让 AI agent 能感知用户的选择

### 3.2 API 合约

Base URL: `http://127.0.0.1:<port>`（默认 8765）

| Method | Path | Request Body | Response | 行为 |
|--------|------|-------------|----------|------|
| `GET` | `/api/health` | — | `{"status":"ok"}` | 健康检查 |
| `GET` | `/api/selection` | — | `{"slug":null,"confirmed":false}` | 获取当前选择状态（非阻塞） |
| `POST` | `/api/select` | `{"slug":"neo-grid-bold"}` | `{"status":"ok"}` | 选择一个模板，清除 confirmed 标志 |
| `POST` | `/api/confirm` | — | `{"status":"ok","slug":"..."}` 或 `400` | 确认当前选择，解除 `/api/wait` 阻塞 |
| `POST` | `/api/reset` | — | `{"status":"ok"}` | 清除所有状态 |
| `GET` | `/api/wait?timeout=300` | — | `{"slug":"...","confirmed":true}` 或 `{"slug":null,"confirmed":false,"timeout":true}` | 阻塞直到用户确认或超时 |

### 3.3 状态机

```
        select("slug")
  IDLE ──────────────> SELECTED (confirmed=false)
                          │
                          │ confirm()
                          ▼
                       CONFIRMED (confirmed=true)
                       event.set() → 解除 /api/wait 阻塞
                          
        reset()
  任意状态 ──────────> IDLE
```

约束：
- `select()` 总是将 confirmed 设为 false，即使之前已经是 confirmed
- `confirm()` 在没有选中 slug 时返回 400
- `/api/wait` 使用 Event/信号量机制实现真正的阻塞等待，不使用轮询
- 状态存储在内存中，无需持久化

### 3.4 静态文件路由

- Server 的根目录指向 skill 目录
- 静态文件路由必须在 API 路由之后注册（否则 `/api/*` 会被 StaticFiles 拦截）
- `gallery.html`、`templates/*/template.html`、`previews/*.html` 均通过同一 StaticFiles handler 提供
- 启用 `html=True` 以便自动解析 `.html` 扩展名

### 3.5 技术实现要求

- 语言：Python 3.10+，使用 FastAPI + uvicorn
- 或等效实现：任何可以提供上述 API 合约 + 静态文件服务的 HTTP 框架
- 依赖管理：使用 `uv`（`uv sync` 安装，`uv run uvicorn` 启动）
- 端口选择：默认 8765，如果被占用，递增尝试 8766、8767...
- 服务生命周期：Agent 在开始流程时启动 Server（后台进程），在生成完 deck 后 kill

---

## Part 4: 模板画廊（Gallery）

### 4.1 概述

`gallery.html` 是一个单文件 Web 应用，运行在浏览器中，提供对所有 34 个模板的可视化浏览和筛选。

### 4.2 视觉布局

```
┌─────────────────────────────────────────────┐
│  Sticky Header: 标题 + 搜索框               │
├─────────────────────────────────────────────┤
│  Filters: [mood chips] [正式度▼] [密度▼]    │
│           [亮暗▼]  [筛选结果条]              │
├─────────────────────────────────────────────┤
│  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐   │
│  │ Card │  │ Card │  │ Card │  │ Card │   │
│  │  1   │  │  2   │  │  3   │  │  4   │   │
│  └──────┘  └──────┘  └──────┘  └──────┘   │
│  每页 4 张卡片，iframe 预览 + 元数据           │
├─────────────────────────────────────────────┤
│  Pagination: ← 上一页  1 2 3  下一页 →      │
├─────────────────────────────────────────────┤
│  Selection Bar（底部固定，默认隐藏）           │
│  已选择: Neo-Grid Bold  [✓ 确认选择] [清除]  │
└─────────────────────────────────────────────┘
```

### 4.3 每张模板卡片内容

- **iframe 预览**：加载 `templates/<slug>/template.html`，缩放适配卡片宽度（1920px 视口 → ~460px 卡片）。cover slide 可见即可。
- **模板名称**
- **Tagline**（一行描述）
- **元数据徽章**：正式度、密度、亮/暗色
- **调色板色块**（3-5 个颜色圆点，来自 index.json 的 palette 字段）
- **"选择此模板"按钮**

### 4.4 筛选系统

**Mood Chips（情绪标签云）**：
- 从 index.json 中收集所有 mood 值，按出现频率降序排列
- 默认显示前 16 个高频标签，其余通过「更多 N ▼」按钮展开
- 点击标签切换 AND 逻辑（选中的标签必须全部匹配）
- 选中的标签高亮（深色填充）

**下拉筛选器**：
- 正式度：轻松 / 半正式 / 中等 / 偏正式 / 正式
- 密度：低密度 / 中密度 / 高密度
- 色调：亮色 / 暗色 / 混合

**搜索框**：全文搜索模板名称、tagline、mood、tone、occasion

**筛选逻辑**：所有条件 AND 组合。

**筛选结果条**：
- 显示 "显示 X-Y / N 个模板"
- 如果筛选后的数量少于总数，显示 "（共 34 个，已筛选）"

**空结果**：显示 "没有匹配的模板，试试调整筛选条件"

### 4.5 URL 参数预筛选

Gallery 支持通过 URL query params 预填筛选条件：

```
gallery.html?mood=warm,editorial&formality=medium&density=medium&scheme=light
```

解析规则：
- `mood`：逗号分隔，必须在 allMoods 中存在才生效
- `formality`：必须是有效值（low/medium-low/medium/medium-high/high）
- `density`：必须是有效值（low/medium/high）
- `scheme`：必须是有效值（light/dark/mixed）

预筛选后显示一个黄色 banner：
> "已根据你的偏好预筛选出 N 个最接近的模板。[查看全部 34 个模板 →]"

点击「查看全部」清除所有筛选和 URL params。这个 escape hatch 确保用户永远不会被困在错误的筛选里。

### 4.6 选择与确认流程

用户与 gallery 的交互是通过 Server API 进行的：

1. 用户点击卡片的「选择此模板」
   - 页面发送 `POST /api/select {"slug":"..."}`
   - 底部浮现 Selection Bar，显示模板名称 + tagline
   - 卡片高亮（蓝色边框 + 阴影）

2. 用户可以：
   - 点击另一个模板 → 更换选择
   - 点击「✓ 确认选择」→ 发送 `POST /api/confirm`
   - 点击「清除」→ 发送 `POST /api/reset`

3. 点击确认后：
   - 按钮文字变为 "✓ 已确认"，透明度降低
   - 全屏 overlay 显示：✅ + "选择已确认" + slug 名称 + "你可以关闭此页面了"
   - 点击 overlay 或「返回对比」关闭 overlay

4. 页面初始化时：
   - 发送 `GET /api/selection` 恢复状态
   - 如果 Server 未运行（fetch 抛异常），静默忽略，正常渲染

### 4.7 分页

- 每页 4 张卡片
- 分页器：← 上一页 | 页码（当前页高亮） | 下一页 →
- 超过 7 页时，中间页码用 … 省略
- 键盘导航：← → 键翻页（不在搜索框聚焦时）

### 4.8 与 Server 的通信模式

所有与 Server 的通信使用 `fetch()` API。前端不保留任何 localStorage 状态——Server 是唯一的真实状态来源。页面只是 Server 状态的视图。

---

## Part 5: Preview 系统（方案对比预览）

### 5.1 何时使用

当 gallery 选择流程超时（用户没有在 gallery 中做出选择），或者 AI agent 根据用户描述手动选出了 3 个候选模板，需要打开预览让用户比较。

### 5.2 单个 Preview 文件的构建

对于每个候选模板：

1. 读取 `templates/<slug>/template.html`
2. **只取 cover slide**（第一个 slide section）
3. 将占位内容替换为用户的真实内容（标题、副标题、作者、日期）
4. 在设计系统允许的范围内微调排版以适配中文
5. 在 `</body>` 之前注入一个**选择栏**（见下方 HTML）
6. 保存到 `previews/0X-<slug>.html`（由 Server 托管）

#### 5.2.1 选择栏 HTML（注入模板）

这是一个固定在页面底部的半透明选择栏 + 确认 overlay。替换其中的 `X/3`（序号）、`TEMPLATE_NAME`（模板名称）和 `TEMPLATE_SLUG`（模板 slug）。

```html
<div id="preview-select-bar" style="position:fixed;bottom:0;left:0;right:0;background:rgba(0,0,0,0.88);color:#fff;padding:12px 24px;display:flex;align-items:center;justify-content:center;gap:16px;z-index:99999;font-family:-apple-system,BlinkMacSystemFont,'PingFang SC',sans-serif;backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);">
  <span style="opacity:0.65;font-size:13px;">模板预览 — 方案 <strong>X/3</strong> · TEMPLATE_NAME</span>
  <button id="preview-select-btn" onclick="var b=document.getElementById('preview-select-btn');fetch('/api/select',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({slug:'TEMPLATE_SLUG'})}).then(function(){return fetch('/api/confirm',{method:'POST'})});b.textContent='✓ 已选择';b.style.background='#22c55e';b.style.borderColor='#22c55e';var o=document.getElementById('preview-confirm-overlay');if(o)o.classList.add('visible');" style="padding:8px 20px;border:1px solid rgba(255,255,255,0.25);background:transparent;color:#fff;border-radius:6px;cursor:pointer;font-size:14px;font-family:inherit;transition:all 0.12s;">选择此方案</button>
</div>
<div id="preview-confirm-overlay" style="display:none;position:fixed;inset:0;z-index:999999;background:rgba(0,0,0,0.7);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);align-items:center;justify-content:center;" onclick="this.classList.remove('visible')">
  <div style="background:#fff;border-radius:16px;padding:36px 44px;text-align:center;max-width:400px;box-shadow:0 20px 60px rgba(0,0,0,0.3);" onclick="event.stopPropagation()">
    <div style="font-size:42px;margin-bottom:8px;">✅</div>
    <h3 style="font-size:18px;font-weight:600;margin:0 0 4px;">选择已确认</h3>
    <p style="font-size:13px;color:#6b6b6b;margin:0 0 12px;">TEMPLATE_SLUG</p>
    <p style="font-size:14px;color:#5a5a5a;margin:0;">Agent 已收到你的选择</p>
    <p style="font-size:12px;color:#8a8a8a;margin:12px 0 0;padding-top:12px;border-top:1px solid #e6e4e0;">你可以关闭此页面了</p>
  </div>
</div>
```

行为：
- 点击「选择此方案」→ `POST /api/select` → `POST /api/confirm` → 按钮变绿 → 显示确认 overlay
- 点击 overlay 背景关闭 overlay

### 5.3 Preview Compare 页面

`preview-compare.html` 是一个并排对比页面（3 列布局），与 gallery 使用相同的确认 overlay 和 Server API 通信模式。

Agent 使用它时：
1. 读取 `preview-compare.html` 模板
2. 将三个候选的 cover slide HTML 分别内联到三列的 `.preview-content` div 中
3. 替换 `SLUG_1/2/3`、`TEMPLATE_NAME_1/2/3`、`TAGLINE_1/2/3` 占位符
4. 在 `.context` div 中填入场景/氛围描述
5. 保存到 `previews/preview-compare.html`，通过 Server URL 打开

### 5.4 预览清理

所有预览文件在构建完成后应删除：
```
rm -rf <skill-dir>/previews/
```

---

## Part 6: Agent 工作流

### 6.1 完整流程（6 步）

```
Step 1 ──> 询问用户的场景和氛围偏好（中文）
   │
   ▼
Step 1b ──> 启动 Server + 打开 Gallery（带 URL 预筛选参数）
   │
   ▼
Step 1c ──> 阻塞等待用户在 Gallery 中的选择（curl /api/wait）
   │         ├── 选择确认 → 跳到 Step 5
   │         └── 超时 → 进入 Step 2
   ▼
Step 2 ──> （仅当 Gallery 无选择时）手动选 3 个候选
   │
   ▼
Step 3 ──> 为每个候选构建 cover slide 预览
   │
   ▼
Step 4 ──> 打开预览 + 等待用户选择
   │
   ▼
Step 5 ──> 构建完整 deck
   │
   ▼
Step 6 ──> 打开最终 deck + 报告 + 清理
```

### 6.2 Step 1 — 询问场景和氛围

向用户问两个问题（用中文）：

> "选模板之前，先确认两件事：
> 1. **使用场景是什么？**（比如：课程讲义、对外演讲、项目汇报、产品发布……）
> 2. **想要什么风格/氛围？**（比如：自信有力、安静文艺、温暖活泼、暗黑酷炫……）
>
> 同时我会打开模板画廊，你也可以直接浏览所有模板进行选择。"

**约束**：
- 必须等待用户回答，即使内容意图看起来很明显
- 同时启动了 Gallery（Step 1b），让用户可以浏览模板作为补充

### 6.3 Step 1b — 启动 Server 并打开 Gallery

1. 确定 skill 目录（SKILL.md / SKILL_PROMPT.md 所在路径），记为 `$SKILL_DIR`

2. 进入 server 目录，安装依赖并启动：
   ```bash
   cd "$SKILL_DIR/server" && uv sync && uv run uvicorn server:app --host 127.0.0.1 --port 8765 &
   ```
   记录 PID 用于后续 kill。如果 8765 被占用，尝试 8766、8767...

3. 将用户的回答映射为 URL 参数：
   - **mood**：中文关键词 → 英文 mood 标签（来自 index.json）。例如：
     - "温暖活泼" → `warm,playful`
     - "自信有力" → `confident,bold,punchy`
     - "安静文艺" → `quiet,literary,editorial`
     - "暗黑酷炫" → `dark,cyberpunk,nocturnal`
     - "课程讲义" → `editorial,considered,studious`（教育场景的默认映射）
   - **formality**：课程/学术 → `medium` 或 `medium-high`；轻松活动 → `low`
   - **density**：课件的默认 `medium`
   - **scheme**：白天/教学 → `light`；夜晚/极客 → `dark`

4. 打开 gallery：
   ```bash
   open "http://localhost:8765/gallery.html?mood=warm,playful&formality=medium&density=medium&scheme=light"
   ```

5. 告诉用户：
   > "模板画廊已打开，已根据你的偏好预筛选出最接近的模板。你可以：
   > - 浏览筛选结果，点击喜欢的模板进行选择
   > - 点击顶部的「查看全部 34 个模板 →」按钮清除筛选，浏览所有模板
   > - 手动调整筛选条件进一步细化
   > - 选好后点击「确认选择」，我会自动感知"

**关键约束**：始终传递 URL 参数。即使是一个粗略的猜测（如 `?mood=editorial,warm`）也比没有任何预筛选好——减少用户的认知负担。"查看全部" escape hatch 确保用户不会被困在错误的筛选中。

### 6.4 Step 1c — 阻塞等待 Gallery 选择

```bash
curl -s --max-time 310 http://localhost:8765/api/wait
```

**响应处理**：
- `{"slug": "...", "confirmed": true}` → 用户已确认。**直接跳到 Step 5**，不需要 Step 2-4。
  - 回复用户：> "已收到你的选择：**<Template Name>**，正在生成课件..."
- `{"slug": null, "confirmed": false, "timeout": true}` → 5 分钟超时。
  - 进入 Step 2 手动选模板流程。

**工作原理**：Server 的 `/api/wait` 使用 Event/信号量阻塞。用户在 Gallery 中点击「确认选择」→ 页面发送 `POST /api/confirm` → Server 解除阻塞，curl 立即返回。不是轮询，是单个阻塞 HTTP 请求。

### 6.5 Step 2 — 手动选择 3 个候选模板

仅当 Gallery 流程没有产生确认选择时执行。

1. 读取 `index.json`
2. 根据用户在 Step 1 描述的场景 + 氛围，选出 **3 个差异足够大** 的候选
   - 不要选 3 个同为 editorial 风格的
   - 一个直接匹配，一个更暖/更冷的变体，一个重新解读用户意图的 wildcard
3. 对于课件/教学内容，倾向以下特征：
   - `formality`: `medium` 到 `medium-high`
   - `density`: `medium` 到 `high`
   - `scheme`: `light`
   - 常见适配：`soft-editorial`, `cobalt-grid`, `editorial-forest`, `blue-professional`, `signal`, `long-table`, `mat`, `stencil-tablet`
   - 但这些都是软偏好，如果用户想要暗黑风创意编程 Workshop，那就选暗色模板

### 6.6 Step 3 — 构建 Cover Slide 预览

为每个候选构建标题页预览（见 Part 5.2）。关键：
- 只取 cover slide
- 替换占位内容为真实内容
- 注入选择栏 HTML
- 将同模板的 `deck-stage.js` 复制到 `previews/` 目录
- 文件保存为 `previews/01-<slug>.html`, `previews/02-<slug>.html`, `previews/03-<slug>.html`

### 6.7 Step 4 — 打开预览并读取选择

```bash
open "http://localhost:8765/previews/01-<slug>.html"
open "http://localhost:8765/previews/02-<slug>.html"
open "http://localhost:8765/previews/03-<slug>.html"
```

告诉用户：
> "三个方案供对比，已在浏览器中打开。点击你喜欢的预览底部的「选择此方案」按钮来确认。"

然后阻塞等待：
```bash
curl -s --max-time 310 http://localhost:8765/api/wait
```

或者使用非阻塞检查（例如用户口头告知了选择）：
```bash
curl -s http://localhost:8765/api/selection
```

也可以通过 API 手动设定选择（用户口头说了一个，Agent 通过 API 设置）：
```bash
curl -s -X POST http://localhost:8765/api/reset
curl -s -X POST http://localhost:8765/api/select -H 'Content-Type: application/json' -d '{"slug":"chosen-slug"}'
curl -s -X POST http://localhost:8765/api/confirm
```

**备选方案**：不打开 3 个文件，而是使用 `preview-compare.html`（见 Part 5.3）进行并排对比。

### 6.8 Step 5 — 构建完整 Deck

1. 将 `templates/<slug>/` 的完整内容复制到用户的工作目录（默认项目根目录下，或用户指定的位置）
2. 适配每个 slide：
   - **保留**：字体、配色、布局网格、CSS class、装饰元素、导航运行时
   - **替换**：标题、正文、数字/统计数据、名称/日期、章节标签、图片占位符
3. **必须插入全局目录页（Global TOC）** — 见下方 Part 7.5「全局目录页（Global TOC）」的详细规则
4. Slide 数量调整：
   - 需要更多 → 复制布局最合适的现有 slide
   - 需要更少 → 从底部删除 slide
   - 更新所有页码（`NN / TT`）
5. 如果用户需要的布局模板中没有 → 从零设计一个新 slide，但**必须使用模板的同一个设计系统**（同字体、同配色、同装饰语言、同间距、同组件语法）

### 6.9 Step 6 — 打开并报告

```bash
open <absolute-path-to-final-deck.html>
```

告诉用户：
- 使用了哪个模板及原因（风格匹配的简要描述）
- 文件路径
- 任何注意事项（如 "slide 4 和 7 是从零设计的，因为模板没有对比表格布局"）

### 6.10 清理

```bash
kill $SERVER_PID
rm -rf "$SKILL_DIR/previews/"
```

---

## Part 7: 适配模板的设计规则

### 7.1 始终保留（这些就是设计系统）

- **字体**：模板导入的 Google Fonts、font-family 声明，不做任何替换。对于中文内容，保持模板字体 + 添加中文字体 fallback
- **调色板**：所有 `:root` CSS 变量和颜色值，不做任何重新着色
- **布局网格**：grid columns、absolute positioning、flex hierarchies，不做重构
- **Slide 级 CSS class**：如 `.s-toc`、`.slide--quote`、`.layout-cover`，这些承载视觉身份
- **装饰元素**：角落括号、纸张纹理、几何图形、手绘 SVG、插图，是设计系统的一部分
- **导航运行时**：`deck-stage.js`、内联键盘处理、scroll-snap，保持模板原有的导航方式

### 7.2 始终替换（用户的内容）

- 标题（`<h1>`, `<h2>`, `<h3>`）
- 正文（`<p>`, 列表项, 图注）
- 数字和统计数据（`47%`, `2.4M` 等占位值）
- 名称、日期、署名
- 章节标签和 chrome 文本（`[Topic]`, `[Year]`, `[Studio]` 等 token）
- 图片占位符（用同尺寸的真图片替换）

### 7.3 扩展模板（新增 Slide Layout）

如果用户需要的布局模板中没有：

- 同字体：同样的 `font-family`、weight、letter-spacing、line-height
- 同配色：使用现有的 `:root` CSS 变量。如需新的语义颜色，选最近似的现有 accent，不引入新 hex
- 同装饰：如果模板用角落括号、纸张纹理、几何图形——新 slide 使用同样的装饰语言
- 同间距：匹配模板的 padding、grid gutters、vertical rhythm
- 同组件语法：如果 stat card 是 "大数字 → label → description → mono caption"，复用这个结构
- 同 chrome：顶部标签、底部页码、角落标记
- 同导航：集成到模板现有的导航系统

**验证方法**：把新 slide 放在两个现有 slide 之间。如果视觉上自然融入，就成功了。

### 7.4 中文内容处理

- 在模板字体后追加中文字体 fallback：`"PingFang SC", "Microsoft YaHei", "Noto Sans SC"`
- 中文行高比 Latin 多 0.1-0.2
- 中文字符比英文更密集——英文刚好合适的标题中文可能溢出，必须目视检查
- 需要时读取 `references/chinese-font-guide.html`

### 7.5 全局目录页（Global TOC）—— 标配功能

**每一份 deck 必须包含一个全局目录页（Global TOC / Agenda）。** 这不是可选功能。

#### 7.5.1 定位与内容

- **位置**：封面之后的第一页内容（slide 2），紧接 title slide
- **内容**：列出 deck 的所有主要章节/板块，每项包含序号 + 章节标题 + 一句副标题（可选）
- **数量**：通常 4-8 个章节。如果只有 2-3 个章节也必须有目录页；超过 8 个考虑分组

#### 7.5.2 设计规则

- **使用模板的设计系统**：同字体、同配色、同装饰语言、同间距
- **如果模板已有 TOC/Agenda slide layout**：直接复用该 layout，替换章节内容
- **如果模板没有 TOC layout**：从零设计一个，遵循 Part 7.3「扩展模板」的全部规则
- **样式参考**：
  - 章节序号使用模板的 accent color 或 mono 字体
  - 标题使用模板的 heading 字体和字号阶梯
  - 装饰元素（线条、括号、图标）使用模板现有的装饰语言
  - 垂直间距保持模板的 vertical rhythm

#### 7.5.3 与章节页的联动

- 目录页列出的每个章节，在 deck 中必须有对应的**章节分隔页**（chapter/section divider slide）
- 章节分隔页上的标签（如「第一章」「第二章」）必须与目录页的序号一致
- 目录页上的章节标题必须与章节分隔页的标题一致

#### 7.5.4 视觉标注（可选但推荐）

- 当前所在章节在目录中高亮（如加粗、accent 色、左侧指示线）
- 已讲过的章节降低透明度或变灰
- 实现方式：CSS class 切换或 JS 根据当前 slide index 动态更新

#### 7.5.5 悬浮目录按钮（Floating TOC FAB）—— 标配

**每一页 slide 必须有一个悬浮目录按钮**，让观众随时能跳回全局目录页。这不是可选功能。

##### 定位与交互

- **位置**：固定在视口右下角（`position: fixed; bottom: 24px; right: 24px`），不随 slide 滚动
- **外观**：圆形 FAB 按钮（直径 40-44px），使用模板的 accent color 作为背景，背景色作为文字色
- **图标**：使用 `☰` (U+2630) 或 `☷` (U+2637) 或简洁的 SVG 列表图标
- **交互**：点击跳转到全局目录页（slide index 1，即 slide 2），使用 `deck-stage` 的 `goTo(1)` API
- **状态**：在目录页本身上，按钮变为返回上一页按钮（图标变为 `←`），点击回到之前浏览的 slide
- **透明度**：默认 opacity 0.5-0.6，hover 时升至 1.0，避免喧宾夺主
- **层级**：z-index 高于 slide 内容但低于 deck-stage overlay

##### 实现方式

在 deck HTML 的 `<deck-stage>` 之外（或之内）注入以下结构，适配模板的 CSS 变量：

```html
<button id="global-toc-fab"
  title="目录"
  style="position:fixed;bottom:24px;right:24px;width:42px;height:42px;border-radius:50%;
    background:var(--accent,#333);color:var(--bg,#fff);border:none;cursor:pointer;
    z-index:99990;display:flex;align-items:center;justify-content:center;
    font-size:18px;line-height:1;box-shadow:0 2px 12px rgba(0,0,0,0.18);
    opacity:0.55;transition:opacity 0.15s,transform 0.15s;"
  onmouseenter="this.style.opacity='1';this.style.transform='scale(1.08)'"
  onmouseleave="this.style.opacity='0.55';this.style.transform='scale(1)'"
  onclick="const ds=document.querySelector('deck-stage');if(ds&&ds.goTo){const ci=ds.index;if(ci===1){ds.goTo(this._prevSlide||0)}else{this._prevSlide=ci;ds.goTo(1)}}">
  <span class="toc-fab-icon">☰</span>
</button>
```

##### 行为细节

- **首次点击**：记录当前 slide index，跳转到 TOC（slide 2）
- **在 TOC 上再次点击**：返回到之前记录的 slide（回跳）
- **在 TOC 上时图标切换**：`☰` → `←`，提示「返回」
- **如果 deck 不使用 deck-stage**（裸 HTML 无 Web Component）：用 `window.location.hash` 或 scroll 实现跳转

##### 与 deck-stage overlay 的位置关系

deck-stage 的 overlay bar 在底部居中，FAB 在右下角。两者不重叠：FAB 的 `bottom: 24px` 与 overlay 的 `bottom: 22px` 在同一水平线，但水平位置不同（right vs center），互不遮挡。

---

## Part 8: 边缘情况与约束

### 8.1 端口冲突

如果 8765 被占用，依次尝试 8766、8767...。检查方式：
```bash
lsof -i :8765
```

### 8.2 Gallery 超时

5 分钟内用户没有在 Gallery 中确认选择 → fallback 到 Step 2 手动流程。不能无限等待。

### 8.3 Server 未运行

gallery.html 在初始化时会尝试 `GET /api/selection`。如果 Server 未运行（fetch 失败），静默忽略，所有功能正常工作——只是没有状态恢复。

### 8.4 用户口头告知选择

用户可能不在 UI 中点击，而是直接在对话中说"我选 Neo-Grid Bold"。Agent 应该通过 API 手动设置选择状态。

### 8.5 模板 slug 验证

确认选择的 slug 必须存在于 index.json 中。不要假设用户提供的 slug 是有效的。

### 8.6 Preview 目录

`previews/` 目录按需创建（`mkdir -p`），使用后清理（`rm -rf`）。不要在 git 中追踪 previews 文件。

### 8.7 并发选择

如果多个用户同时使用，每个 Agent 实例应该有自己的 Server 实例（不同端口）。这是当前设计的限制——状态存储在内存中，不跨 session。

### 8.8 不依赖 MCP 或浏览器扩展

整个系统仅依赖：
- Python 3.10+（或等效 HTTP Server 运行时）
- 浏览器（用户侧）
- `curl`（Agent 侧）

不需要 Chrome DevTools MCP、不需要浏览器扩展、不需要 Node.js（除非用 Node 实现 Server）。

---

## Part 9: 输出合约

每次输出（预览、最终 deck）后，Agent 应该：

1. **用 `open` 打开文件**：`open /absolute/path/to/file.html`
2. **发送绝对路径**给用户

对于最终 deck，额外包含：
- 使用的模板名称和选择理由（一句话）
- 任何注意事项

---

## Part 10: 实现检查清单

当根据此 prompt 实现 skill 时，验证以下场景：

- [ ] Server 启动 → Gallery 正常打开 → URL 预筛选生效 → 筛选结果正确
- [ ] 用户在 Gallery 中选择 → 确认 → Agent 通过 `/api/wait` 感知（非 MCP）
- [ ] Gallery 5 分钟超时 → fallback 到手动 3 候选 → 预览 → 选择 → 生成 deck
- [ ] 用户口头选择模板 → Agent 通过 API 手动设置 → 继续生成
- [ ] 中文内容正确渲染，字体 fallback 生效
- [ ] **全局目录页（Global TOC）作为 slide 2 存在**，列出所有章节，与章节分隔页标题一致
- [ ] 全局目录页使用模板的设计系统（同字体、同配色、同装饰语言）
- [ ] **悬浮目录按钮（Floating TOC FAB）** 每页可见，点击跳转到目录页，目录页上变为返回按钮
- [ ] Preview 选择栏注入正确，点击按钮触发 select + confirm
- [ ] Preview compare 页面 3 列并排对比正常
- [ ] 端口冲突 → 自动递增
- [ ] 最终 deck 保留模板的设计系统，仅替换内容
- [ ] 清理：Server 停止，`previews/` 删除
- [ ] Gallery 在 Server 未运行时也能正常渲染（只是没有状态恢复）
