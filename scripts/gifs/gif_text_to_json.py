"""
GIF — Natural Language to JSON Transformation
展示大模型如何将自然语言"今天上海天气如何"转化为JSON请求和回复

Canvas: 480×480, 15fps, ~195 frames (~13s total, with 3s ending pause)

Phases:
  0-24    自然语言输入浮现 "今天上海天气如何"
  25-44   PAUSE - 展示自然语言状态
  45-79   转化为JSON请求格式 {"intent": "weather_query", "location": "上海", ...}
  80-99   PAUSE - 展示JSON请求
  100-144 生成JSON回复格式 {"temperature": "24°C", "condition": "晴朗", ...}
  145-194 ENDING PAUSE - 展示完整对话流程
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
CYAN     = (80,  200, 220)
PURPLE   = (180, 100, 255)
YELLOW   = (255, 220, 80)
RED      = (255, 100, 100)
TEXT     = (230, 230, 240)
MUTED    = (100, 100, 120)
DARK     = (40,  40,  55)

W, H = 480, 480
FPS  = 15

# Padding constants
PAD = 10
GAP = 12
GAP_LG = 24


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


def draw_natural_language_input(draw, f_main, f_small, idx):
    """Draw the natural language input with typing animation."""
    text = "今天上海天气如何？"
    text_w = int(draw.textlength(text, font=f_main))
    
    # Center the text
    box_w = text_w + PAD * 4
    box_h = 60
    box_x = W // 2 - box_w // 2
    box_y = 160
    
    # Speech bubble style
    dim = tuple(int(c * 0.2) for c in BLUE)
    draw_rounded_rect(draw, [box_x, box_y, box_x + box_w, box_y + box_h], 
                     15, dim, BLUE, width=3)
    
    # Typing animation effect
    if idx <= 15:
        t = idx / 15
        n = max(1, int(len(text) * t))
        partial_text = text[:n]
    else:
        partial_text = text
    
    # Cursor blink
    cursor_visible = idx % 10 < 5 or idx > 15
    display_text = partial_text + ("|" if cursor_visible and idx <= 15 else "")
    
    draw.text((box_x + PAD * 2, box_y + PAD + 8), display_text, font=f_main, fill=TEXT)
    
    # Label
    label = "自然语言输入"
    label_w = int(draw.textlength(label, font=f_small))
    draw.text((W // 2 - label_w // 2, box_y - GAP_LG), label, font=f_small, fill=MUTED)


def draw_json_request(draw, f_main, f_small, f_tiny, idx, phase_start):
    """Draw the JSON request with field-by-field animation."""
    phase_idx = idx - phase_start
    
    # JSON structure to animate
    json_lines = [
        ("{", MUTED, 0),
        ('  "intent": "weather_query"', GREEN, 1),
        ('  "location": "上海"', BLUE, 2),
        ('  "time": "today"', ORANGE, 3),
        ('  "language": "zh"', PURPLE, 4),
        ("}", MUTED, 5),
    ]
    
    # Calculate dimensions
    max_w = max(int(draw.textlength(line, font=f_main)) for line, _, _ in json_lines)
    box_w = max_w + PAD * 4
    box_h = len(json_lines) * 32 + PAD * 2
    box_x = W // 2 - box_w // 2
    box_y = 110
    
    # JSON container box
    dim = tuple(int(c * 0.15) for c in GREEN)
    draw_rounded_rect(draw, [box_x, box_y, box_x + box_w, box_y + box_h],
                     12, dim, GREEN, width=3)
    
    # Draw JSON lines with staggered appearance
    y_offset = box_y + PAD + 8
    for line, color, line_idx in json_lines:
        reveal_start = line_idx * 5
        
        if phase_idx >= reveal_start:
            fade_t = min(1.0, (phase_idx - reveal_start) / 5.0)
            alpha = interpolate(0, 1, fade_t, "ease_out")
            
            text_color = tuple(int(color[c] * alpha + DARK[c] * (1 - alpha)) for c in range(3))
            draw.text((box_x + PAD * 2, y_offset), line, font=f_main, fill=text_color)
            
            # Highlight key parts
            if line_idx == 1 and phase_idx > reveal_start + 8:  # intent
                key = '"intent"'
                kw = int(draw.textlength(key, font=f_main))
                kw_full = int(draw.textlength(line[:line.index(":")], font=f_main))
                highlight_alpha = min(1.0, (phase_idx - reveal_start - 8) / 4.0)
                highlight = tuple(int(GREEN[c] * highlight_alpha * 0.5) for c in range(3))
                draw.rectangle([box_x + PAD * 2, y_offset - 2, 
                              box_x + PAD * 2 + kw_full, y_offset + 22], fill=highlight)
                draw.text((box_x + PAD * 2, y_offset), line, font=f_main, fill=text_color)
        
        y_offset += 32
    
    # Label
    label = "结构化请求 (JSON)"
    label_w = int(draw.textlength(label, font=f_small))
    draw.text((W // 2 - label_w // 2, box_y - GAP_LG), label, font=f_small, fill=GREEN)
    
    # Arrow pointing down
    arrow_y = box_y + box_h + GAP
    arrow_color = tuple(int(c * 0.6) for c in MUTED)
    draw.line([(W // 2, arrow_y), (W // 2, arrow_y + 25)], fill=arrow_color, width=3)
    draw.polygon([(W//2-8, arrow_y+20), (W//2+8, arrow_y+20), (W//2, arrow_y+30)], fill=arrow_color)


def draw_json_response(draw, f_main, f_small, f_tiny, idx, phase_start):
    """Draw the JSON response with field-by-field animation."""
    phase_idx = idx - phase_start
    
    # First show request (static)
    json_lines_req = [
        ("{", MUTED),
        ('  "intent": "weather_query"', GREEN),
        ('  "location": "上海"', BLUE),
        ('  "time": "today"', ORANGE),
        ('  "language": "zh"', PURPLE),
        ("}", MUTED),
    ]
    
    # Calculate dimensions for request (smaller, at top)
    max_w = max(int(draw.textlength(line, font=f_tiny)) for line, _ in json_lines_req)
    box_w_req = max_w + PAD * 3
    box_h_req = len(json_lines_req) * 20 + PAD * 2
    box_x_req = 50
    box_y_req = 100
    
    # Dimmed request box
    dim = tuple(int(c * 0.1) for c in GREEN)
    draw_rounded_rect(draw, [box_x_req, box_y_req, box_x_req + box_w_req, box_y_req + box_h_req],
                     10, dim, tuple(int(c * 0.5) for c in GREEN), width=2)
    
    y_offset = box_y_req + PAD + 4
    for line, color in json_lines_req:
        muted_color = tuple(int(color[c] * 0.5) for c in range(3))
        draw.text((box_x_req + PAD, y_offset), line, font=f_tiny, fill=muted_color)
        y_offset += 20
    
    # Label for request
    label_req = "请求"
    label_req_w = int(draw.textlength(label_req, font=f_tiny))
    draw.text((box_x_req, box_y_req - 20), label_req, font=f_tiny, fill=tuple(int(c * 0.5) for c in GREEN))
    
    # Arrow from request to response
    draw.line([(box_x_req + box_w_req + 10, box_y_req + box_h_req // 2),
               (W // 2 - 60, box_y_req + box_h_req // 2)], 
              fill=tuple(int(c * 0.4) for c in MUTED), width=2)
    draw.polygon([(W//2-65, box_y_req + box_h_req // 2 - 5),
                  (W//2-65, box_y_req + box_h_req // 2 + 5),
                  (W//2-55, box_y_req + box_h_req // 2)],
                 fill=tuple(int(c * 0.4) for c in MUTED))
    
    # Response JSON (main focus)
    json_lines_resp = [
        ("{", MUTED, 0),
        ('  "location": "上海"', BLUE, 1),
        ('  "date": "2026-04-10"', ORANGE, 2),
        ('  "temperature": 24', RED, 3),
        ('  "unit": "celsius"', MUTED, 4),
        ('  "condition": "晴朗"', YELLOW, 5),
        ('  "humidity": "65%"', CYAN, 6),
        ("}", MUTED, 7),
    ]
    
    # Response box
    max_w = max(int(draw.textlength(line, font=f_main)) for line, _, _ in json_lines_resp)
    box_w = max_w + PAD * 4
    box_h = len(json_lines_resp) * 28 + PAD * 2
    box_x = W // 2 - 40
    box_y = 140
    
    dim = tuple(int(c * 0.15) for c in CYAN)
    draw_rounded_rect(draw, [box_x, box_y, box_x + box_w, box_y + box_h],
                     12, dim, CYAN, width=3)
    
    # Draw response lines with staggered appearance
    y_offset = box_y + PAD + 8
    for line, color, line_idx in json_lines_resp:
        reveal_start = line_idx * 5
        
        if phase_idx >= reveal_start:
            fade_t = min(1.0, (phase_idx - reveal_start) / 5.0)
            alpha = interpolate(0, 1, fade_t, "ease_out")
            
            text_color = tuple(int(color[c] * alpha + DARK[c] * (1 - alpha)) for c in range(3))
            draw.text((box_x + PAD * 2, y_offset), line, font=f_main, fill=text_color)
        
        y_offset += 28
    
    # Label for response
    label_resp = "结构化回复 (JSON)"
    label_resp_w = int(draw.textlength(label_resp, font=f_small))
    draw.text((box_x + box_w // 2 - label_resp_w // 2, box_y - GAP_LG), 
              label_resp, font=f_small, fill=CYAN)


def make_frame(idx: int) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    f_title = get_font(18)
    f_main = get_font(24)
    f_small = get_font(16)
    f_tiny = get_font(12)

    # Static title
    title = "Natural Language → JSON"
    tw = int(draw.textlength(title, font=f_title))
    draw.text((W // 2 - tw // 2, 20), title, font=f_title, fill=MUTED)
    
    sub_title = '自然语言 "今天上海天气如何" → 结构化JSON'
    stw = int(draw.textlength(sub_title, font=f_tiny))
    draw.text((W // 2 - stw // 2, 45), sub_title, font=f_tiny, fill=tuple(int(c*0.7) for c in MUTED))

    # ── Phase 1 (0-24): Natural language input ────────────────────────────────
    if idx < 25:
        draw_natural_language_input(draw, f_main, f_small, idx)

    # ── Phase 2 (25-44): PAUSE on natural language ────────────────────────────
    elif idx < 45:
        draw_natural_language_input(draw, f_main, f_small, 25)

    # ── Phase 3 (45-79): Convert to JSON request ──────────────────────────────
    elif idx < 80:
        draw_json_request(draw, f_main, f_small, f_tiny, idx, 45)

    # ── Phase 4 (80-99): PAUSE on JSON request ────────────────────────────────
    elif idx < 100:
        draw_json_request(draw, f_main, f_small, f_tiny, 99, 45)

    # ── Phase 5 (100-144): Generate JSON response ─────────────────────────────
    elif idx < 145:
        draw_json_response(draw, f_main, f_small, f_tiny, idx, 100)

    # ── Phase 6 (145-194): ENDING PAUSE on full flow ──────────────────────────
    else:
        draw_json_response(draw, f_main, f_small, f_tiny, 144, 100)
        
        # Final insight
        pulse = math.sin(idx * 0.15) * 0.3 + 0.7
        insight_color = tuple(int(YELLOW[c] * pulse + BG[c] * (1 - pulse)) for c in range(3))
        
        insight = "自然语言理解 → 结构化API调用"
        iw = int(draw.textlength(insight, font=f_small))
        draw.text((W // 2 - iw // 2, 420), insight, font=f_small, fill=insight_color)

    return img


def main():
    os.makedirs("docs/coursewares/week1/imgs", exist_ok=True)
    builder = GIFBuilder(width=W, height=H, fps=FPS)

    # Main animation: 195 frames
    for i in range(195):
        builder.add_frame(make_frame(i))

    output_path = "docs/coursewares/week1/imgs/gif_text_to_json.gif"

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

    size = os.path.getsize(output_path)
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
