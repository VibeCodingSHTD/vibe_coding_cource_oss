"""
Decoding Process Demo GIF - v3
清晰展示: 每次生成的 token 如何飞入 Context 成为下一次预测的输入

Canvas: 480x480, 15fps, 186 frames (~12.4s with 3s pause at end)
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
BG        = (15,  15,  25)
BLUE      = (64,  150, 255)
ORANGE    = (255, 160, 50)
GREEN     = (80,  220, 130)
RED       = (255, 90, 90)
TEXT      = (230, 230, 240)
MUTED     = (100, 100, 120)
DARK_BOX  = (40, 40, 55)
HIGHLIGHT = (255, 220, 100)
ARROW     = (150, 150, 170)

def get_font(size: int) -> ImageFont.FreeTypeFont:
    return find_font(size, chinese=True)

def draw_rounded_rect(draw, xy, radius, fill, outline=None, width=1):
    x1, y1, x2, y2 = xy
    if fill:
        draw.rectangle([x1 + radius, y1, x2 - radius, y2], fill=fill)
        draw.rectangle([x1, y1 + radius, x2, y2 - radius], fill=fill)
        draw.ellipse([x1, y1, x1 + radius * 2, y1 + radius * 2], fill=fill)
        draw.ellipse([x2 - radius * 2, y1, x2, y1 + radius * 2], fill=fill)
        draw.ellipse([x1, y2 - radius * 2, x1 + radius * 2, y2], fill=fill)
        draw.ellipse([x2 - radius * 2, y2 - radius * 2, x2, y2], fill=fill)
    if outline:
        draw.arc([x1, y1, x1 + radius * 2, y1 + radius * 2], 180, 270, fill=outline, width=width)
        draw.arc([x2 - radius * 2, y1, x2, y1 + radius * 2], 270, 360, fill=outline, width=width)
        draw.arc([x1, y2 - radius * 2, x1 + radius * 2, y2], 90, 180, fill=outline, width=width)
        draw.arc([x2 - radius * 2, y2 - radius * 2, x2, y2], 0, 90, fill=outline, width=width)
        draw.line([(x1 + radius, y1), (x2 - radius, y1)], fill=outline, width=width)
        draw.line([(x1 + radius, y2), (x2 - radius, y2)], fill=outline, width=width)
        draw.line([(x1, y1 + radius), (x1, y2 - radius)], fill=outline, width=width)
        draw.line([(x2, y1 + radius), (x2, y2 - radius)], fill=outline, width=width)

def make_frame(idx: int) -> Image.Image:
    W, H = 480, 480
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    
    f_title = get_font(20)
    f_label = get_font(14)
    f_input = get_font(17)
    f_token = get_font(32)
    f_flying = get_font(24)
    f_status = get_font(15)
    
    # ── Title ────────────────────────────────────────────────────────────────
    title = "LLM Decoding 过程"
    tw = int(draw.textlength(title, font=f_title))
    draw.text((W // 2 - tw // 2, 20), title, font=f_title, fill=TEXT)
    
    # Subtitle explaining the concept
    f_subtitle = get_font(11)
    subtitle = "自回归生成: 每个新 token 都会加入上下文，成为下一步的输入"
    stw = int(draw.textlength(subtitle, font=f_subtitle))
    draw.text((W // 2 - stw // 2, 42), subtitle, font=f_subtitle, fill=MUTED)
    
    # ── Content ──────────────────────────────────────────────────────────────
    # 输入是不完整的问句，模型需要生成回答
    original_input = "Q: 去洗车店的方式？ A: "
    tokens = ["走", "路", "去", "EOS"]
    colors = [BLUE, ORANGE, GREEN, RED]
    
    # Timeline: 0-29 init, 30-44 step1, 45-59 step2, 60-74 step3, 75-89 step4, 90-149 final
    STEP_SHOW = [30, 45, 60, 75]
    STEP_FLY_START = [36, 51, 66, 81]
    STEP_FLY_END = [44, 59, 74, 89]
    
    # Determine state
    step = -1  # Which token is being processed (-1 = none yet)
    for i, start in enumerate(STEP_SHOW):
        if idx >= start:
            step = i
    
    # How many tokens are already in context?
    tokens_in_context = step
    if step >= 0 and idx >= STEP_FLY_END[step]:
        tokens_in_context = step + 1
    
    # Is a token currently flying?
    is_flying = False
    fly_progress = 0
    if step >= 0 and step < 4:
        if STEP_FLY_START[step] <= idx < STEP_FLY_END[step]:
            is_flying = True
            fly_progress = (idx - STEP_FLY_START[step]) / (STEP_FLY_END[step] - STEP_FLY_START[step])
    
    flying_token_idx = step if is_flying else -1
    
    # ── Draw Context Box (at top) ────────────────────────────────────────────
    # Calculate full context text
    context_text = original_input + "".join(tokens[:tokens_in_context])
    
    input_padding = 20
    input_tw = int(draw.textlength(context_text, font=f_input))
    input_w = min(input_tw + input_padding * 2, 440)
    input_h = 55
    input_x = (W - input_w) // 2
    input_y = 95
    
    # Draw label
    draw.text((input_x, input_y - 28), "Context (当前输入):", font=f_label, fill=MUTED)
    
    # Highlight when new token arrives
    border = MUTED
    if tokens_in_context > 0:
        last_arrival = STEP_FLY_END[tokens_in_context - 1] if tokens_in_context <= len(STEP_FLY_END) else 0
        if idx < last_arrival + 12:
            pulse = max(0, 1 - (idx - last_arrival) / 10)
            border = tuple(int(MUTED[i] * (1 - pulse) + BLUE[i] * pulse) for i in range(3))
    
    draw_rounded_rect(draw, [input_x, input_y, input_x + input_w, input_y + input_h], 
                      6, DARK_BOX, border, 2)
    
    # Draw context text (vertically centered in box)
    tx = input_x + input_padding
    ty = input_y + (input_h - 20) // 2
    
    # Original input (dimmed slightly if we have context)
    orig_color = TEXT if tokens_in_context == 0 else tuple(int(TEXT[i] * 0.85) for i in range(3))
    draw.text((tx, ty), original_input, font=f_input, fill=orig_color)
    tx += int(draw.textlength(original_input, font=f_input))
    
    # Generated tokens in context
    for i in range(tokens_in_context):
        token = tokens[i]
        color = colors[i]
        if token == "EOS":
            draw.text((tx, ty), " [EOS]", font=f_input, fill=color)
        else:
            # Highlight the most recently added token
            if i == tokens_in_context - 1 and (idx < STEP_FLY_END[i] + 15 if i < len(STEP_FLY_END) else False):
                # Pulse effect for new token
                if idx < STEP_FLY_END[i] + 10:
                    glow = interpolate(0.5, 1, min(1, (idx - STEP_FLY_END[i]) / 5), "ease_out")
                    color = tuple(int(color[j] * glow + TEXT[j] * (1 - glow)) for j in range(3))
            draw.text((tx, ty), token, font=f_input, fill=color)
            tx += int(draw.textlength(token, font=f_input))
    
    # ── Draw Output Box (where new token appears) ────────────────────────────
    output_y = 230
    output_h = 75
    
    # Draw label - positioned to the left to avoid overlapping with arrow
    draw.text((50, output_y - 24), "Output (预测):", font=f_label, fill=MUTED)
    
    # Show current token being generated (if not flying)
    if step >= 0 and step < 4 and not is_flying:
        token = tokens[step]
        color = colors[step]
        tw = int(draw.textlength(token, font=f_token))
        box_w = max(tw + 30, 60)
        ox = (W - box_w) // 2
        
        # Fade in
        fade = min(1, (idx - STEP_SHOW[step]) / 3)
        fade = interpolate(0, 1, fade, "ease_out")
        
        # Pulsing glow effect before flying
        pulse = abs((idx % 10) - 5) / 5  # 0->1->0
        glow_color = tuple(int(color[i] * 0.3 * pulse) for i in range(3))
        
        # Box with glow
        bg = tuple(int(BG[i] * (1 - fade * 0.4) + color[i] * fade * 0.4) for i in range(3))
        
        # Draw glow
        for g in range(3, 0, -1):
            glow = tuple(int(color[i] * 0.15 * (4-g) * pulse) for i in range(3))
            draw_rounded_rect(draw, [ox - g, output_y - g, ox + box_w + g, output_y + output_h + g],
                              10, glow, None, 0)
        
        draw_rounded_rect(draw, [ox, output_y, ox + box_w, output_y + output_h],
                          10, bg, color, 3)
        
        # Token text (vertically centered)
        oy = output_y + (output_h - 36) // 2
        draw.text((ox + box_w // 2 - tw // 2, oy), token, font=f_token, fill=tuple(int(TEXT[i] * fade) for i in range(3)))
    
    # ── Draw Flying Token Animation ──────────────────────────────────────────
    if is_flying and flying_token_idx >= 0:
        token = tokens[flying_token_idx]
        color = colors[flying_token_idx]
        
        eased = interpolate(0, 1, fly_progress, "ease_in_out")
        
        # Start position: center of output box
        tw = int(draw.textlength(token, font=f_token))
        box_w = max(tw + 30, 60)
        start_x = (W - box_w) // 2 + box_w // 2 - tw // 2
        start_y = output_y + (output_h - 32) // 2
        
        # End position: append to context text
        end_x = input_x + input_padding + int(draw.textlength(original_input, font=f_input))
        if tokens_in_context > 0:
            end_x += 5  # Spacing
        for i in range(tokens_in_context):  # These are already in context before flying token
            end_x += int(draw.textlength(tokens[i], font=f_input))
        end_y = input_y + 10
        
        # Current position
        curr_x = int(start_x + (end_x - start_x) * eased)
        curr_y = int(start_y + (end_y - start_y) * eased)
        
        # Scale: starts at output size, ends at input size
        curr_size = int(32 - eased * 12)  # 32 -> 20
        f_curr = get_font(curr_size)
        curr_tw = int(draw.textlength(token, font=f_curr))
        
        # Draw ENHANCED CURVED connection line with gradient and glow
        mid_y = (start_y + end_y) // 2
        
        # Draw full trajectory path with gradient (thicker, more visible)
        for t in range(0, 100, 1):
            tt = t / 100
            if tt <= fly_progress + 0.05:
                # Quadratic bezier curve
                x = int((1-tt)**2 * (start_x + tw//2) + 2*(1-tt)*tt * (W//2) + tt**2 * (end_x + curr_tw//2))
                y = int((1-tt)**2 * start_y + 2*(1-tt)*tt * mid_y + tt**2 * end_y)
                
                # Gradient alpha: start faint, become stronger near current position
                if tt <= fly_progress:
                    # Past path - fading trail
                    alpha = 0.6 * max(0, 1 - (fly_progress - tt) * 3)
                    line_width = 4
                else:
                    # Future path - dim preview
                    alpha = 0.2 * max(0, 1 - (tt - fly_progress) * 5)
                    line_width = 2
                
                if alpha > 0:
                    # Gradient color: lighter at start, richer at end
                    gradient_factor = tt * 0.5 + 0.5
                    line_color = tuple(int(color[i] * alpha * gradient_factor) for i in range(3))
                    draw.ellipse([x-line_width, y-line_width, x+line_width, y+line_width], fill=line_color)
        
        # Draw LEADING GLOW DOT at current position
        glow_x = int((1-fly_progress)**2 * (start_x + tw//2) + 2*(1-fly_progress)*fly_progress * (W//2) + 
                     fly_progress**2 * (end_x + curr_tw//2))
        glow_y = int((1-fly_progress)**2 * start_y + 2*(1-fly_progress)*fly_progress * mid_y + 
                     fly_progress**2 * end_y)
        
        # Multiple layers of glow for the leading dot
        for radius, alpha_mult in [(12, 0.15), (8, 0.3), (5, 0.5), (3, 0.8)]:
            glow_color = tuple(int(color[i] * alpha_mult) for i in range(3))
            draw.ellipse([glow_x-radius, glow_y-radius, glow_x+radius, glow_y+radius], fill=glow_color)
        
        # Draw flying token with strong glow
        for offset in [(4, 4), (-4, -4), (4, -4), (-4, 4), (3, 0), (-3, 0), (0, 3), (0, -3)]:
            glow_alpha = 0.5 - (abs(offset[0]) + abs(offset[1])) * 0.06
            glow_color = tuple(int(color[i] * glow_alpha) for i in range(3))
            draw.text((curr_x + offset[0], curr_y + offset[1]), token, font=f_curr, fill=glow_color)
        draw.text((curr_x, curr_y), token, font=f_curr, fill=TEXT)
        
        # Draw "append" indicator below input box with stronger visibility
        ind_text = "↑ 追加到 Context"
        f_ind = get_font(13)
        iw = int(draw.textlength(ind_text, font=f_ind))
        ind_progress = 1 - abs(fly_progress - 0.5) * 2  # Peak at middle
        ind_alpha = int(255 * max(0, ind_progress))
        ind_color = (color[0] * ind_alpha // 255, color[1] * ind_alpha // 255, color[2] * ind_alpha // 255)
        draw.text((W // 2 - iw // 2, input_y + input_h + 10), ind_text, font=f_ind, fill=ind_color)
    
    # ── Draw Arrow from Context to Output ───────────────────────────────────
    if step >= 0 and step < 4 and not is_flying:
        # Arrow pointing down from context to output
        y1 = input_y + input_h + 15
        y2 = output_y - 10
        mid_y = (y1 + y2) // 2
        
        # Animated dashed line
        offset = (idx % 10) // 2
        dash = 4
        gap = 4
        for y in range(y1 + offset, y2, dash + gap):
            alpha = 0.6 + 0.4 * ((y - y1) / (y2 - y1))  # Brighter near bottom
            line_color = tuple(int(ARROW[i] * alpha) for i in range(3))
            draw.line([(W // 2, y), (W // 2, min(y + dash, y2))], fill=line_color, width=2)
        
        # Arrow head (pulsing)
        pulse = 0.7 + 0.3 * ((idx % 15) / 15)
        arrow_color = tuple(int(ARROW[i] * pulse) for i in range(3))
        draw.polygon([(W // 2 - 5, y2 - 7), (W // 2 + 5, y2 - 7), (W // 2, y2)], fill=arrow_color)
        
        # Label - positioned to the left to avoid overlapping with arrow
        lbl = "基于 Context 预测下一个 token"
        f_lbl = get_font(11)
        draw.text((50, mid_y - 6), lbl, font=f_lbl, fill=MUTED)
    
    # ── Status Text ──────────────────────────────────────────────────────────
    # Position status directly below output box for stronger association
    status_y = output_y + output_h + 20
    
    if step == -1:
        status = "准备生成..."
        status_color = MUTED
    elif is_flying:
        status = f"← '{tokens[flying_token_idx]}' 成为新的输入"
        status_color = HIGHLIGHT
    elif step < 4:
        status = f"Step {step + 1}: 预测下一个 token"
        status_color = colors[step]
    else:
        status = "✓ 生成完成"
        status_color = GREEN
    
    sw = int(draw.textlength(status, font=f_status))
    draw.text((W // 2 - sw // 2, status_y), status, font=f_status, fill=status_color)
    
    # ── Token Timeline ───────────────────────────────────────────────────────
    # Positioned at bottom to utilize lower canvas space
    timeline_y = 390
    
    # Draw background panel for timeline
    panel_margin = 25
    draw_rounded_rect(draw, [panel_margin, timeline_y - 12, W - panel_margin, timeline_y + 52], 
                      10, DARK_BOX, MUTED, 1)
    
    label_text = "生成序列:"
    draw.text((45, timeline_y + 12), label_text, font=f_label, fill=MUTED)
    
    tx = 45 + int(draw.textlength(label_text, font=f_label)) + 25
    for i, token in enumerate(tokens):
        color = colors[i]
        
        # Add status indicator before each token
        if i < tokens_in_context:
            # Already in context - bright with check indicator
            indicator = "✓ "
            draw.text((tx, timeline_y + 12), indicator, font=f_label, fill=GREEN)
            tx += int(draw.textlength(indicator, font=f_label))
            draw.text((tx, timeline_y + 12), token, font=f_label, fill=color)
        elif i == step and not is_flying and step < 4:
            # Currently being generated - with arrow indicator
            indicator = "▸ "
            draw.text((tx, timeline_y + 12), indicator, font=f_label, fill=HIGHLIGHT)
            tx += int(draw.textlength(indicator, font=f_label))
            draw.text((tx, timeline_y + 12), token, font=f_label, fill=TEXT)
        elif i == flying_token_idx and is_flying:
            # Flying - with flying indicator
            indicator = "✈ "
            draw.text((tx, timeline_y + 12), indicator, font=f_label, fill=HIGHLIGHT)
            tx += int(draw.textlength(indicator, font=f_label))
            draw.text((tx, timeline_y + 12), token, font=f_label, fill=HIGHLIGHT)
        else:
            # Future - dim
            draw.text((tx, timeline_y + 12), token, font=f_label, fill=tuple(int(MUTED[j] * 0.5) for j in range(3)))
        
        tx += int(draw.textlength(token, font=f_label)) + 22
    
    return img

def main():
    os.makedirs("docs/coursewares/week1/imgs", exist_ok=True)
    
    # Generate all frames (186 frames = ~12.4s at 15fps with 3s ending pause)
    TOTAL_FRAMES = 186
    frames = []
    for i in range(TOTAL_FRAMES):
        frames.append(make_frame(i))
    
    # Add subtle frame number to ensure no exact duplicates
    # (imageio may drop duplicate frames)
    f_tiny = get_font(8)
    for i, frame in enumerate(frames):
        draw = ImageDraw.Draw(frame)
        # Add almost-invisible frame number in corner
        draw.text((470, 470), f"{i:03d}", font=f_tiny, fill=(20, 20, 30))
    
    # Save using imageio with explicit fps
    import imageio.v3 as imageio
    import numpy as np
    
    # Convert PIL frames to numpy arrays
    frame_arrays = [np.array(frame.convert('RGB')) for frame in frames]
    
    Path("docs/coursewares/week1/imgs/gif_decoding_demo.gif").parent.mkdir(parents=True, exist_ok=True)
    # Save with imageio
    imageio.imwrite(
        "docs/coursewares/week1/imgs/gif_decoding_demo.gif",
        frame_arrays,
        duration=67,  # ms per frame
        loop=0
    )
    
    # Print info
    from pathlib import Path
    output_path = Path("docs/coursewares/week1/imgs/gif_decoding_demo.gif")
    file_size_kb = output_path.stat().st_size / 1024
    print(f"\n✓ GIF created successfully!")
    print(f"  Path: {output_path}")
    print(f"  Size: {file_size_kb:.1f} KB")
    print(f"  Dimensions: 480x480")
    print(f"  Frames: {len(frames)} @ 15 fps")
    print(f"  Duration: {len(frames) / 15:.1f}s (includes 3s ending pause)")

if __name__ == "__main__":
    main()
