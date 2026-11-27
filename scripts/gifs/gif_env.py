"""Shared environment helpers for standalone GIF generation scripts."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from PIL import ImageFont


def ensure_skill_core() -> Path:
    """Locate the ``slack-gif-creator`` skill directory and add it to ``sys.path``."""
    candidates: list[Path] = []
    env_path = os.environ.get("SLACK_GIF_CREATOR_PATH")
    if env_path:
        candidates.append(Path(env_path).expanduser())

    home = Path.home()
    candidates.extend([
        home / ".claude/skills/slack-gif-creator",
        home / ".agents/skills/slack-gif-creator",
    ])
    plugin_cache = home / ".claude/plugins/cache"
    if plugin_cache.is_dir():
        candidates.extend(sorted(plugin_cache.rglob("slack-gif-creator")))

    for path in candidates:
        if (path / "core").is_dir():
            path_str = str(path)
            if path_str not in sys.path:
                sys.path.insert(0, path_str)
            return path

    raise RuntimeError(
        "Could not locate 'slack-gif-creator' (expected a directory containing 'core/').\n"
        "Install it via `npx skills add https://github.com/anthropics/skills --skill slack-gif-creator`\n"
        "or set SLACK_GIF_CREATOR_PATH=/path/to/slack-gif-creator."
    )


def find_font(size: int, chinese: bool = False) -> "ImageFont.FreeTypeFont":
    """Load a TrueType/TTC font with cross-platform CJK and Latin fallbacks."""
    from PIL import ImageFont

    home_fonts = Path.home() / "Library/Fonts"
    cjk_candidates = [
        home_fonts / "SourceHanSansCN-Medium.otf",
        home_fonts / "NotoSansCJKsc-Regular.otf",
        home_fonts / "NotoSansCJKsc-Medium.otf",
        Path("/System/Library/Fonts/PingFang.ttc"),
        Path("/System/Library/Fonts/STHeiti Medium.ttc"),
        Path("/System/Library/Fonts/STHeiti Light.ttc"),
        Path("/System/Library/Fonts/Hiragino Sans GB.ttc"),
        Path("/System/Library/Fonts/Arial Unicode.ttf"),
        Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
        Path("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"),
    ]
    latin_candidates = [
        Path("/System/Library/Fonts/Helvetica.ttc"),
        Path("/System/Library/Fonts/HelveticaNeue.ttc"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
    ]
    candidates = cjk_candidates + latin_candidates if chinese else latin_candidates + cjk_candidates
    for path in candidates:
        if not path.exists():
            continue
        try:
            return ImageFont.truetype(str(path), size)
        except OSError:
            continue
    return ImageFont.load_default()
