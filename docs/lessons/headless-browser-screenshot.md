---
title: "Headless Browser Screenshot Capture for Async Web Pages"
doc_type: lesson
brief: "Use Chrome headless mode with --virtual-time-budget to capture screenshots of pages with async iframe content, avoiding blank or partially rendered captures"
confidence: verified
created: 2026-05-27
updated: 2026-05-27
revision: 1
---

## Context

Capturing screenshots of web pages served from a local development server (e.g., template galleries, HTML prototypes) for use as courseware illustrations. The target page contains iframes that load content asynchronously.

## Problem

Three approaches were tried and failed:

| Approach | What went wrong |
|----------|----------------|
| `screencapture -w` (macOS) | Requires System Events accessibility permission; fails with "osascript not allowed assistive access" on locked-down systems |
| `screencapture -R x,y,w,h` | Can't reliably know window position without accessibility permission |
| Chrome headless with default timeout | 50KB blank/broken output — iframes haven't loaded yet when the screenshot fires |

The core issue: headless Chrome takes the screenshot as soon as the page's DOM is ready, but doesn't wait for iframe content to load. Template galleries and any page with `<iframe>` elements rendering localhost content will appear blank or partially rendered.

## Solution: `--virtual-time-budget`

Chrome headless supports a `--virtual-time-budget` flag that simulates time passage in the virtual clock, allowing async operations (including iframe loads) to complete before the screenshot fires:

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless --disable-gpu --no-sandbox \
  --hide-scrollbars \
  --virtual-time-budget=10000 \
  --window-size=1400,900 \
  --screenshot="/path/to/output.png" \
  "http://localhost:8765/page-with-iframes.html"
```

Key parameters:
- `--virtual-time-budget=N`: milliseconds of virtual time to let pass. 10000 (10s) is sufficient for 4 iframe cards loading localhost content. For pages with more iframes or slower content, bump to 15000-20000.
- `--window-size=W,H`: sets the viewport. 1400x900 is a good default for 16:10 courseware screenshots.
- `--hide-scrollbars`: cleaner output for screenshots.

## Results

| Attempt | Flags | Output size | Result |
|---------|-------|------------|--------|
| Default headless | none | 50KB | iframes blank, unusable |
| With virtual budget | `--virtual-time-budget=10000` | 412KB | iframes rendered, correct |

The 8x size difference confirms the iframes populated.

## Post-Capture: Compress to WebP

Always follow the headless capture with WebP compression (see [image-compression](image-compression.md)):

```python
from PIL import Image

img = Image.open("screenshot.png")
# Resize to target width if too large
if img.size[0] > 1400:
    ratio = 1400 / img.size[0]
    img = img.resize((1400, int(img.size[1] * ratio)), Image.LANCZOS)
# Convert RGBA to RGB
if img.mode == "RGBA":
    bg = Image.new("RGB", img.size, (255, 255, 255))
    bg.paste(img, mask=img.split()[3])
    img = bg
img.save("screenshot.webp", "WEBP", quality=82, method=6)
```

Then delete the intermediate PNG and update markdown references from `.png` to `.webp`.

## Pre-requisites

1. Start the local dev server before capturing: `uv run uvicorn server:app --host 127.0.0.1 --port 8765 &`
2. Wait for server startup: `sleep 2`
3. Capture, then `kill %1` to stop the server

## When Not to Use Headless

If the page requires WebGL, camera access, or complex CSS animations that don't render in headless mode, fall back to manual `screencapture` with the browser window visible.
