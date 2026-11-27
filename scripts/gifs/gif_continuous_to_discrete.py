"""
GIF — Continuous Fuzzy Signal → Discrete Precise Signal
展示大模型如何将连续模糊的自然语言转化为离散精确的代码

Concept:
- 连续模糊信号: 自然语言Prompt (波浪形、渐变、模糊边界)
- 离散精确信号: 计算机代码 (块状、精确、结构化)

Canvas: 480×480, 15fps, ~180 frames (~12s total, with 3s ending pause)

Phases:
  0-24    模糊的自然语言波浪浮现 (连续信号)
  25-44   PAUSE - 展示自然语言输入状态
  45-74   转换过程: 波浪被"采样"成离散点，逐渐结构化
  75-104  PAUSE - 中间转换态
  105-149 离散代码块组装完成
  150-179 ENDING PAUSE - 展示最终精确代码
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
TEXT     = (230, 230, 240)
MUTED    = (100, 100, 120)
DIM_BG   = (30,  30,  45)

W, H = 480, 480
FPS  = 15

# Padding constants
PAD = 12
GAP = 16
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


def draw_wave_pattern(draw, y_base, amplitude, frequency, phase, color, width=2):
    """Draw a smooth sine wave representing continuous signal."""
    points = []
    for x in range(60, W - 60, 2):
        t = (x - 60) / (W - 120)
        y = y_base + math.sin(t * frequency * 2 * math.pi + phase) * amplitude
        points.append((x, int(y)))
    
    if len(points) > 1:
        for i in range(len(points) - 1):
            alpha = 0.3 + 0.7 * math.sin(i / len(points) * math.pi)
            wave_color = tuple(int(c * alpha) for c in color)
            draw.line([points[i], points[i+1]], fill=wave_color, width=width)


def draw_fuzzy_text_box(draw, f_main, f_small, idx, phase_start):
    """Draw a fuzzy, wavy natural language input representation."""
    phase_idx = idx - phase_start
    
    # Base area for the fuzzy signal
    box_y = 140
    box_h = 100
    
    # Multiple overlapping waves representing the "fuzzy" nature of natural language
    waves = [
        (box_y + 30, 15, 3, 0, BLUE),
        (box_y + 50, 12, 4, math.pi/4, CYAN),
        (box_y + 70, 10, 5, math.pi/2, PURPLE),
    ]
    
    # Wave animation
    time_offset = idx * 0.15
    
    for y_base, amp, freq, phase_offset, color in waves:
        draw_wave_pattern(draw, y_base, amp, freq, phase_offset + time_offset, 
                         color, width=3)
    
    # Fuzzy glow effect around text
    text = "自然语言 Prompt"
    text_w = int(draw.textlength(text, font=f_main))
    text_x = W // 2 - text_w // 2
    text_y = box_y + box_h // 2 - 18
    
    # Multiple blurred layers for "fuzzy" appearance
    for i in range(5):
        alpha = 0.1 - i * 0.015
        glow_color = tuple(int(255 * alpha) for _ in range(3))
        offset = i * 3
        draw.text((text_x - offset, text_y), text, font=f_main, fill=glow_color)
        draw.text((text_x + offset, text_y), text, font=f_main, fill=glow_color)
    
    # Main text
    draw.text((text_x, text_y), text, font=f_main, fill=TEXT)
    
    # Label
    label = "连续模糊信号 (Continuous)"
    label_w = int(draw.textlength(label, font=f_small))
    draw.text((W // 2 - label_w // 2, box_y - GAP_LG), label, font=f_small, fill=MUTED)


def draw_sampling_animation(draw, f_main, f_small, idx, phase_start):
    """Draw the sampling/conversion process from continuous to discrete."""
    phase_idx = idx - phase_start
    t = min(1.0, phase_idx / 29)
    eased_t = interpolate(0, 1, t, "ease_in_out")
    
    box_y = 140
    box_h = 100
    
    # Background waves fading out
    wave_alpha = 1.0 - eased_t
    if wave_alpha > 0:
        waves = [
            (box_y + 30, 15, 3, 0, BLUE),
            (box_y + 50, 12, 4, math.pi/4, CYAN),
            (box_y + 70, 10, 5, math.pi/2, PURPLE),
        ]
        time_offset = (45 + phase_idx) * 0.15
        for y_base, amp, freq, phase_offset, color in waves:
            faded_color = tuple(int(c * wave_alpha * 0.5) for c in color)
            draw_wave_pattern(draw, y_base, amp, freq, phase_offset + time_offset, 
                            faded_color, width=2)
    
    # Sampling dots appearing along the waves
    num_samples = int(8 * eased_t)
    sample_positions = []
    
    for i in range(num_samples):
        sample_t = i / 7  # 0 to 1
        x = 80 + int(sample_t * (W - 160))
        
        # Calculate y based on the wave function
        wave_y = box_y + 50 + math.sin(sample_t * 4 * 2 * math.pi + math.pi/4) * 12
        
        # Dot falls down and becomes more structured
        target_y = 320
        current_y = int(interpolate(wave_y, target_y, eased_t, "ease_out"))
        
        sample_positions.append((x, current_y, sample_t))
        
        # Draw falling dot with trail
        trail_alpha = 0.4 * (1 - eased_t)
        for j in range(5):
            trail_y = current_y - j * 8
            if trail_y > wave_y:
                alpha = trail_alpha * (1 - j/5)
                trail_color = tuple(int(CYAN[c] * alpha) for c in range(3))
                draw.ellipse([x-2, trail_y-2, x+2, trail_y+2], fill=trail_color)
        
        # Main dot
        dot_size = int(interpolate(6, 10, eased_t, "ease_out"))
        glow_size = dot_size + 4
        glow = tuple(int(c * 0.4) for c in CYAN)
        draw.ellipse([x-glow_size, current_y-glow_size, x+glow_size, current_y+glow_size], fill=glow)
        draw.ellipse([x-dot_size, current_y-dot_size, x+dot_size, current_y+dot_size], fill=CYAN)
    
    # Original text fading
    text = "自然语言 Prompt"
    text_w = int(draw.textlength(text, font=f_main))
    text_x = W // 2 - text_w // 2
    text_y = box_y + box_h // 2 - 18
    text_alpha = 1.0 - eased_t
    text_color = tuple(int(TEXT[c] * text_alpha + BG[c] * (1 - text_alpha)) for c in range(3))
    draw.text((text_x, text_y), text, font=f_main, fill=text_color)
    
    # Labels
    label_top = "连续信号采样中..."
    label_w = int(draw.textlength(label_top, font=f_small))
    draw.text((W // 2 - label_w // 2, box_y - GAP_LG), label_top, font=f_small, fill=ORANGE)
    
    if t > 0.5:
        label_bottom = "转化为离散表示"
        label_bottom_w = int(draw.textlength(label_bottom, font=f_small))
        fade_in = (t - 0.5) / 0.5
        label_color = tuple(int(GREEN[c] * fade_in + MUTED[c] * (1 - fade_in)) for c in range(3))
        draw.text((W // 2 - label_bottom_w // 2, 360), label_bottom, font=f_small, fill=label_color)


def draw_discrete_code_blocks(draw, f_main, f_small, idx, phase_start):
    """Draw the final discrete, precise code representation."""
    phase_idx = idx - phase_start
    
    # Code blocks representing discrete, precise signal
    code_blocks = [
        ("def", GREEN, "keyword"),
        ("generate_", BLUE, "function"),
        ("response", BLUE, "function"),
        ("(", MUTED, "punct"),
        ("prompt", ORANGE, "param"),
        (")", MUTED, "punct"),
        (":", MUTED, "punct"),
    ]
    
    second_line = [
        ("    return", GREEN, "keyword"),
        (" model", BLUE, "object"),
        (".", MUTED, "punct"),
        ("process", YELLOW, "method"),
        ("(", MUTED, "punct"),
        ("prompt", ORANGE, "param"),
        (")", MUTED, "punct"),
    ]
    
    # Calculate layout
    block_h = 36
    line_gap = 12
    
    # First line
    total_w_1 = sum(int(draw.textlength(b[0], font=f_main)) + PAD for b in code_blocks) - PAD
    x = W // 2 - total_w_1 // 2
    y = 180
    
    for i, (text, color, typ) in enumerate(code_blocks):
        reveal_start = i * 5
        
        if phase_idx >= reveal_start:
            fade_t = min(1.0, (phase_idx - reveal_start) / 5.0)
            alpha = interpolate(0, 1, fade_t, "ease_out")
            
            text_w = int(draw.textlength(text, font=f_main))
            block_w = text_w + PAD
            
            # Discrete block background
            dim_color = tuple(int(c * 0.15 * alpha) for c in color)
            border_color = tuple(int(c * alpha) for c in color)
            text_color = tuple(int(TEXT[c] * alpha + BG[c] * (1 - alpha)) for c in range(3))
            
            draw_rounded_rect(draw, [x, y, x + block_w, y + block_h], 6, 
                            dim_color, border_color, width=2)
            draw.text((x + PAD//2, y + 6), text, font=f_main, fill=text_color)
            
            # Connection line to next block
            if i < len(code_blocks) - 1 and phase_idx > reveal_start + 8:
                conn_alpha = min(1.0, (phase_idx - reveal_start - 8) / 4.0)
                conn_color = tuple(int(MUTED[c] * conn_alpha + BG[c] * (1 - conn_alpha)) for c in range(3))
                draw.line([(x + block_w, y + block_h//2), (x + block_w + PAD, y + block_h//2)], 
                         fill=conn_color, width=2)
        
        x += int(draw.textlength(text, font=f_main)) + PAD
    
    # Second line
    if phase_idx > 20:
        line2_t = min(1.0, (phase_idx - 20) / 15.0)
        
        total_w_2 = sum(int(draw.textlength(b[0], font=f_main)) + PAD for b in second_line) - PAD
        x = W // 2 - total_w_2 // 2 + 30  # Indented
        y = 180 + block_h + line_gap
        
        for i, (text, color, typ) in enumerate(second_line):
            reveal_start = 20 + i * 4
            
            if phase_idx >= reveal_start:
                fade_t = min(1.0, (phase_idx - reveal_start) / 5.0)
                alpha = interpolate(0, 1, fade_t, "ease_out") * line2_t
                
                text_w = int(draw.textlength(text, font=f_main))
                block_w = text_w + PAD
                
                dim_color = tuple(int(c * 0.15 * alpha) for c in color)
                border_color = tuple(int(c * alpha) for c in color)
                text_color = tuple(int(TEXT[c] * alpha + BG[c] * (1 - alpha)) for c in range(3))
                
                draw_rounded_rect(draw, [x, y, x + block_w, y + block_h], 6,
                                dim_color, border_color, width=2)
                draw.text((x + PAD//2, y + 6), text, font=f_main, fill=text_color)
            
            x += int(draw.textlength(text, font=f_main)) + PAD
    
    # Labels
    label = "离散精确信号 (Discrete)"
    label_w = int(draw.textlength(label, font=f_small))
    draw.text((W // 2 - label_w // 2, 140), label, font=f_small, fill=GREEN)
    
    # Key insight
    if phase_idx > 35:
        insight_t = min(1.0, (phase_idx - 35) / 10.0)
        insight_alpha = interpolate(0, 1, insight_t, "ease_out")
        insight_color = tuple(int(YELLOW[c] * insight_alpha + BG[c] * (1 - insight_alpha)) for c in range(3))
        
        insight = "自然语言 → 结构化代码"
        iw = int(draw.textlength(insight, font=f_small))
        draw.text((W // 2 - iw // 2, 300), insight, font=f_small, fill=insight_color)
        
        insight2 = "模糊意图 → 精确执行"
        iw2 = int(draw.textlength(insight2, font=f_small))
        draw.text((W // 2 - iw2 // 2, 325), insight2, font=f_small, fill=insight_color)


def make_frame(idx: int) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    f_title = get_font(18)
    f_main = get_font(28)
    f_small = get_font(16)
    f_tiny = get_font(12)

    # Static title
    title = "Continuous → Discrete Signal Transformation"
    tw = int(draw.textlength(title, font=f_title))
    draw.text((W // 2 - tw // 2, 25), title, font=f_title, fill=MUTED)
    
    sub_title = "连续模糊信号 → 离散精确信号"
    stw = int(draw.textlength(sub_title, font=f_small))
    draw.text((W // 2 - stw // 2, 50), sub_title, font=f_small, fill=tuple(int(c*0.7) for c in MUTED))

    # ── Phase 1 (0-24): Fuzzy natural language appears ────────────────────────
    if idx < 25:
        t = idx / 24
        fade = interpolate(0, 1, t, "ease_out")
        
        # Fade in the fuzzy signal visualization
        box_y = 140
        box_h = 100
        
        # Multiple overlapping waves
        waves = [
            (box_y + 30, 15, 3, 0, BLUE),
            (box_y + 50, 12, 4, math.pi/4, CYAN),
            (box_y + 70, 10, 5, math.pi/2, PURPLE),
        ]
        
        time_offset = idx * 0.15
        for y_base, amp, freq, phase_offset, color in waves:
            wave_color = tuple(int(c * fade * 0.7) for c in color)
            draw_wave_pattern(draw, y_base, amp, freq, phase_offset + time_offset,
                            wave_color, width=3)
        
        # Text with fuzzy glow
        text = "自然语言 Prompt"
        text_w = int(draw.textlength(text, font=f_main))
        text_x = W // 2 - text_w // 2
        text_y = box_y + box_h // 2 - 18
        
        for i in range(5):
            alpha = (0.1 - i * 0.015) * fade
            glow_color = tuple(int(255 * alpha) for _ in range(3))
            offset = i * 3
            draw.text((text_x - offset, text_y), text, font=f_main, fill=glow_color)
            draw.text((text_x + offset, text_y), text, font=f_main, fill=glow_color)
        
        text_color = tuple(int(TEXT[c] * fade + BG[c] * (1 - fade)) for c in range(3))
        draw.text((text_x, text_y), text, font=f_main, fill=text_color)
        
        # Label
        if t > 0.6:
            label_fade = (t - 0.6) / 0.4
            label_color = tuple(int(MUTED[c] * label_fade + BG[c] * (1 - label_fade)) for c in range(3))
            label = "连续模糊信号 (Continuous)"
            label_w = int(draw.textlength(label, font=f_small))
            draw.text((W // 2 - label_w // 2, box_y - GAP_LG), label, font=f_small, fill=label_color)

    # ── Phase 2 (25-44): PAUSE on fuzzy signal ────────────────────────────────
    elif idx < 45:
        draw_fuzzy_text_box(draw, f_main, f_small, idx, 0)

    # ── Phase 3 (45-74): Sampling/conversion process ──────────────────────────
    elif idx < 75:
        draw_sampling_animation(draw, f_main, f_small, idx, 45)

    # ── Phase 4 (75-104): PAUSE on conversion ─────────────────────────────────
    elif idx < 105:
        # Show intermediate state
        draw_sampling_animation(draw, f_main, f_small, 74, 45)

    # ── Phase 5 (105-149): Discrete code blocks form ──────────────────────────
    elif idx < 150:
        draw_discrete_code_blocks(draw, f_main, f_small, idx, 105)

    # ── Phase 6 (150-179): ENDING PAUSE on final discrete code ────────────────
    else:
        draw_discrete_code_blocks(draw, f_main, f_small, 149, 105)
        
        # Final emphasis pulse
        pulse = math.sin(idx * 0.2) * 0.3 + 0.7
        insight_color = tuple(int(YELLOW[c] * pulse + BG[c] * (1 - pulse)) for c in range(3))
        
        insight = "自然语言 → 结构化代码"
        iw = int(draw.textlength(insight, font=f_small))
        draw.text((W // 2 - iw // 2, 300), insight, font=f_small, fill=insight_color)
        
        insight2 = "模糊意图 → 精确执行"
        iw2 = int(draw.textlength(insight2, font=f_small))
        draw.text((W // 2 - iw2 // 2, 325), insight2, font=f_small, fill=insight_color)

    return img


def main():
    os.makedirs("docs/gifs", exist_ok=True)
    builder = GIFBuilder(width=W, height=H, fps=FPS)

    # Main animation: 180 frames
    for i in range(180):
        builder.add_frame(make_frame(i))

    output_path = "docs/gifs/gif_continuous_to_discrete.gif"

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
