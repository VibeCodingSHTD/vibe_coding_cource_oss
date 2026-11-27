"""
GIF 2 — Cost Formula: Input vs Output
Tutorial Section 2: 基础计费公式

Canvas: 480×480, 15fps, 60 frames (~4s loop)

Phases:
  0-9    Bar outlines appear
  10-29  Input bar fills (ease_out)
  30-49  Output bar fills 3.5× taller (ease_out)
  50-59  Price labels + tagline fade in
"""

import os
import sys
from pathlib import Path

_GIFS_DIR = Path(__file__).resolve().parent
if str(_GIFS_DIR) not in sys.path:
    sys.path.insert(0, str(_GIFS_DIR))

from gif_env import ensure_skill_core, find_font  # noqa: E402

ensure_skill_core()

from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from core.gif_builder import GIFBuilder      # noqa: E402
from core.easing import interpolate          # noqa: E402

# ── Palette ──────────────────────────────────────────────────────────────────
BG     = (15,  15,  25)
BLUE   = (64,  150, 255)
ORANGE = (255, 160, 50)
TEXT   = (230, 230, 240)
MUTED  = (100, 100, 120)
GRID   = (40,  40,  55)

W, H = 480, 480
FPS  = 15

# Bar geometry
BAR_W        = 110
BAR_BOTTOM   = 360    # y of baseline
BAR_IN_MAX_H = 180    # Input bar max height (px)
OUT_MULT     = 3.5    # Output = 3.5 × Input height
BAR_IN_X     = 110    # left edge of Input bar
BAR_OUT_X    = 270    # left edge of Output bar


def get_font(size: int) -> ImageFont.FreeTypeFont:
    return find_font(size, chinese=False)


def centered_text(draw, text, cx, y, font, color):
    w = int(draw.textlength(text, font=font))
    draw.text((cx - w // 2, y), text, font=font, fill=color)


def draw_bar(draw, x, bottom, width, height, fill, outline):
    if height > 0:
        draw.rectangle(
            [x, bottom - height, x + width, bottom],
            fill=fill, outline=outline, width=2
        )


def make_frame(idx: int) -> Image.Image:
    img  = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    f_title = get_font(20)
    f_label = get_font(18)
    f_price = get_font(28)
    f_note  = get_font(15)

    # Static title
    centered_text(draw, "Input vs Output Cost", W // 2, 28, f_title, MUTED)

    # Baseline grid
    draw.line([(60, BAR_BOTTOM), (420, BAR_BOTTOM)], fill=GRID, width=2)

    in_center  = BAR_IN_X  + BAR_W // 2
    out_center = BAR_OUT_X + BAR_W // 2
    out_max_h  = int(BAR_IN_MAX_H * OUT_MULT)

    # ── Phase 1 (0-9): outlines ───────────────────────────────────────────────
    if idx < 10:
        t = idx / 9
        c = tuple(int(ch * interpolate(0, 1, t, "ease_out")) for ch in MUTED)
        draw.rectangle([BAR_IN_X,  BAR_BOTTOM - 2, BAR_IN_X  + BAR_W, BAR_BOTTOM], fill=c)
        draw.rectangle([BAR_OUT_X, BAR_BOTTOM - 2, BAR_OUT_X + BAR_W, BAR_BOTTOM], fill=c)

    # ── Phase 2a (10-29): Input bar fills ─────────────────────────────────────
    elif idx < 30:
        t    = min(1.0, (idx - 10) / 18.0)
        in_h = int(interpolate(0, BAR_IN_MAX_H, t, "ease_out"))
        draw_bar(draw, BAR_IN_X,  BAR_BOTTOM, BAR_W, in_h,  BLUE,   (120, 190, 255))
        draw_bar(draw, BAR_OUT_X, BAR_BOTTOM, BAR_W, 2,     MUTED,  None)
        centered_text(draw, "Input", in_center, BAR_BOTTOM + 8, f_label, BLUE)

    # ── Phase 2b (30-49): Output bar fills ────────────────────────────────────
    elif idx < 50:
        t     = min(1.0, (idx - 30) / 18.0)
        out_h = int(interpolate(0, out_max_h, t, "ease_out"))
        draw_bar(draw, BAR_IN_X,  BAR_BOTTOM, BAR_W, BAR_IN_MAX_H, BLUE,   (120, 190, 255))
        draw_bar(draw, BAR_OUT_X, BAR_BOTTOM, BAR_W, out_h,        ORANGE, (255, 200, 100))
        centered_text(draw, "Input",  in_center,  BAR_BOTTOM + 8, f_label, BLUE)
        centered_text(draw, "Output", out_center, BAR_BOTTOM + 8, f_label, ORANGE)

    # ── Phase 3 (50-59): labels fade in ───────────────────────────────────────
    else:
        t    = min(1.0, (idx - 50) / 8.0)
        fade = interpolate(0, 1, t, "ease_out")

        def fc(base):
            return tuple(int(c * fade) for c in base)

        draw_bar(draw, BAR_IN_X,  BAR_BOTTOM, BAR_W, BAR_IN_MAX_H, BLUE,   (120, 190, 255))
        draw_bar(draw, BAR_OUT_X, BAR_BOTTOM, BAR_W, out_max_h,    ORANGE, (255, 200, 100))

        centered_text(draw, "Input",  in_center,  BAR_BOTTOM + 8,  f_label, fc(BLUE))
        centered_text(draw, "Output", out_center, BAR_BOTTOM + 8,  f_label, fc(ORANGE))

        # Price labels above bars
        centered_text(draw, "$1.00", in_center,  BAR_BOTTOM - BAR_IN_MAX_H - 38, f_price, fc(BLUE))
        centered_text(draw, "$3.50", out_center, BAR_BOTTOM - out_max_h   - 38, f_price, fc(ORANGE))

        # Tagline
        centered_text(
            draw, "Output  =  3–5×  more expensive",
            W // 2, 430, f_note, fc(TEXT)
        )

    return img


def main():
    os.makedirs("docs/gifs", exist_ok=True)
    builder = GIFBuilder(width=W, height=H, fps=FPS)
    for i in range(60):
        builder.add_frame(make_frame(i))
    builder.save("docs/gifs/gif2_cost.gif", num_colors=128)


if __name__ == "__main__":
    main()
