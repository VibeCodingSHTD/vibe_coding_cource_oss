# Project Guide

Guidance for AI coding assistants working in this repository.

## Project Overview

Open-source courseware and tooling repository for **AI Agent 实战教程** (Chinese), built with MkDocs Material (`mkdocs.yml`, `docs_dir: docs/coursewares`). Includes weekly tutorials, hands-on assignments, terminal slides (`week2/slides/`), interactive demos (`week3/watt-governor.html`, `week3/supplementary/`, `btc/`, `examples/`), and Python scripts for educational visualizations and animated GIFs.

## Repository Structure

```text
.
├── mkdocs.yml                  # MkDocs site config (docs_dir: docs/coursewares)
├── Dockerfile                  # Multi-stage MkDocs + nginx static image
├── deploy/nginx.conf           # Static site nginx configuration
├── docs/
│   ├── coursewares/            # Published courseware site source
│   │   ├── index.md            # Homepage and weekly index
│   │   ├── llms.txt            # AI agent discovery index
│   │   ├── week0/ .. week3/    # Weekly lessons, assignments, images, slides
│   │   └── agent-knowledge-work/
│   ├── gifs/                   # Standalone educational GIF assets
│   ├── lessons/                # Engineering notes from course production
│   └── rules/                  # Content and formatting rules
├── scripts/
│   ├── check-slides-md-only.sh # Enforce slides/ rules
│   ├── compress_images.py      # Quality-first PNG-to-WebP compression
│   ├── convert_video_*.py      # Video-to-GIF helpers
│   └── gifs/                   # Standalone GIF generation scripts + gif_env.py
├── .agents/skills/             # Course authoring skills (.claude/skills symlinks here)
├── btc/                        # Week 2 demo app
└── examples/                   # Week 1 demo web projects
```

## Development Rules & Conventions

- **MkDocs Material syntax**:
  - Admonitions must include a space after `!!!` (e.g., `!!! note "标题"`).
  - Markdown links between pages should use relative paths (e.g., `assignment1.md`); raw HTML tags (`<iframe>`, `<img>`) should use site-root absolute paths (`/week3/watt-governor.html`). See [docs/lessons/mkdocs-static-asset-links.md](docs/lessons/mkdocs-static-asset-links.md).
- **Images**: Keep courseware images under ~200KB and prefer WebP; see [docs/rules/image-format-standards.md](docs/rules/image-format-standards.md) and `scripts/compress_images.py`.
- **Slides**: Directories matching `docs/coursewares/*/slides/` must follow [docs/rules/slides-markdown-only.md](docs/rules/slides-markdown-only.md) (`bash scripts/check-slides-md-only.sh`).
- **GIF scripts**: Before editing or generating GIFs, read [docs/lessons/gif-generation-preferences.md](docs/lessons/gif-generation-preferences.md). Scripts in `scripts/gifs/` load `slack-gif-creator` via `gif_env.ensure_skill_core()` (supports `SLACK_GIF_CREATOR_PATH` or standard `~/.claude` / `~/.agents` skill directories).
- **Fact-checking**: Verify CLI flags, version numbers, and third-party tool mechanics against official docs before documenting them in courseware.

## Verification Commands

```bash
bash scripts/check-slides-md-only.sh
mkdocs build --strict
python3 -m unittest discover -s docs/coursewares/week3/supplementary/crawler-mini -p "test_*.py" -v
```
