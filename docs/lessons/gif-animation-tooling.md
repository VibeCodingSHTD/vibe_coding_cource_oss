---
title: "GIF Animation Tooling: slack-gif-creator Import Pattern"
doc_type: lesson
brief: "How to import GIFBuilder and easing from the slack-gif-creator skill for standalone Python animation scripts"
confidence: verified
created: 2026-03-05
updated: 2026-03-05
revision: 1
---

## Context

During the LLM economy tutorial GIF project (2026-03-05), three animated GIFs were
produced using the `slack-gif-creator` Claude skill's core modules. The skill ships a
`core/` package with `gif_builder.GIFBuilder` (frame accumulation + palette-quantised
GIF encoding) and `core/easing.interpolate` (easing math helpers). These modules were
reused rather than reimplemented.

## Problem

The `slack-gif-creator` skill's `core/` package is not installed as a Python package
in the project virtualenv. It lives inside the Claude plugin cache under a versioned
hash path and cannot be imported with a plain `import` statement.

## Solution

Insert the skill's root directory onto `sys.path` before any imports from `core/`:

```python
import sys
from pathlib import Path

_GIFS_DIR = Path(__file__).resolve().parent
if str(_GIFS_DIR) not in sys.path:
    sys.path.insert(0, str(_GIFS_DIR))

from gif_env import ensure_skill_core, find_font  # noqa: E402

ensure_skill_core()

from core.gif_builder import GIFBuilder   # noqa: E402
from core.easing import interpolate       # noqa: E402
```

Set `SLACK_GIF_CREATOR_PATH` if the skill is installed outside `~/.claude/skills/slack-gif-creator`,
`~/.agents/skills/slack-gif-creator`, or `~/.claude/plugins/cache/`.

Scripts must be run from the project root. The `sys.path` insertion is placed at module
level so it takes effect before the `from core.*` imports.

## GIFBuilder Usage Pattern

```python
builder = GIFBuilder(width=W, height=H, fps=FPS)
for i in range(n_frames):
    builder.add_frame(make_frame(i))      # make_frame returns a PIL Image
builder.save("docs/gifs/output.gif", num_colors=128)
```

- `num_colors=128` keeps file sizes reasonable while preserving colour fidelity for
  dark-background animations. Increase to 256 for richer gradients; decrease to 64
  for smallest files.
- Each frame is a `PIL.Image` in `"RGB"` mode.

## Easing Usage

```python
from core.easing import interpolate

t    = min(1.0, (frame_idx - phase_start) / phase_duration)
fade = interpolate(0, 1, t, "ease_out")   # returns float in [0, 1]
```

Available modes include `"ease_out"`, `"ease_in"`, `"linear"`, and others provided by
the skill. Use `"ease_out"` for fade-ins (fast start, slow finish feels natural).

## Design Choices Made

| Choice | Rationale |
|--------|-----------|
| One Python file per GIF | Simpler iteration; no import dependency between animations |
| Inline colour palette | Keeps each file self-contained; easy to customise per animation |
| 480×480, 15 fps | Optimal for Slack previews; balances quality and file size |
| `docs/gifs/` output dir | Keeps generated assets inside docs/ for easy reference linking |

## File Sizes Achieved (v1)

| File | Frames | Duration | Size |
|------|--------|----------|------|
| `gif1_token.gif` | 60 | ~4 s | 49 KB |
| `gif2_cost.gif` | 60 | ~4 s | 54 KB |
| `gif3_snowball.gif` | 80 | ~5.3 s | 331 KB |

`gif3_snowball.gif` is larger because the snowball growth animation involves many
distinct frame states with high-contrast colour changes, which resists palette
quantisation compression.

