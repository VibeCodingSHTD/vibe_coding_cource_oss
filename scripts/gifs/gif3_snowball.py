"""
GIF 3 — Snowball Context Effect
Tutorial Section 3: 对话中的"滚雪球"效应

Canvas: 480×480, 15fps, 80 frames (~5.3s loop)

Each message slides in from its side (Q from right, A from left).
Token bar at top widens with each new message.
Round label at bottom highlights the cumulative cost.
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
GREEN  = (80,  220, 130)
RED    = (255, 80,  80)
TEXT   = (230, 230, 240)
MUTED  = (100, 100, 120)

W, H = 480, 480
FPS  = 15

# Chat bubble layout
BUBBLE_W  = 210
BUBBLE_H  = 36
BUBBLE_X_RIGHT = W - BUBBLE_W - 18   # left edge of right-aligned bubbles
BUBBLE_X_LEFT  = 18                   # left edge of left-aligned bubbles
FIRST_Y   = 100                       # top of first bubble
GAP       = 10                        # vertical gap between bubbles

# Token bar
BAR_X = 18
BAR_Y = 62
BAR_H = 16
BAR_MAX_W = W - 36

MESSAGES = [
    ("Q1: What is a token?",        BLUE,  "right"),
    ("A1: Token = semantic unit",   MUTED, "left"),
    ("Q2: How are tokens priced?",  BLUE,  "right"),
    ("A2: Per 1M tokens billed",    MUTED, "left"),
    ("Q3: How to reduce cost?",     BLUE,  "right"),
]
# Frame at which each message starts sliding in
APPEAR = [4, 18, 32, 46, 60]

ROUND_LABELS = {
    1: "Round 1: paying for Q1",
    2: "Round 2: paying for Q1 + A1 + Q2",
    3: "Round 3: paying for ALL 5 messages",
}
BAR_COLORS = [GREEN, ORANGE, RED]


def get_font(size: int) -> ImageFont.FreeTypeFont:
    return find_font(size, chinese=False)


def centered_text(draw, text, cx, y, font, color):
    w = int(draw.textlength(text, font=font))
    draw.text((cx - w // 2, y), text, font=font, fill=color)


def draw_bubble(draw, text, y, side, color, font, x_offset=0):
    """Draw a chat bubble; x_offset animates slide-in."""
    if side == "right":
        x0 = BUBBLE_X_RIGHT + x_offset
    else:
        x0 = BUBBLE_X_LEFT + x_offset
    x1 = x0 + BUBBLE_W
    y0, y1 = y, y + BUBBLE_H

    bg = tuple(int(c * 0.20) for c in color)
    draw.rectangle([x0, y0, x1, y1], fill=bg, outline=color, width=2)

    tw = int(draw.textlength(text, font=font))
    tx = x0 + (BUBBLE_W - tw) // 2
    draw.text((tx, y0 + (BUBBLE_H - 14) // 2), text, font=font, fill=color)


def make_frame(idx: int) -> Image.Image:
    img  = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    f_title = get_font(20)
    f_msg   = get_font(13)
    f_label = get_font(14)
    f_note  = get_font(15)

    # Static title
    centered_text(draw, "Snowball Effect", W // 2, 10, f_title, MUTED)

    # ── Token bar ─────────────────────────────────────────────────────────────
    n_visible = sum(1 for a in APPEAR if idx >= a)
    bar_fill_w = int(BAR_MAX_W * n_visible / len(MESSAGES))

    # Background track
    draw.rectangle([BAR_X, BAR_Y, BAR_X + BAR_MAX_W, BAR_Y + BAR_H],
                   fill=(28, 28, 40), outline=MUTED, width=1)
    # Filled portion
    if bar_fill_w > 0:
        round_idx = min(2, max(0, (n_visible - 1) // 2))
        draw.rectangle([BAR_X, BAR_Y, BAR_X + bar_fill_w, BAR_Y + BAR_H],
                       fill=BAR_COLORS[round_idx])

    # Bar label
    bar_label = f"Tokens sent this round: {n_visible} / {len(MESSAGES)}"
    draw.text((BAR_X, BAR_Y + BAR_H + 4), bar_label, font=get_font(11), fill=MUTED)

    # ── Chat bubbles ──────────────────────────────────────────────────────────
    for i, (text, color, side) in enumerate(MESSAGES):
        if idx < APPEAR[i]:
            continue
        slide_t = min(1.0, (idx - APPEAR[i]) / 10.0)
        x_offset = int(
            interpolate(W if side == "right" else -W, 0, slide_t, "ease_out")
        )
        y = FIRST_Y + i * (BUBBLE_H + GAP)
        draw_bubble(draw, text, y, side, color, f_msg, x_offset=x_offset)

    # ── Round label ───────────────────────────────────────────────────────────
    if n_visible > 0:
        round_num = min(3, (n_visible + 1) // 2)
        label     = ROUND_LABELS[round_num]
        t_label   = min(1.0, (idx - APPEAR[n_visible - 1]) / 8.0)
        lc_base   = ORANGE if round_num == 3 else TEXT
        lc        = tuple(int(c * interpolate(0, 1, t_label, "ease_out")) for c in lc_base)
        centered_text(draw, label, W // 2, 440, f_note, lc)

    return img


def main():
    os.makedirs("docs/gifs", exist_ok=True)
    builder = GIFBuilder(width=W, height=H, fps=FPS)
    for i in range(80):
        builder.add_frame(make_frame(i))
    builder.save("docs/gifs/gif3_snowball.gif", num_colors=128)


if __name__ == "__main__":
    main()
