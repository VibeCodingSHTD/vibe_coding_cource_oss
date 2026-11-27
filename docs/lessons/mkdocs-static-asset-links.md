---
title: "MkDocs 静态资源链接：markdown 链接、raw HTML 与绝对路径"
doc_type: lesson
brief: "MkDocs use_directory_urls 下 markdown 链接由 MkDocs 自动重写（正确，勿手动改）；raw HTML 里的相对路径按页面 URL 直接拼接（易 404）；验证用浏览器实测而非手动推导"
confidence: verified
created: 2026-08-05
updated: 2026-08-05
revision: 1
---

## Context

发布 week3 课件时，页面内嵌 `<iframe src="watt-governor.html">` 交互演示，用户报告 iframe 404。排查过程中一度把「全站图片 404」也误判为同一问题，修改了 4 个周共 50+ 处链接。最终用浏览器实测纠正了全部误判。

## 根因：三种链接在 MkDocs 中的行为完全不同

MkDocs 默认 `use_directory_urls: true`，页面 URL 是**目录形式**（如 `/week3/course/`），静态文件 URL 是**文件形式**（如 `/week3/watt-governor.html`）。从页面出发解析资源有三种情况：

| 写法 | MkDocs 是否重写 | 浏览器解析结果（以页面 `/week3/course/` 为基准） | 结论 |
|------|----------------|--------------------------------------------------|------|
| markdown 链接 `[x](watt-governor.html)` | **会**，自动重写为 `../watt-governor.html` | `/week3/watt-governor.html` | ✅ 正确，**不要手动改** |
| raw HTML `<iframe src="watt-governor.html">` | **不重写** | `/week3/course/watt-governor.html` | ❌ 404！相对路径按页面 URL 直接拼接 |
| 绝对路径 `/week3/watt-governor.html` | 不重写 | `/week3/watt-governor.html` | ✅ 最稳，无歧义 |

**关键认知**：
- markdown 链接（`[x]()` / `![x]()`）由 MkDocs 计算相对路径，生成的 `../` 形式从目录式页面 URL 解析是**正确**的。不要因为「看起来多了一级」就手动改成同目录相对路径。
- raw HTML（iframe、`<img>`、`<a>`）不被 MkDocs 重写，浏览器按**页面 URL 本身**拼接相对路径——页面在 `course/` 目录内，资源在 `week3/` 目录，必须用 `../` 上溯一级。
- 绝对路径 `/weekN/xxx` 不受尾斜杠状态影响（站点有 `trailing-slash.js` 会把无尾斜杠 URL 重定向到带尾斜杠版本，说明尾斜杠状态会变化）。

## 错误排查教训：手动推导 URL 解析不可靠

本轮排查犯了两个推导错误，浪费了大量验证：
1. 手动把 `../watt-governor.html` 从 `/week3/course/` 推导成 `/watt-governor.html`（错误地多回退了一级）——导致误判 MkDocs 生成正确链接为「bug」。
2. 把图片「全站 404」当作既成事实，实际图片从未坏过（MkDocs 生成的 `../imgs/xxx` 解析正确）。

**正确验证方法**：用浏览器实测解析结果，而非手算：

```js
// 浏览器里（或 browser-harness 的 js()）
new URL(src, window.location.href).href
```

或直接加载页面看 iframe 的 `currentSrc`。curl 验证请直接请求**浏览器解析后的完整 URL**，不要用 curl 模拟相对解析。

## 规则

1. **markdown 链接保持相对**，交给 MkDocs 重写（源文件与目标文件的相对关系）。
2. **raw HTML 里的资源路径（iframe src、img src、a href）一律用绝对路径** `/weekN/xxx`——MkDocs 不重写它们，绝对路径免去尾斜杠歧义。
3. 修改链接后，本地 `mkdocs serve` + 浏览器实测（`new URL(src, location.href)`）再发布。

## 结果

- week3 iframe 改为 `/week3/watt-governor.html` 后本地浏览器实测加载成功（瓦特调速器模拟器渲染正常）。
- 早期改动的 markdown 图片链接（改绝对路径）无害且更健壮，保留；但当时「MkDocs 重写有 bug」的判断是错误的。

## 相关文档

- [headless-browser-screenshot](headless-browser-screenshot.md) — 页面含 iframe 的截图与虚拟时间预算
- [llms-txt-standard](llms-txt-standard.md) — MkDocs 站点的 AI 可发现性
- 站点脚本 `assets/javascripts/trailing-slash.js` — 无尾斜杠 URL 重定向，相对路径问题的现场背景
