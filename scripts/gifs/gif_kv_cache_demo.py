#!/usr/bin/env python3
"""
KV Cache 机制演示动画
展示模型如何缓存前面 token 的向量表示，避免重复计算
"""

import sys
from pathlib import Path

_GIFS_DIR = Path(__file__).resolve().parent
if str(_GIFS_DIR) not in sys.path:
    sys.path.insert(0, str(_GIFS_DIR))

from gif_env import ensure_skill_core, find_font  # noqa: E402

ensure_skill_core()

from PIL import Image, ImageDraw, ImageFont
from core.gif_builder import GIFBuilder
from core.easing import interpolate
from core.frame_composer import create_gradient_background
import math

# Configuration
WIDTH, HEIGHT = 480, 480
FPS = 15
TOTAL_FRAMES = 165  # ~11 seconds

# Colors
BG_TOP = (245, 247, 250)
BG_BOTTOM = (230, 235, 240)
TEXT_DARK = (40, 44, 52)
TEXT_MUTED = (100, 108, 118)
CACHE_COLOR = (76, 175, 80)      # Green for cached
COMPUTE_COLOR = (255, 152, 0)    # Orange for computing
INPUT_BG = (255, 255, 255)
CACHE_BG = (232, 245, 233)       # Light green background
ARROW_COLOR = (66, 133, 244)
CACHE_BOX_COLOR = (76, 175, 80, 180)

# Animation phases
PHASE_START = 0
PHASE_SHOW_INPUT = 45      # 3s: show input
PHASE_FIRST_TOKEN = 60     # 4s: first token generated & cached
PHASE_SECOND_TOKEN = 75    # 5s: second token generated & cached
PHASE_THIRD_TOKEN = 90     # 6s: third token generated & cached
PHASE_SHOW_CACHE = 105     # 7s: highlight cache mechanism
PHASE_NEW_INPUT = 120      # 8s: show new token coming
PHASE_REUSE_CACHE = 135    # 9s: show cache being reused
PHASE_END = 165            # 11s: end

def load_fonts():
    """Load fonts for Chinese text."""
    return {
        'title': find_font(24, chinese=True),
        'subtitle': find_font(16, chinese=True),
        'token': find_font(20, chinese=True),
        'label': find_font(14, chinese=True),
        'cache': find_font(12, chinese=True),
    }

def draw_rounded_rect(draw, xy, radius, fill, outline=None, width=2):
    """Draw rounded rectangle"""
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)

def draw_token_box(draw, x, y, text, fonts, cached=False, computing=False, highlight=False):
    """Draw a token box with optional cache/computing indicators"""
    box_w, box_h = 60, 50
    
    # Determine colors
    if cached:
        bg_color = CACHE_BG
        border_color = CACHE_COLOR
        text_color = CACHE_COLOR
    elif computing:
        bg_color = (255, 243, 224)  # Light orange
        border_color = COMPUTE_COLOR
        text_color = COMPUTE_COLOR
    else:
        bg_color = INPUT_BG
        border_color = (200, 200, 200)
        text_color = TEXT_DARK
    
    # Draw box with highlight effect
    if highlight:
        # Glow effect
        for i in range(3, 0, -1):
            glow_color = (76, 175, 80, 80 - i * 20)
            draw.rounded_rectangle(
                [x-i, y-i, x+box_w+i, y+box_h+i],
                radius=8,
                outline=(180, 220, 180),
                width=2
            )
    
    draw.rounded_rectangle(
        [x, y, x+box_w, y+box_h],
        radius=6,
        fill=bg_color,
        outline=border_color,
        width=3 if highlight else 2
    )
    
    # Draw token text
    bbox = draw.textbbox((0, 0), text, font=fonts['token'])
    text_w = bbox[2] - bbox[0]
    text_x = x + (box_w - text_w) // 2
    text_y = y + 12
    draw.text((text_x, text_y), text, fill=text_color, font=fonts['token'])
    
    # Draw cache indicator
    if cached:
        cache_text = "已缓存"
        bbox = draw.textbbox((0, 0), cache_text, font=fonts['cache'])
        cache_w = bbox[2] - bbox[0]
        cache_x = x + (box_w - cache_w) // 2
        draw.text((cache_x, y + 32), cache_text, fill=CACHE_COLOR, font=fonts['cache'])
    
    return box_w, box_h

def draw_cache_storage(draw, x, y, count, fonts):
    """Draw cache storage visualization"""
    # Draw storage box
    box_w, box_h = 140, 100
    
    # Draw cache container with rounded corners
    draw.rounded_rectangle(
        [x, y, x+box_w, y+box_h],
        radius=10,
        fill=(245, 250, 245),
        outline=CACHE_COLOR,
        width=3
    )
    
    # Title
    title = "KV Cache"
    bbox = draw.textbbox((0, 0), title, font=fonts['label'])
    title_w = bbox[2] - bbox[0]
    draw.text((x + (box_w - title_w)//2, y + 8), title, fill=CACHE_COLOR, font=fonts['label'])
    
    # Draw stored KV pairs as small boxes
    kv_size = 22
    start_x = x + 15
    start_y = y + 35
    
    for i in range(min(count, 4)):
        row = i // 2
        col = i % 2
        kv_x = start_x + col * (kv_size + 8)
        kv_y = start_y + row * (kv_size + 8)
        
        # KV pair box
        draw.rounded_rectangle(
            [kv_x, kv_y, kv_x+kv_size, kv_y+kv_size],
            radius=4,
            fill=CACHE_COLOR,
            outline=(60, 140, 60),
            width=1
        )
        
        # K and V labels
        draw.text((kv_x + 3, kv_y + 2), "K", fill=(255, 255, 255), font=fonts['cache'])
        draw.text((kv_x + 12, kv_y + 10), "V", fill=(255, 255, 255), font=fonts['cache'])
    
    if count > 0:
        count_text = f"×{count}"
        draw.text((x + box_w - 35, y + 70), count_text, fill=CACHE_COLOR, font=fonts['label'])
    
    return box_w, box_h

def draw_arrow(draw, x1, y1, x2, y2, color=ARROW_COLOR, width=3, progress=1.0):
    """Draw arrow with optional progress animation"""
    if progress <= 0:
        return
    
    # Calculate end point based on progress
    dx = x2 - x1
    dy = y2 - y1
    end_x = x1 + dx * progress
    end_y = y1 + dy * progress
    
    # Draw line
    draw.line([(x1, y1), (end_x, end_y)], fill=color, width=width)
    
    if progress >= 1.0:
        # Draw arrowhead
        angle = math.atan2(dy, dx)
        arrow_len = 10
        arrow_angle = 0.5
        
        x3 = end_x - arrow_len * math.cos(angle - arrow_angle)
        y3 = end_y - arrow_len * math.sin(angle - arrow_angle)
        x4 = end_x - arrow_len * math.cos(angle + arrow_angle)
        y4 = end_y - arrow_len * math.sin(angle + arrow_angle)
        
        draw.polygon([(end_x, end_y), (x3, y3), (x4, y4)], fill=color)

def draw_compute_indicator(draw, x, y, progress):
    """Draw computing indicator (spinning dots)"""
    radius = 15
    for i in range(4):
        angle = (progress * 2 * math.pi + i * math.pi / 2) % (2 * math.pi)
        dot_x = x + radius * math.cos(angle)
        dot_y = y + radius * math.sin(angle)
        size = 3 + int(3 * abs(math.sin(angle)))
        draw.ellipse([dot_x-size, dot_y-size, dot_x+size, dot_y+size], fill=COMPUTE_COLOR)

def draw_reuse_arrow(draw, x1, y1, x2, y2, progress):
    """Draw curved arrow showing cache reuse"""
    if progress <= 0:
        return
    
    # Draw curved path
    mid_x = (x1 + x2) // 2
    mid_y = min(y1, y2) - 30
    
    # Draw as segments for animation
    segments = 20
    for i in range(int(segments * progress)):
        t1 = i / segments
        t2 = (i + 1) / segments
        
        # Quadratic bezier
        def bezier(t):
            return ((1-t)**2 * x1 + 2*(1-t)*t * mid_x + t**2 * x2,
                    (1-t)**2 * y1 + 2*(1-t)*t * mid_y + t**2 * y2)
        
        px1, py1 = bezier(t1)
        px2, py2 = bezier(t2)
        
        draw.line([(px1, py1), (px2, py2)], fill=CACHE_COLOR, width=4)
    
    if progress >= 1.0:
        # Draw arrowhead at end
        t = 0.95
        px, py = bezier(t)
        angle = math.atan2(y2 - py, x2 - px)
        arrow_len = 10
        arrow_angle = 0.5
        
        x3 = x2 - arrow_len * math.cos(angle - arrow_angle)
        y3 = y2 - arrow_len * math.sin(angle - arrow_angle)
        x4 = x2 - arrow_len * math.cos(angle + arrow_angle)
        y4 = y2 - arrow_len * math.sin(angle + arrow_angle)
        
        draw.polygon([(x2, y2), (x3, y3), (x4, y4)], fill=CACHE_COLOR)

def render_frame(frame_idx, fonts):
    """Render a single frame"""
    # Create gradient background
    frame = create_gradient_background(WIDTH, HEIGHT, BG_TOP, BG_BOTTOM)
    draw = ImageDraw.Draw(frame)
    
    # ===== Title =====
    title = "KV Cache 机制"
    bbox = draw.textbbox((0, 0), title, font=fonts['title'])
    title_w = bbox[2] - bbox[0]
    draw.text(((WIDTH - title_w) // 2, 25), title, fill=TEXT_DARK, font=fonts['title'])
    
    # ===== Subtitle =====
    subtitle = "缓存向量表示，避免重复计算"
    bbox = draw.textbbox((0, 0), subtitle, font=fonts['subtitle'])
    subtitle_w = bbox[2] - bbox[0]
    draw.text(((WIDTH - subtitle_w) // 2, 55), subtitle, fill=TEXT_MUTED, font=fonts['subtitle'])
    
    # ===== Input Section =====
    input_y = 100
    input_label = "输入文本"
    draw.text((50, input_y), input_label, fill=TEXT_MUTED, font=fonts['label'])
    
    # Input box
    input_text = "今天天气真不错"
    bbox = draw.textbbox((0, 0), input_text, font=fonts['token'])
    text_w = bbox[2] - bbox[0]
    box_w = text_w + 40
    box_h = 50
    
    draw.rounded_rectangle(
        [50, input_y + 25, 50 + box_w, input_y + 25 + box_h],
        radius=8,
        fill=INPUT_BG,
        outline=(200, 200, 200),
        width=2
    )
    draw.text((50 + 20, input_y + 38), input_text, fill=TEXT_DARK, font=fonts['token'])
    
    # ===== Generated Tokens Section =====
    tokens_y = 200
    tokens_label = "生成过程"
    draw.text((50, tokens_y - 30), tokens_label, fill=TEXT_MUTED, font=fonts['label'])
    
    # Token positions
    token_x_start = 50
    token_spacing = 75
    
    # Phase-based rendering
    if frame_idx >= PHASE_SHOW_INPUT:
        # Show input text is ready
        pass
    
    # Token 1: "适合" (suitable)
    if frame_idx >= PHASE_FIRST_TOKEN:
        token1_x = token_x_start
        cached = frame_idx >= PHASE_FIRST_TOKEN + 5
        computing = PHASE_FIRST_TOKEN <= frame_idx < PHASE_FIRST_TOKEN + 5
        highlight = PHASE_SHOW_CACHE <= frame_idx < PHASE_SHOW_CACHE + 15
        
        if computing:
            draw_compute_indicator(draw, token1_x + 30, tokens_y + 25, 
                                 (frame_idx - PHASE_FIRST_TOKEN) / 5)
        
        draw_token_box(draw, token1_x, tokens_y, "适合", fonts, 
                      cached=cached, computing=computing, highlight=highlight)
        
        if cached and frame_idx >= PHASE_SHOW_CACHE:
            # Draw arrow to cache
            draw_arrow(draw, token1_x + 30, tokens_y + 50, 380, 260, 
                      CACHE_COLOR, 3, min(1.0, (frame_idx - PHASE_SHOW_CACHE) / 10))
    
    # Token 2: "出去" (go out)
    if frame_idx >= PHASE_SECOND_TOKEN:
        token2_x = token_x_start + token_spacing
        cached = frame_idx >= PHASE_SECOND_TOKEN + 5
        computing = PHASE_SECOND_TOKEN <= frame_idx < PHASE_SECOND_TOKEN + 5
        highlight = PHASE_SHOW_CACHE + 5 <= frame_idx < PHASE_SHOW_CACHE + 20
        
        if computing:
            draw_compute_indicator(draw, token2_x + 30, tokens_y + 25, 
                                 (frame_idx - PHASE_SECOND_TOKEN) / 5)
        
        draw_token_box(draw, token2_x, tokens_y, "出去", fonts,
                      cached=cached, computing=computing, highlight=highlight)
        
        if cached and frame_idx >= PHASE_SHOW_CACHE + 5:
            draw_arrow(draw, token2_x + 30, tokens_y + 50, 400, 280, 
                      CACHE_COLOR, 3, min(1.0, (frame_idx - PHASE_SHOW_CACHE - 5) / 10))
    
    # Token 3: "散步" (walk)
    if frame_idx >= PHASE_THIRD_TOKEN:
        token3_x = token_x_start + token_spacing * 2
        cached = frame_idx >= PHASE_THIRD_TOKEN + 5
        computing = PHASE_THIRD_TOKEN <= frame_idx < PHASE_THIRD_TOKEN + 5
        highlight = PHASE_SHOW_CACHE + 10 <= frame_idx < PHASE_SHOW_CACHE + 25
        
        if computing:
            draw_compute_indicator(draw, token3_x + 30, tokens_y + 25, 
                                 (frame_idx - PHASE_THIRD_TOKEN) / 5)
        
        draw_token_box(draw, token3_x, tokens_y, "散步", fonts,
                      cached=cached, computing=computing, highlight=highlight)
        
        if cached and frame_idx >= PHASE_SHOW_CACHE + 10:
            draw_arrow(draw, token3_x + 30, tokens_y + 50, 420, 300, 
                      CACHE_COLOR, 3, min(1.0, (frame_idx - PHASE_SHOW_CACHE - 10) / 10))
    
    # ===== Cache Storage Section =====
    cache_x = 320
    cache_y = 240
    
    if frame_idx >= PHASE_SHOW_CACHE:
        # Calculate how many tokens are cached
        cache_count = min(3, max(0, (frame_idx - PHASE_FIRST_TOKEN - 5) // 15 + 1))
        
        # Animate cache box appearance
        if PHASE_SHOW_CACHE <= frame_idx < PHASE_SHOW_CACHE + 10:
            alpha = (frame_idx - PHASE_SHOW_CACHE) / 10
            # Draw with fade-in effect
            draw_cache_storage(draw, cache_x, cache_y, cache_count, fonts)
        else:
            draw_cache_storage(draw, cache_x, cache_y, cache_count, fonts)
    
    # ===== New Token Section (showing cache reuse) =====
    if frame_idx >= PHASE_NEW_INPUT:
        new_y = 360
        
        # Label
        label = "新输入"
        draw.text((50, new_y - 25), label, fill=TEXT_MUTED, font=fonts['label'])
        
        # New token box
        new_token_x = 50
        computing = PHASE_NEW_INPUT <= frame_idx < PHASE_NEW_INPUT + 10
        
        if computing:
            progress = (frame_idx - PHASE_NEW_INPUT) / 10
            draw_compute_indicator(draw, new_token_x + 30, new_y + 25, progress)
            draw_token_box(draw, new_token_x, new_y, "！", fonts, computing=True)
        else:
            draw_token_box(draw, new_token_x, new_y, "！", fonts, cached=True)
        
        # Draw "only compute new" indicator
        if frame_idx >= PHASE_NEW_INPUT + 5:
            only_text = "仅计算新词"
            bbox = draw.textbbox((0, 0), only_text, font=fonts['label'])
            text_w = bbox[2] - bbox[0]
            
            alpha = min(1.0, (frame_idx - PHASE_NEW_INPUT - 5) / 10)
            color = (int(255 * alpha), int(152 * alpha), 0)
            draw.text((new_token_x + 70, new_y + 15), only_text, fill=color, font=fonts['label'])
    
    # ===== Reuse Arrow =====
    if frame_idx >= PHASE_REUSE_CACHE:
        # Draw arrow from cache back to generation
        progress = min(1.0, (frame_idx - PHASE_REUSE_CACHE) / 15)
        draw_reuse_arrow(draw, 380, 280, 280, 225, progress)
        
        # Label
        if progress >= 1.0:
            label = "直接复用缓存"
            bbox = draw.textbbox((0, 0), label, font=fonts['label'])
            text_w = bbox[2] - bbox[0]
            draw.text((320, 210), label, fill=CACHE_COLOR, font=fonts['label'])
    
    # ===== Speed indicator =====
    if frame_idx >= PHASE_END - 15:
        speed_text = "⚡ 速度提升"
        bbox = draw.textbbox((0, 0), speed_text, font=fonts['subtitle'])
        text_w = bbox[2] - bbox[0]
        alpha = min(1.0, (frame_idx - (PHASE_END - 15)) / 10)
        
        # Draw with glow
        for offset in range(3, 0, -1):
            glow_alpha = int(100 * alpha / offset)
            glow_color = (76, 175, 80, glow_alpha)
            draw.text(((WIDTH - text_w) // 2 + offset, 425 + offset), 
                     speed_text, fill=(180, 220, 180), font=fonts['subtitle'])
        
        draw.text(((WIDTH - text_w) // 2, 425), speed_text, fill=CACHE_COLOR, font=fonts['subtitle'])
    
    return frame

def main():
    fonts = load_fonts()
    builder = GIFBuilder(width=WIDTH, height=HEIGHT, fps=FPS)
    
    print(f"Generating {TOTAL_FRAMES} frames...")
    
    for i in range(TOTAL_FRAMES):
        frame = render_frame(i, fonts)
        builder.add_frame(frame)
        
        if (i + 1) % 30 == 0:
            print(f"  Frame {i + 1}/{TOTAL_FRAMES}")
    
    # Save with optimization
    output_path = 'docs/gifs/gif_kv_cache_demo.gif'
    builder.save(output_path, num_colors=128, optimize_for_emoji=False)
    print(f"\nSaved to {output_path}")
    
    # Validate
    from core.validators import validate_gif
    passes, info = validate_gif(output_path, is_emoji=False, verbose=True)
    print(f"\nValidation: {'PASS' if passes else 'FAIL'}")
    for key, value in info.items():
        print(f"  {key}: {value}")

if __name__ == '__main__':
    main()
