---
title: "Slides Directory — Markdown Only"
doc_type: rule
brief: "Slides directories under docs/coursewares/ must contain only .md files — no HTML, CSS, JS, or other formats."
confidence: verified
created: 2026-05-28
updated: 2026-05-28
revision: 1
---

## Rule

Every `slides/` directory under `docs/coursewares/` must contain **only `.md` files**. No HTML, CSS, JS, images, or any other file type.

## Rationale

Slides are rendered by `slidet`, a terminal Markdown slide player. HTML files, `_common/` resource directories, and other non-markdown artifacts belong to a different rendering pipeline (e.g., `beautiful-html-deck-builder`). Mixing the two pipelines in the same directory causes confusion and breaks the `slidet` tooling.

## Enforcement

- `scripts/check-slides-md-only.sh` scans all `docs/coursewares/*/slides/` trees and exits non-zero if any non-`.md` file is found.
- The check runs as a `pre-commit` hook.
- To bypass in an emergency: `SKIP_SLIDES_CHECK=1 git commit ...`

## Exceptions

- Hidden files (`.gitkeep`, `.DS_Store`) are ignored.
- Subdirectories are allowed (they group `.md` files by section).
- Image files (`.png`, `.jpg`, `.jpeg`, `.webp`, `.gif`, `.svg`) referenced by markdown slides are allowed.
