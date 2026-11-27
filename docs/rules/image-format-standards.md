---
title: "Courseware Image Format Standards"
doc_type: rule
brief: "All courseware images must be WebP, with PNG-to-WebP compression applied before commit. Maximum per-image target: 200KB."
confidence: verified
created: 2026-05-27
updated: 2026-05-27
revision: 1
---

## Rule

Courseware images (screenshots, diagrams, photos) are committed as **WebP**, never as raw PNG.

## Rationale

Raw PNGs from screenshots and exports are routinely 2-15x larger than equivalent-quality WebP. A typical courseware page with 4-5 PNG screenshots can balloon to 20MB+ — slowing MkDocs builds and page loads for no visual benefit. WebP with quality=82 delivers visually lossless results at a fraction of the size.

## Real Data (week3)

| Source | PNG | WebP | Reduction |
|--------|-----|------|-----------|
| Retina screenshot (RGBA) | 4,142KB | 93KB | 98% |
| UI screenshot | 808KB | 69KB | 91% |
| UI screenshot | 410KB | 40KB | 90% |
| Headless Chrome capture | 412KB | 48KB | 88% |

## Enforcement

- Before committing images to `docs/coursewares/`: run PNG through WebP compression, delete intermediate PNG, update markdown references.
- Target max per-image: 200KB for courseware illustrations. Higher is acceptable for hero images or detail-rich diagrams, but must be reviewed.
- Use the `scripts/compress_images.py` pipeline for batch processing. For single images, use the Pillow snippet in [headless-browser-screenshot](../lessons/headless-browser-screenshot.md).

## Exceptions

- GIF animations: format is required for animation. Optimize via `scripts/gifs/` tooling.
- Source files (PSD, AI, Figma exports): store as `.png` in `docs/gifs/` or asset directories, but the version served in mkdocs must be WebP.
