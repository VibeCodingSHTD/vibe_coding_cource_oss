"""
GIF 4 — Token to Vector Transformation (v4, with pauses)
Tutorial Section: 词元如何转化为语义向量

Canvas: 480×480, 15fps, ~165 frames (~11s total, with 3s ending pause)

Phases (with pauses):
  0-19    Token "天气" fades in
  20-44   PAUSE - hold on token display (1.67s)
  45-64   Token transforms and enters semantic space
  65-89   PAUSE - hold on single vector in space (1.67s)
  90-119  Other related vectors appear (staggered entry)
  120-149 PAUSE - hold on full semantic space (2s)
  150-164 Highlight semantic similarity through connections
  165-209 ENDING PAUSE - 3 seconds for viewer to digest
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
import math                                   # noqa: E402

# ── Palette ──────────────────────────────────────────────────────────────────
BG       = (15,  15,  25)
BLUE     = (64,  150, 255)
ORANGE   = (255, 160, 50)
GREEN    = (80,  220, 130)
YELLOW   = (255, 220, 80)
TEXT     = (230, 230, 240)
MUTED    = (100, 100, 120)
DIM_BG   = (30,  30,  45)

W, H = 480, 480
FPS  = 15

# Margins - increased padding for better visual spacing
MARGIN_H = 60  # Horizontal margin for semantic space


def get_font(size: int) -> ImageFont.FreeTypeFont:
    return find_font(size, chinese=True)


def draw_rounded_rect(draw, xy, radius, fill, outline=None, width=1):
    """Draw a rounded rectangle."""
    x1, y1, x2, y2 = xy
    draw.rectangle([x1 + radius, y1, x2 - radius, y2], fill=fill)
    draw.rectangle([x1, y1 + radius, x2, y2 - radius], fill=fill)
    draw.ellipse([x1, y1, x1 + radius * 2, y1 + radius * 2], fill=fill)
    draw.ellipse([x2 - radius * 2, y1, x2, y1 + radius * 2], fill=fill)
    draw.ellipse([x1, y2 - radius * 2, x1 + radius * 2, y2], fill=fill)
    draw.ellipse([x2 - radius * 2, y2 - radius * 2, x2, y2], fill=fill)


def make_frame(idx: int) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    f_title = get_font(18)
    f_main = get_font(36)
    f_mid = get_font(22)
    f_small = get_font(16)
    f_tiny = get_font(12)

    # Static title
    title = "Token → Vector → Semantic Space"
    tw = int(draw.textlength(title, font=f_title))
    draw.text((W // 2 - tw // 2, 25), title, font=f_title, fill=MUTED)

    # Semantic space area (always visible background after phase 2)
    space_y = 120
    space_h = 280
    space_center_y = space_y + space_h // 2

    # ── Phase 1 (0-19): Token fades in ────────────────────────────────────────
    if idx < 20:
        t = idx / 19
        fade = interpolate(0, 1, t, "ease_out")
        scale = interpolate(0.8, 1.0, t, "ease_out")
        
        token_text = "天气"
        
        base_w, base_h = 140, 70
        box_w = int(base_w * scale)
        box_h = int(base_h * scale)
        box_x = W // 2 - box_w // 2
        box_y = 220 - int((base_h - box_h) // 2)
        
        dim_blue = tuple(int(c * 0.2) for c in BLUE)
        box_color = tuple(int(c * fade + BG[i] * (1 - fade)) for i, c in enumerate(dim_blue))
        border_color = tuple(int(c * fade + BG[i] * (1 - fade)) for i, c in enumerate(BLUE))
        
        draw_rounded_rect(draw, [box_x, box_y, box_x + box_w, box_y + box_h], 
                         12, box_color, border_color, 3)
        
        text_color = tuple(int(TEXT[i] * fade + BG[i] * (1 - fade)) for i in range(3))
        f_token = get_font(int(32 * scale))
        tw_text = int(draw.textlength(token_text, font=f_token))
        draw.text((W // 2 - tw_text // 2, box_y + box_h // 2 - 18), token_text, font=f_token, fill=text_color)
        
        if t > 0.6:
            label_fade = (t - 0.6) / 0.4
            label_color = tuple(int(MUTED[i] * label_fade + BG[i] * (1 - label_fade)) for i in range(3))
            label = "词元 (Token)"
            lw = int(draw.textlength(label, font=f_small))
            draw.text((W // 2 - lw // 2, 320), label, font=f_small, fill=label_color)

    # ── Phase 2 (20-44): PAUSE on token (extended) ────────────────────────────
    elif idx < 45:
        token_text = "天气"
        box_w, box_h = 140, 70
        box_x = W // 2 - box_w // 2
        box_y = 220
        
        dim_blue = tuple(int(c * 0.2) for c in BLUE)
        draw_rounded_rect(draw, [box_x, box_y, box_x + box_w, box_y + box_h], 
                         12, dim_blue, BLUE, 3)
        
        tw_text = int(draw.textlength(token_text, font=f_main))
        draw.text((W // 2 - tw_text // 2, box_y + 12), token_text, font=f_main, fill=TEXT)
        
        label = "词元 (Token)"
        lw = int(draw.textlength(label, font=f_small))
        draw.text((W // 2 - lw // 2, 320), label, font=f_small, fill=MUTED)

    # ── Phase 3 (45-64): Token transforms and enters semantic space ───────────
    elif idx < 65:
        t = (idx - 45) / 19
        
        # Semantic space background fades in
        space_fade = min(1.0, t * 1.5)
        bg_color = tuple(int(DIM_BG[i] * space_fade + BG[i] * (1 - space_fade)) for i in range(3))
        draw_rounded_rect(draw, [MARGIN_H, space_y, W - MARGIN_H, space_y + space_h],
                         15, bg_color, MUTED if space_fade > 0.5 else bg_color, 1)
        
        # Axes appear
        if t > 0.3:
            axis_fade = min(1.0, (t - 0.3) / 0.4)
            axis_color = tuple(int(60 * axis_fade + DIM_BG[i] * (1 - axis_fade)) for i in range(3))
            # X axis
            draw.line([(MARGIN_H + 20, space_center_y), (W - MARGIN_H - 20, space_center_y)], fill=axis_color, width=1)
            # Y axis
            draw.line([(W // 2, space_y + 20), (W // 2, space_y + space_h - 20)], fill=axis_color, width=1)
            
            # Axis labels
            label_color = tuple(int(MUTED[i] * axis_fade + BG[i] * (1 - axis_fade)) for i in range(3))
            draw.text((W - 55, space_center_y + 5), "X", font=f_tiny, fill=label_color)
            draw.text((W // 2 + 8, space_y + 10), "Y", font=f_tiny, fill=label_color)
        
        # Token moves from center to a position in semantic space
        start_x, start_y = W // 2, 250
        end_x, end_y = 150, space_center_y - 50  # Position in space
        
        move_t = max(0, (t - 0.2) / 0.7)
        eased_t = interpolate(0, 1, move_t, "ease_out")
        
        x = int(interpolate(start_x, end_x, eased_t, "ease_in_out"))
        y = int(interpolate(start_y, end_y, eased_t, "ease_in_out"))
        
        # Scale down from box to node
        node_size = int(interpolate(35, 12, eased_t, "ease_out"))
        
        # Draw as transitioning from box to glowing node
        if node_size > 20:
            # Still mostly a box
            box_w = node_size * 2
            alpha = (node_size - 20) / 15  # 0-1 as it shrinks
            dim_blue = tuple(int(BLUE[i] * 0.2 * alpha + BG[i] * (1 - alpha)) for i in range(3))
            border = tuple(int(BLUE[i] * alpha + BG[i] * (1 - alpha)) for i in range(3))
            draw_rounded_rect(draw, [x - node_size, y - node_size//2, x + node_size, y + node_size//2], 
                             8, dim_blue, border, 2)
            if alpha > 0.5:
                f_tok = get_font(int(16 * alpha))
                tw = int(draw.textlength("天气", font=f_tok))
                draw.text((x - tw // 2, y - 8), "天气", font=f_tok, fill=border)
        else:
            # Becoming a node
            pulse = math.sin(idx * 0.3) * 0.3 + 0.3
            glow_size = node_size + int(pulse * 10)
            glow = tuple(int(c * 0.3) for c in BLUE)
            draw.ellipse([x - glow_size, y - glow_size, x + glow_size, y + glow_size], fill=glow)
            draw.ellipse([x - node_size, y - node_size, x + node_size, y + node_size], 
                       fill=BLUE, outline=TEXT, width=2)
        
        # Label transitions
        if t > 0.6:
            label_fade = (t - 0.6) / 0.4
            label_color = tuple(int(TEXT[i] * label_fade + BG[i] * (1 - label_fade)) for i in range(3))
            lw = int(draw.textlength("天气", font=f_tiny))
            draw.text((x - lw // 2, y + 18), "天气", font=f_tiny, fill=label_color)

    # ── Phase 4 (65-89): PAUSE on single vector in space (extended) ───────────
    elif idx < 90:
        # Full semantic space with just the main vector
        draw_rounded_rect(draw, [MARGIN_H, space_y, W - MARGIN_H, space_y + space_h],
                         15, DIM_BG, MUTED, 1)

        # Axes
        axis_color = (60, 60, 75)
        draw.line([(MARGIN_H + 20, space_center_y), (W - MARGIN_H - 20, space_center_y)], fill=axis_color, width=1)
        draw.line([(W // 2, space_y + 20), (W // 2, space_y + space_h - 20)], fill=axis_color, width=1)
        draw.text((W - 55, space_center_y + 5), "X", font=f_tiny, fill=MUTED)
        draw.text((W // 2 + 8, space_y + 10), "Y", font=f_tiny, fill=MUTED)
        
        # Main node with pulse
        x, y = 150, space_center_y - 50
        pulse = math.sin(idx * 0.3) * 0.3 + 0.3
        glow_size = 12 + int(pulse * 10)
        glow = tuple(int(c * 0.3) for c in BLUE)
        draw.ellipse([x - glow_size, y - glow_size, x + glow_size, y + glow_size], fill=glow)
        draw.ellipse([x - 12, y - 12, x + 12, y + 12], fill=BLUE, outline=TEXT, width=2)
        
        lw = int(draw.textlength("天气", font=f_tiny))
        draw.text((x - lw // 2, y + 18), "天气", font=f_tiny, fill=TEXT)
        
        # Explanation
        explain = "向量 = 坐标系中的位置"
        ew = int(draw.textlength(explain, font=f_small))
        draw.text((W // 2 - ew // 2, 420), explain, font=f_small, fill=MUTED)

    # ── Phase 5 (90-119): Other vectors appear (staggered) ────────────────────
    elif idx < 120:
        t = (idx - 90) / 29

        draw_rounded_rect(draw, [MARGIN_H, space_y, W - MARGIN_H, space_y + space_h],
                         15, DIM_BG, MUTED, 1)

        axis_color = (60, 60, 75)
        draw.line([(MARGIN_H + 20, space_center_y), (W - MARGIN_H - 20, space_center_y)], fill=axis_color, width=1)
        draw.line([(W // 2, space_y + 20), (W // 2, space_y + space_h - 20)], fill=axis_color, width=1)
        draw.text((W - 55, space_center_y + 5), "X", font=f_tiny, fill=MUTED)
        draw.text((W // 2 + 8, space_y + 10), "Y", font=f_tiny, fill=MUTED)
        
        # All nodes with staggered appearance
        nodes = [
            # Weather cluster - close together
            (150, space_center_y - 50, "天气", BLUE, 0),
            (190, space_center_y - 70, "晴朗", BLUE, 0),
            (120, space_center_y - 20, "下雨", BLUE, 0),
            (170, space_center_y - 10, "多云", BLUE, 0),
            # Food cluster - another area
            (320, space_center_y - 40, "美食", ORANGE, 1),
            (360, space_center_y - 60, "味道", ORANGE, 1),
            (340, space_center_y + 10, "餐厅", ORANGE, 1),
            # Tech cluster - bottom area
            (260, space_center_y + 60, "代码", GREEN, 2),
            (300, space_center_y + 80, "算法", GREEN, 2),
        ]
        
        for i, (x, y, label, color, cluster) in enumerate(nodes):
            appear_start = i * 0.08
            if t > appear_start:
                appear_progress = min(1.0, (t - appear_start) / 0.15)
                eased = interpolate(0, 1, appear_progress, "ease_out")
                
                node_size = int(10 * eased)
                node_color = tuple(int(color[j] * eased + DIM_BG[j] * (1 - eased)) for j in range(3))
                
                is_main = (label == "天气")
                if is_main:
                    pulse = math.sin(idx * 0.2) * 0.25 + 0.25
                    glow_size = node_size + int(pulse * 8)
                    glow = tuple(int(c * 0.25) for c in node_color)
                    draw.ellipse([x - glow_size, y - glow_size, x + glow_size, y + glow_size], fill=glow)
                
                if node_size > 2:
                    draw.ellipse([x - node_size, y - node_size, x + node_size, y + node_size], 
                               fill=node_color, outline=TEXT if eased > 0.6 else node_color, width=2)
                
                if appear_progress > 0.7:
                    label_fade = (appear_progress - 0.7) / 0.3
                    label_color = tuple(int(TEXT[j] * label_fade + DIM_BG[j] * (1 - label_fade)) for j in range(3))
                    lw = int(draw.textlength(label, font=f_tiny))
                    draw.text((x - lw // 2, y + 14), label, font=f_tiny, fill=label_color)

    # ── Phase 6 (120-149): PAUSE on full semantic space (extended) ────────────
    elif idx < 150:
        draw_rounded_rect(draw, [MARGIN_H, space_y, W - MARGIN_H, space_y + space_h],
                         15, DIM_BG, MUTED, 1)

        axis_color = (60, 60, 75)
        draw.line([(MARGIN_H + 20, space_center_y), (W - MARGIN_H - 20, space_center_y)], fill=axis_color, width=1)
        draw.line([(W // 2, space_y + 20), (W // 2, space_y + space_h - 20)], fill=axis_color, width=1)
        draw.text((W - 55, space_center_y + 5), "X", font=f_tiny, fill=MUTED)
        draw.text((W // 2 + 8, space_y + 10), "Y", font=f_tiny, fill=MUTED)
        
        nodes = [
            (150, space_center_y - 50, "天气", BLUE, 0),
            (190, space_center_y - 70, "晴朗", BLUE, 0),
            (120, space_center_y - 20, "下雨", BLUE, 0),
            (170, space_center_y - 10, "多云", BLUE, 0),
            (320, space_center_y - 40, "美食", ORANGE, 1),
            (360, space_center_y - 60, "味道", ORANGE, 1),
            (340, space_center_y + 10, "餐厅", ORANGE, 1),
            (260, space_center_y + 60, "代码", GREEN, 2),
            (300, space_center_y + 80, "算法", GREEN, 2),
        ]
        
        for x, y, label, color, cluster in nodes:
            is_main = (label == "天气")
            pulse = math.sin(idx * 0.2) * 0.25 + 0.25 if is_main else 0
            
            if pulse > 0:
                glow_size = 10 + int(pulse * 8)
                glow = tuple(int(c * 0.25) for c in color)
                draw.ellipse([x - glow_size, y - glow_size, x + glow_size, y + glow_size], fill=glow)
            
            draw.ellipse([x - 10, y - 10, x + 10, y + 10], fill=color, outline=TEXT, width=2)
            
            lw = int(draw.textlength(label, font=f_tiny))
            draw.text((x - lw // 2, y + 14), label, font=f_tiny, fill=TEXT)

    # ── Phase 7 (150-164): Highlight semantic similarity ──────────────────────
    else:
        draw_rounded_rect(draw, [MARGIN_H, space_y, W - MARGIN_H, space_y + space_h],
                         15, DIM_BG, MUTED, 1)

        axis_color = (60, 60, 75)
        draw.line([(MARGIN_H + 20, space_center_y), (W - MARGIN_H - 20, space_center_y)], fill=axis_color, width=1)
        draw.line([(W // 2, space_y + 20), (W // 2, space_y + space_h - 20)], fill=axis_color, width=1)
        draw.text((W - 55, space_center_y + 5), "X", font=f_tiny, fill=MUTED)
        draw.text((W // 2 + 8, space_y + 10), "Y", font=f_tiny, fill=MUTED)
        
        nodes = [
            (150, space_center_y - 50, "天气", BLUE, 0),
            (190, space_center_y - 70, "晴朗", BLUE, 0),
            (120, space_center_y - 20, "下雨", BLUE, 0),
            (170, space_center_y - 10, "多云", BLUE, 0),
            (320, space_center_y - 40, "美食", ORANGE, 1),
            (360, space_center_y - 60, "味道", ORANGE, 1),
            (340, space_center_y + 10, "餐厅", ORANGE, 1),
            (260, space_center_y + 60, "代码", GREEN, 2),
            (300, space_center_y + 80, "算法", GREEN, 2),
        ]
        
        # Highlight weather cluster connections
        pulse = math.sin(idx * 0.4) * 0.4 + 0.6
        weather_nodes = [(x, y, l, c) for x, y, l, c, cid in nodes if cid == 0]
        
        for i, (x1, y1, _, _) in enumerate(weather_nodes):
            for j, (x2, y2, _, _) in enumerate(weather_nodes[i+1:], i+1):
                strength = 0.8 * pulse
                dim_blue = tuple(int(BLUE[k] * strength) for k in range(3))
                draw.line([(x1, y1), (x2, y2)], fill=dim_blue, width=2)
        
        # Draw all nodes
        for x, y, label, color, cluster in nodes:
            is_weather = (cluster == 0)
            
            if is_weather:
                glow_size = 12 + int(pulse * 10)
                glow = tuple(int(c * 0.4) for c in color)
                draw.ellipse([x - glow_size, y - glow_size, x + glow_size, y + glow_size], fill=glow)
                node_size = 12
            else:
                node_size = 10
            
            draw.ellipse([x - node_size, y - node_size, x + node_size, y + node_size], 
                       fill=color, outline=TEXT, width=2)
            
            lw = int(draw.textlength(label, font=f_tiny))
            label_color = BLUE if is_weather else TEXT
            draw.text((x - lw // 2, y + 16), label, font=f_tiny, fill=label_color)
        
        # Key insight
        insight = "距离越近 → 语义越相似"
        iw = int(draw.textlength(insight, font=f_small))
        draw.text((W // 2 - iw // 2, 420), insight, font=f_small, fill=YELLOW)

    return img


def main():
    import os as os_module
    os_module.makedirs("docs/coursewares/week1/imgs", exist_ok=True)
    builder = GIFBuilder(width=W, height=H, fps=FPS)

    # Main animation: 165 frames
    for i in range(165):
        builder.add_frame(make_frame(i))

    output_path = "docs/coursewares/week1/imgs/gif4_token_to_vector.gif"

    # Use imageio for precise per-frame duration control
    import imageio.v3 as iio
    import numpy as np

    # Build duration array: normal frames at FPS, last frame holds for 3 seconds
    normal_duration = int(1000 / FPS)  # 67ms
    durations = [normal_duration] * (len(builder.frames) - 1) + [3000]  # Last frame 3s

    # Save with explicit durations for each frame
    iio.imwrite(
        output_path,
        builder.frames,
        extension=".gif",
        duration=durations,  # Per-frame duration in ms
        loop=0
    )

    size = os_module.path.getsize(output_path)
    print(f"✓ GIF created successfully!")
    print(f"  Path: {output_path}")
    print(f"  Size: {size / 1024:.1f} KB ({size / (1024*1024):.2f} MB)")
    print(f"  Dimensions: {builder.width}x{builder.height}")
    print(f"  Frames: {len(builder.frames)}")
    total_ms = (len(builder.frames) - 1) * normal_duration + 3000
    print(f"  Duration: ~{total_ms}ms ({total_ms / 1000:.1f}s)")
    print(f"  Last frame hold: 3.0s")


if __name__ == "__main__":
    main()
