"""
LLM 生成过程与 EOS 终止条件演示动画
展示对话生成是如何循环重复单次生成过程，直到预测到 <EOS> 标记停止

Canvas: 480x480, 15fps, 195 frames (~13s, 含3秒结尾停顿)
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
GREEN  = (80,  220, 130)
ORANGE = (255, 160, 50)
PURPLE = (180, 100, 255)
RED    = (255, 100, 100)
YELLOW = (255, 200, 80)
TEXT   = (230, 230, 240)
MUTED  = (100, 100, 120)
DARK   = (40,  40,  55)

W, H = 480, 480
FPS  = 15

# ── Spacing Constants ────────────────────────────────────────────────────────
PAD = 12
GAP = 16
GAP_LG = 24

# ── Content ───────────────────────────────────────────────────────────────────
TOKENS = ["今天", "是", "个", "好", "天气", "<EOS>"]

# ── Fonts (preload to avoid reload issues) ───────────────────────────────────
F_TITLE = None
F_MAIN = None
F_SUB = None
F_SMALL = None
F_NOTE = None
F_CN = None
F_CN_SMALL = None

def init_fonts():
    """Initialize fonts once at module level."""
    global F_TITLE, F_MAIN, F_SUB, F_SMALL, F_NOTE, F_CN, F_CN_SMALL
    F_TITLE = get_font(22, chinese=True)
    F_MAIN = get_font(28, chinese=True)
    F_SUB = get_font(16, chinese=True)
    F_SMALL = get_font(14, chinese=True)
    F_NOTE = get_font(12, chinese=True)
    F_CN = get_font(16, chinese=True)
    F_CN_SMALL = get_font(14, chinese=True)


def get_font(size: int, chinese: bool = False) -> ImageFont.FreeTypeFont:
    return find_font(size, chinese=chinese)


def draw_rounded_rect(draw, xy, radius, fill, outline=None, width=1):
    x1, y1, x2, y2 = xy
    r = radius
    
    draw.rectangle([x1+r, y1, x2-r, y2], fill=fill)
    draw.rectangle([x1, y1+r, x2, y2-r], fill=fill)
    
    draw.pieslice([x1, y1, x1+2*r, y1+2*r], 180, 270, fill=fill)
    draw.pieslice([x2-2*r, y1, x2, y1+2*r], 270, 360, fill=fill)
    draw.pieslice([x1, y2-2*r, x1+2*r, y2], 90, 180, fill=fill)
    draw.pieslice([x2-2*r, y2-2*r, x2, y2], 0, 90, fill=fill)
    
    if outline and width > 0:
        draw.arc([x1, y1, x1+2*r, y1+2*r], 180, 270, fill=outline, width=width)
        draw.arc([x2-2*r, y1, x2, y1+2*r], 270, 360, fill=outline, width=width)
        draw.arc([x1, y2-2*r, x1+2*r, y2], 90, 180, fill=outline, width=width)
        draw.arc([x2-2*r, y2-2*r, x2, y2], 0, 90, fill=outline, width=width)
        draw.line([(x1+r, y1), (x2-r, y1)], fill=outline, width=width)
        draw.line([(x1+r, y2), (x2-r, y2)], fill=outline, width=width)
        draw.line([(x1, y1+r), (x1, y2-r)], fill=outline, width=width)
        draw.line([(x2, y1+r), (x2, y2-r)], fill=outline, width=width)


def draw_arrow(draw, start, end, color, width=3, head_size=10):
    """Draw an arrow from start to end."""
    draw.line([start, end], fill=color, width=width)
    
    # Calculate arrow head
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = (dx**2 + dy**2)**0.5
    if length < 1:
        return
    
    ux, uy = dx/length, dy/length
    
    # Arrow head points
    p1 = (end[0] - head_size*ux + head_size*0.5*uy, 
          end[1] - head_size*uy - head_size*0.5*ux)
    p2 = (end[0] - head_size*ux - head_size*0.5*uy,
          end[1] - head_size*uy + head_size*0.5*ux)
    
    draw.polygon([end, p1, p2], fill=color)


def draw_curved_arrow(draw, points, color, width=3, head_size=10):
    """Draw a curved arrow through multiple points."""
    for i in range(len(points) - 1):
        draw.line([points[i], points[i+1]], fill=color, width=width)
    
    # Arrow head at the end
    if len(points) >= 2:
        end = points[-1]
        prev = points[-2]
        dx = end[0] - prev[0]
        dy = end[1] - prev[1]
        length = (dx**2 + dy**2)**0.5
        if length > 0:
            ux, uy = dx/length, dy/length
            p1 = (end[0] - head_size*ux + head_size*0.5*uy, 
                  end[1] - head_size*uy - head_size*0.5*ux)
            p2 = (end[0] - head_size*ux - head_size*0.5*uy,
                  end[1] - head_size*uy + head_size*0.5*ux)
            draw.polygon([end, p1, p2], fill=color)


def draw_token_box(draw, token, x, y, color, f_font, alpha=1.0, is_eos=False):
    """Draw a token box with optional glow effect for EOS."""
    tw = int(draw.textlength(token, font=f_font))
    box_w = tw + PAD * 3
    box_h = 44
    
    dim = tuple(int(c * 0.2 * alpha) for c in color)
    border = tuple(int(c * alpha) for c in color)
    text_col = tuple(int(c * alpha) for c in (TEXT if is_eos else color))
    
    # Glow effect for EOS
    if is_eos and alpha > 0.5:
        for i in range(4):
            glow_alpha = alpha * (0.4 - i*0.08)
            glow = tuple(int(c * glow_alpha) for c in ORANGE)
            draw_rounded_rect(draw, [x-i*3, y-i*3, x+box_w+i*3, y+box_h+i*3], 
                            10+i, glow)
    
    draw_rounded_rect(draw, [x, y, x+box_w, y+box_h], 10, dim, border, width=3)
    
    # Center text horizontally and vertically in the box
    # Get text bounding box for accurate vertical centering
    bbox = draw.textbbox((0, 0), token, font=f_font)
    text_h = bbox[3] - bbox[1]  # height = bottom - top
    text_x = x + (box_w - tw) // 2
    text_y = y + (box_h - text_h) // 2 - 2  # -2 for visual adjustment
    draw.text((text_x, text_y), token, font=f_font, fill=text_col)
    
    return box_w


def make_frame(idx: int) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    
    # Use preloaded fonts
    f_title = F_TITLE
    f_main = F_MAIN
    f_sub = F_SUB
    f_small = F_SMALL
    f_note = F_NOTE
    f_cn = F_CN
    f_cn_small = F_CN_SMALL
    
    # ── Header ─────────────────────────────────────────────────────────────────
    title = "LLM Generation Process"
    tw = int(draw.textlength(title, font=f_title))
    draw.text((W // 2 - tw // 2, GAP), title, font=f_title, fill=MUTED)
    
    sub_title = "生成过程与 EOS 终止条件"
    tw_sub = int(draw.textlength(sub_title, font=f_cn))
    draw.text((W // 2 - tw_sub // 2, GAP + 26), sub_title, font=f_cn, fill=tuple(int(c*0.7) for c in MUTED))
    
    # Layout positions
    y_prompt = 100
    y_llm = 185
    y_output = 285
    y_insight = 420
    
    # ── Phase 1: Input Prompt (0-20) ───────────────────────────────────────────
    if idx < 20:
        alpha = min(1.0, idx / 8.0)
        
        # Label
        label = "Input / 输入"
        label_col = tuple(int(c * alpha) for c in MUTED)
        draw.text((W//2 - 180, y_prompt - GAP), label, font=f_cn_small, fill=label_col)
        
        # Prompt box
        prompt_text = "今天天气怎么样？"
        pw = int(draw.textlength(prompt_text, font=f_cn))
        box_w = pw + PAD * 3
        box_h = 50
        
        box_color = tuple(int(c * alpha) for c in DARK)
        border_color = tuple(int(c * alpha) for c in BLUE)
        text_color = tuple(int(c * alpha) for c in TEXT)
        
        draw_rounded_rect(draw, [W//2 - box_w//2, y_prompt, W//2 + box_w//2, y_prompt + box_h],
                         12, box_color, border_color, width=2)
        draw.text((W//2 - pw//2, y_prompt + PAD + 4), prompt_text, font=f_cn, fill=text_color)
    
    # ── Phase 2-5: Full flow with animation ────────────────────────────────────
    else:
        phase_idx = idx - 20
        
        # Static: Input box
        prompt_text = "今天天气怎么样？"
        pw = int(draw.textlength(prompt_text, font=f_cn))
        box_w = pw + PAD * 3
        draw.text((W//2 - 180, y_prompt - GAP), "Input / 输入", font=f_small, fill=MUTED)
        draw_rounded_rect(draw, [W//2 - box_w//2, y_prompt, W//2 + box_w//2, y_prompt + 50],
                         12, DARK, BLUE, width=2)
        draw.text((W//2 - pw//2, y_prompt + PAD + 4), prompt_text, font=f_cn, fill=TEXT)
        
        # Arrow: Input → LLM
        if phase_idx >= 5:
            arrow_alpha = min(1.0, (phase_idx - 5) / 5.0)
            arrow_col = tuple(int(c * arrow_alpha) for c in MUTED)
            draw_arrow(draw, (W//2, y_prompt + 50 + 5), (W//2, y_llm - 5), arrow_col, width=3)
        
        # LLM Box
        if phase_idx >= 10:
            llm_alpha = min(1.0, (phase_idx - 10) / 8.0)
            
            # Glow effect
            for i in range(3):
                glow_alpha = llm_alpha * (0.3 - i*0.08)
                glow = tuple(int(c * glow_alpha) for c in PURPLE)
                draw_rounded_rect(draw, [W//2 - 70 - i*4, y_llm - i*4, W//2 + 70 + i*4, y_llm + 60 + i*4],
                                15+i*2, glow)
            
            box_color = tuple(int(c * llm_alpha) for c in DARK)
            border_color = tuple(int(c * llm_alpha) for c in PURPLE)
            text_color = tuple(int(c * llm_alpha) for c in TEXT)
            sub_color = tuple(int(c * llm_alpha * 0.7) for c in MUTED)
            
            draw_rounded_rect(draw, [W//2 - 70, y_llm, W//2 + 70, y_llm + 60], 12,
                            box_color, border_color, width=3)
            
            llm_text = "LLM"
            tw = int(draw.textlength(llm_text, font=f_sub))
            draw.text((W//2 - tw//2, y_llm + PAD), llm_text, font=f_sub, fill=text_color)
            
            llm_sub = "大语言模型"
            sw = int(draw.textlength(llm_sub, font=f_cn_small))
            draw.text((W//2 - sw//2, y_llm + PAD + 26), llm_sub, font=f_cn_small, fill=sub_color)
        
        # Processing dots animation (20-40)
        if 20 <= phase_idx <= 40:
            dot_t = (phase_idx - 20) / 20
            dots = "." * (int(dot_t * 4) % 4)
            proc_text = f"Predicting{dots}"
            tw_proc = int(draw.textlength(proc_text, font=f_note))
            draw.text((W//2 - tw_proc//2, y_llm + 70), proc_text, font=f_note, fill=BLUE)
        
        # Arrow: LLM → Output
        if phase_idx >= 35:
            arrow_alpha = min(1.0, (phase_idx - 35) / 5.0)
            arrow_col = tuple(int(c * arrow_alpha) for c in MUTED)
            draw_arrow(draw, (W//2, y_llm + 60 + 5), (W//2, y_output - 20), arrow_col, width=3)
        
        # Output section label
        if phase_idx >= 38:
            label_alpha = min(1.0, (phase_idx - 38) / 4.0)
            label_col = tuple(int(c * label_alpha) for c in MUTED)
            draw.text((W//2 - 180, y_output - GAP), "Output / 输出", font=f_cn_small, fill=label_col)
        
        # Generated tokens
        if phase_idx >= 40:
            tok_phase = phase_idx - 40
            
            # Calculate positions (centered)
            x = 70
            for i, token in enumerate(TOKENS):
                reveal_start = i * 10
                
                if tok_phase >= reveal_start:
                    fade_t = min(1.0, (tok_phase - reveal_start) / 5.0)
                    alpha = interpolate(0, 1, fade_t, "ease_out")
                    
                    is_eos = (token == "<EOS>")
                    color = ORANGE if is_eos else GREEN
                    
                    # Draw token box
                    box_w = draw_token_box(draw, token, x, y_output, color, f_main, alpha, is_eos)
                    
                    # EOS special indicator
                    if is_eos and alpha > 0.8 and tok_phase > reveal_start + 5:
                        stop_alpha = min(1.0, (tok_phase - reveal_start - 5) / 5.0)
                        stop_col = tuple(int(c * stop_alpha) for c in RED)
                        stop_text = "Stop / 停止"
                        sw = int(draw.textlength(stop_text, font=f_cn_small))
                        draw.text((x + box_w//2 - sw//2, y_output - 22), stop_text, font=f_cn_small, fill=stop_col)
                
                x += 55  # Fixed spacing between tokens
        
        # Loop arrow (shown after first few tokens)
        if phase_idx >= 60:
            loop_alpha = min(0.6, (phase_idx - 60) / 10.0)
            if phase_idx > 110:  # Fade out when EOS is shown
                loop_alpha = max(0, 0.6 - (phase_idx - 110) / 10.0)
            
            loop_col = tuple(int(c * loop_alpha) for c in BLUE)
            
            # Draw curved loop arrow from output back to input
            curve_points = [
                (W//2 + 100, y_output + 20),
                (W//2 + 140, y_output + 20),
                (W//2 + 140, y_prompt + 25),
                (W//2 + box_w//2 + 10, y_prompt + 25),
            ]
            draw_curved_arrow(draw, curve_points, loop_col, width=2, head_size=8)
            
            # Loop label
            label = "Repeat / 循环"
            lw = int(draw.textlength(label, font=f_note))
            draw.text((W//2 + 110, y_output - 10), label, font=f_cn_small, fill=loop_col)
        
        # Key insights (final phase)
        if phase_idx >= 110:
            insight_alpha = min(1.0, (phase_idx - 110) / 10.0)
            
            # Main insight
            insight1 = "生成过程循环重复，直到预测到 <EOS>"
            i1_col = tuple(int(c * insight_alpha) for c in YELLOW)
            i1_w = int(draw.textlength(insight1, font=f_cn))
            draw.text((W//2 - i1_w//2, y_insight), insight1, font=f_cn, fill=i1_col)
            
            # Secondary insight
            if phase_idx >= 120:
                insight2_alpha = min(1.0, (phase_idx - 120) / 8.0)
                insight2 = "EOS = 逻辑闭环 / 生成完毕"
                i2_col = tuple(int(c * insight2_alpha * 0.8) for c in GREEN)
                i2_w = int(draw.textlength(insight2, font=f_cn_small))
                draw.text((W//2 - i2_w//2, y_insight + 28), insight2, font=f_cn_small, fill=i2_col)
    
    return img


def main():
    # Initialize fonts once
    init_fonts()
    
    os.makedirs("docs/gifs", exist_ok=True)
    builder = GIFBuilder(width=W, height=H, fps=FPS)
    
    # Main animation: 150 frames (~10s)
    for i in range(150):
        builder.add_frame(make_frame(i))
    
    # End pause: 45 frames (~3s) - hold the final frame
    final_frame = make_frame(149)
    for _ in range(45):
        builder.add_frame(final_frame)
    
    builder.save("docs/gifs/gif5_eos_generation.gif", num_colors=128)
    print("✅ EOS Generation GIF saved to docs/gifs/gif5_eos_generation.gif")


if __name__ == "__main__":
    main()
