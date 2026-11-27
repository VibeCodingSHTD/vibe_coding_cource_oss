---
title: "llms.txt Standard for AI Agent Discovery"
doc_type: lesson
brief: "Using llms.txt to help AI agents discover and navigate MkDocs courseware sites"
confidence: verified
created: 2026-03-31
updated: 2026-03-31
revision: 1
---

## Context

On 2026-03-31, a `llms.txt` file was created at `docs/coursewares/llms.txt` to help AI
agents discover and navigate the MkDocs courseware site. This follows the emerging
llms.txt standard for AI-friendly site indexes.

## Problem

AI agents browsing documentation sites often struggle to discover available pages and
understand site structure. Traditional sitemaps (XML) are not optimized for LLM
consumption, and navigation HTML can be verbose and hard to parse.

## Solution

Create a `llms.txt` file at the site root following the proposed standard:

```markdown
# Site Title

> Brief description of the site.

## Section Name

- [Page Title](path/to/page.md) - Brief description <!-- doc-lint: ignore -->
- [Another Page](path/other.md) - Another description <!-- doc-lint: ignore -->
```

### Implementation

The file `docs/coursewares/llms.txt` contains:

```markdown
# AI 辅助编程实战

> 用 Claude Code 快速落地 AI 辅助编程，从环境搭建到实际项目全程实操。

## 课程目标

- 掌握 Claude Code 与国产 LLM（GLM 等）的本地配置与使用
- 理解 LLM 计费逻辑，学会控制 Token 成本
- 能够独立搭建 AI 辅助的开发工作流

## 页面索引

- [课程介绍](index.md) - 课程概览与目录
- [安装总览](week0/setup.md) - Claude Code 环境搭建总览 <!-- doc-lint: ignore -->
- [macOS / Linux 安装指引](week0/setup-unix.md) - Unix 系统安装步骤 <!-- doc-lint: ignore -->
- [Windows WSL 安装指引](week0/setup-wsl.md) - Windows WSL 环境安装步骤 <!-- doc-lint: ignore -->
```

## UTF-8 BOM for Chinese Characters

### Issue

Some tools and editors may incorrectly interpret UTF-8 files containing Chinese
characters without a BOM (Byte Order Mark).

### Fix

Added UTF-8 BOM (`EF BB BF`) to the file header:

```bash
# Verify BOM presence
xxd docs/coursewares/llms.txt | head -1
# Output: 00000000: efbb bf23 2041 4920 ...

file docs/coursewares/llms.txt
# Output: Unicode text, UTF-8 (with BOM) text
```

The BOM ensures proper encoding detection for files with significant non-ASCII content.

## Design Choices

| Choice | Rationale |
|--------|-----------|
| Location at `docs/coursewares/` | MkDocs serves this directory as site root |
| Markdown format | Native readability for both humans and LLMs |
| Relative links | Works when site is deployed to any base URL |
| UTF-8 with BOM | Ensures Chinese characters display correctly |

## References

- llms.txt proposal: https://llmstxt.org/
- File location: `docs/coursewares/llms.txt`
