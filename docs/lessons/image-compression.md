---
title: "Image Compression: Quality-First Strategy and WebP Migration"
doc_type: lesson
brief: "Quality-first compression pipeline for courseware images, with automatic PNG-to-WebP conversion and markdown reference updates"
confidence: verified
created: 2026-03-31
updated: 2026-03-31
revision: 1
---

## Context

Courseware screenshots (Unix setup guide) contained images ranging from 233 KB
to 522 KB, which are unnecessarily large for web display. A compression script
(`scripts/compress_images.py`) was created to bring them under a 200 KB
threshold while preserving visual quality.

## Problem

Screenshots exported from tools often carry unnecessary bloat: RGBA alpha
channels (unused in opaque screenshots), uncompressed PNG data, and
suboptimal encoding. Simply converting to lossy JPEG introduces artifacts on
text and UI elements.

## Solution: Three-Step Quality-First Pipeline

The compression script applies progressively more aggressive strategies,
stopping as soon as the image is under threshold:

| Step | Strategy | Loss? | When used |
|------|----------|-------|-----------|
| 1 | RGBA to RGB + PNG optimize (compress_level=9) | Lossless | PNG with unused alpha channel |
| 2 | Convert to WebP lossless | Lossless | Optimized PNG still too large |
| 3 | Convert to WebP lossy (q99 down to q80, step -3) | Lossy | WebP lossless still too large |

### Key Insight: Step 1 is Surprisingly Effective

Stripping a useless alpha channel and maximizing PNG compression often yields
30-40% size reduction at zero quality loss. In practice,
`unix-step4-9.png` went from 233 KB to 159 KB (32% reduction) with this
step alone.

### WebP Lossless Beats Optimized PNG

For screenshots with many flat-color UI elements, WebP lossless encoding is
significantly more efficient than PNG. `unix-step4-1.webp` dropped from
310 KB PNG to 88 KB WebP lossless -- a 72% reduction at zero quality loss.

### Markdown Reference Auto-Update

When a `.png` is converted to `.webp`, the script scans all `*.md` files under
the target directory and performs a simple string replacement of the old
filename with the new one. This is sufficient for the project's image
reference patterns <!-- doc-lint: ignore --> (`![alt](./imgs/step.png)` and similar).

## Results

| Image | Original | Compressed | Strategy | Reduction |
|-------|----------|------------|----------|-----------|
| `unix-step4-1` | 310 KB PNG | 88 KB WebP | WebP lossless | 72% |
| `unix-step4-5` | 522 KB PNG | 125 KB WebP | WebP q99 | 76% |
| `unix-step4-9` | 233 KB PNG | 159 KB PNG | RGBA->RGB optimize | 32% |

## Design Choices

| Choice | Rationale |
|--------|-----------|
| Quality-first ordering | Prefer lossless compression; only apply lossy when unavoidable |
| WebP over JPEG for lossy | Better compression on screenshots/text; wider browser support than in the past |
| Auto markdown update | Prevent broken image references after format conversion |
| `.origin/` backup dir | Co-located backups make rollback trivial without a separate backup system |
| Quality range q99-q80 | q80 is the floor for acceptable screenshot quality; below that text becomes fuzzy |

## Complementary: Headless Browser Capture

When the image source is a web page (template gallery, HTML prototype, local dev server), prefer Chrome headless with `--virtual-time-budget` to capture screenshots programmatically. See [headless-browser-screenshot](headless-browser-screenshot.md) for the full workflow.

## Dependency

- **Pillow >= 10.0.0**: required for WebP encoding with quality parameter.
  Added to `requirements.txt`.
