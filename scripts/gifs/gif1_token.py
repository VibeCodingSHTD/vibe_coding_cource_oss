"""
GIF 1 — Token Chunking
Tutorial Section 1: 核心计量单位：Token

Canvas: 480×480, 15fps, 60 frames (~4s loop)

Phases:
  0-14   Sentence "The cat sat." types in
  15-44  4 token blocks highlight one by one
  45-59  Stats (EN/ZH conversion rates) fade in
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
PURPLE = (180, 100, 255)
TEXT   = (230, 230, 240)
MUTED  = (100, 100, 120)

W, H = 480, 480
FPS  = 15

TOKENS = [
    ("The",  BLUE),
    (" cat", ORANGE),
    (" sat", GREEN),
    (".",    PURPLE),
]
SENTENCE = "The cat sat."


def get_font(size: int) -> ImageFont.FreeTypeFont:
    return find_font(size, chinese=False)


def token_layout(draw: ImageDraw.ImageDraw, font) -> list:
    """Return list of (x, width, text, color) centered on canvas."""
    widths = [int(draw.textlength(tok, font=font)) for tok, _ in TOKENS]
    x = W // 2 - sum(widths) // 2
    result = []
    for (tok, color), tw in zip(TOKENS, widths):
        result.append((x, tw, tok, color))
        x += tw
    return result


def make_frame(idx: int) -> Image.Image:
    img  = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    f_title = get_font(20)
    f_main  = get_font(34)
    f_stat  = get_font(18)
    f_note  = get_font(14)

    # Static title
    title = "What is a Token?"
    tw = int(draw.textlength(title, font=f_title))
    draw.text((W // 2 - tw // 2, 28), title, font=f_title, fill=MUTED)

    cy = 190  # top-y for main text row

    # ── Phase 1 (0-14): sentence types in ────────────────────────────────────
    if idx < 15:
        t       = idx / 14
        n       = max(1, int(len(SENTENCE) * t))
        partial = SENTENCE[:n]
        pw      = int(draw.textlength(partial, font=f_main))
        draw.text((W // 2 - pw // 2, cy), partial, font=f_main, fill=TEXT)

    # ── Phase 2 (15-44): tokens highlight one by one ─────────────────────────
    elif idx < 45:
        layout    = token_layout(draw, f_main)
        tok_phase = idx - 15          # 0..29
        n_lit     = min(len(TOKENS), tok_phase // 7 + 1)

        for i, (x, tw, tok, color) in enumerate(layout):
            pad = 5
            if i < n_lit:
                t_tok = min(1.0, (tok_phase - i * 7) / 5.0)
                interpolate(0, 1, t_tok, "ease_out")      # for eased alpha calc
                dim = tuple(int(c * 0.22) for c in color)
                draw.rectangle(
                    [x - pad, cy - 4, x + tw + pad, cy + 38],
                    fill=dim, outline=color, width=2
                )
                draw.text((x, cy), tok, font=f_main, fill=color)
            else:
                draw.text((x, cy), tok, font=f_main, fill=MUTED)

    # ── Phase 3 (45-59): all lit + stats fade in ─────────────────────────────
    else:
        layout = token_layout(draw, f_main)
        for x, tw, tok, color in layout:
            pad = 5
            dim = tuple(int(c * 0.22) for c in color)
            draw.rectangle(
                [x - pad, cy - 4, x + tw + pad, cy + 38],
                fill=dim, outline=color, width=2
            )
            draw.text((x, cy), tok, font=f_main, fill=color)

        t    = min(1.0, (idx - 45) / 10.0)
        fade = interpolate(0, 1, t, "ease_out")

        def fc(base):
            return tuple(int(c * fade) for c in base)

        stats = [
            (W // 2, 280, "EN:  1,000 tokens  ≈  750 words",     f_stat, fc(TEXT)),
            (W // 2, 312, "ZH:  1,000 tokens  ≈  400–500 汉字",  f_stat, fc(TEXT)),
            (W // 2, 390, "Billed per  1M  tokens",              f_note, fc(MUTED)),
        ]
        for lx, ly, text, font, color in stats:
            lw = int(draw.textlength(text, font=font))
            draw.text((lx - lw // 2, ly), text, font=font, fill=color)

    return img


def main():
    os.makedirs("docs/gifs", exist_ok=True)
    builder = GIFBuilder(width=W, height=H, fps=FPS)
    for i in range(60):
        builder.add_frame(make_frame(i))
    builder.save("docs/gifs/gif1_token.gif", num_colors=128)


if __name__ == "__main__":
    main()
