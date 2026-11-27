"""
分词（Tokenization）过程演示动画
展示文本如何被分词器拆解为Token，以及Subword Tokenization的核心机制

Canvas: 480x480, 15fps, 195 frames (~13s, including 3s pause at end)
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
RED    = (255, 100, 100)
YELLOW = (255, 200, 80)
TEXT   = (230, 230, 240)
MUTED  = (100, 100, 120)
DARK   = (40,  40,  55)

W, H = 480, 480
FPS  = 15

# ── Spacing Constants ────────────────────────────────────────────────────────
PAD = 12           # Standard padding inside boxes
PAD_SM = 8         # Small padding
GAP = 16           # Gap between elements
GAP_LG = 24        # Large gap between sections

SENTENCE = "The code works!"
TOKENS = [
    ("The",   BLUE),
    (" code", GREEN),
    (" works", ORANGE),
    ("!",     PURPLE),
]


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


def draw_tokenizer_box(draw, f_font, f_cn, alpha=1.0, processing=False):
    """Draw tokenizer with consistent padding."""
    # Calculate size based on content + padding
    text_w = int(draw.textlength("Tokenizer", font=f_font))
    sub_w = int(draw.textlength("分词器", font=f_cn))
    content_w = max(text_w, sub_w)
    
    box_w = content_w + PAD * 3
    box_h = 80
    x = W // 2 - box_w // 2
    y = 190
    
    if alpha > 0.5:
        glow_color = BLUE if processing else GREEN
        for i in range(3):
            glow_alpha = alpha * (0.3 - i*0.08)
            glow = tuple(int(c * glow_alpha) for c in glow_color)
            draw_rounded_rect(draw, [x-i*4, y-i*4, x+box_w+i*4, y+box_h+i*4], 
                            15+i*2, glow)
    
    box_color = tuple(int(c * alpha) for c in DARK)
    border_color = BLUE if processing else GREEN
    border_color = tuple(int(c * alpha) for c in border_color)
    draw_rounded_rect(draw, [x, y, x+box_w, y+box_h], 12, 
                     box_color, border_color, width=3)
    
    # Text with internal padding
    text_color = tuple(int(c * alpha) for c in TEXT)
    draw.text((W//2 - text_w//2, y + PAD + 4), "Tokenizer", font=f_font, fill=text_color)
    
    sub_color = tuple(int(c * alpha * 0.7) for c in MUTED)
    draw.text((W//2 - sub_w//2, y + PAD + 34), "分词器", font=f_cn, fill=sub_color)


def draw_subword_demo(draw, f_main, f_small, f_cn, idx, phase_start):
    y_word = 110
    y_tokens = 340
    
    tok_phase = idx - phase_start
    
    # Word label with gap to box
    label = "Input: unbelievable"
    draw.text((W//2 - 200, y_word - GAP_LG), label, font=f_small, fill=MUTED)
    label_cn = "输入: 低频生僻词"
    draw.text((W//2 + 10, y_word - GAP_LG), label_cn, font=f_cn, fill=MUTED)
    
    # Word box with consistent padding
    word = "unbelievable"
    tw = int(draw.textlength(word, font=f_main))
    dim = tuple(int(c * 0.2) for c in RED)
    
    box_w = tw + PAD * 2
    box_h = 50
    box_x = W//2 - box_w//2
    
    draw_rounded_rect(draw, [box_x, y_word, box_x + box_w, y_word + box_h], 
                     12, dim, RED, width=3)
    draw.text((W//2 - tw//2, y_word + PAD + 2), word, font=f_main, fill=RED)
    
    # Arrow with gap
    arrow_y = y_word + box_h + GAP
    arrow_color = tuple(int(c * 0.6) for c in MUTED)
    draw.line([(W//2, arrow_y), (W//2, arrow_y + 30)], fill=arrow_color, width=3)
    draw.polygon([(W//2-8, arrow_y+25), (W//2+8, arrow_y+25), (W//2, arrow_y+35)], fill=arrow_color)
    
    # Output label with gap
    out_label_y = y_tokens - GAP_LG
    out_label = "Subwords"
    draw.text((W//2 - 200, out_label_y), out_label, font=f_small, fill=MUTED)
    out_label_cn = "子词拆分"
    draw.text((W//2 - 100, out_label_y), out_label_cn, font=f_cn, fill=MUTED)
    
    subwords = [
        ("un", RED, "前缀(prefix)"),
        ("believ", ORANGE, "词根(root)"),
        ("able", GREEN, "后缀(suffix)"),
    ]
    
    # Calculate positions with gaps
    token_boxes = []
    for subword, color, desc in subwords:
        sw_w = int(draw.textlength(subword, font=f_main))
        box_w = sw_w + PAD * 2
        token_boxes.append((subword, color, desc, box_w))
    
    total_width = sum(b[3] for b in token_boxes) + GAP * (len(token_boxes) - 1)
    x = W // 2 - total_width // 2
    
    for i, (subword, color, desc, box_w) in enumerate(token_boxes):
        reveal_start = i * 15
        
        if tok_phase >= reveal_start:
            fade_t = min(1.0, (tok_phase - reveal_start) / 5.0)
            alpha = interpolate(0, 1, fade_t, "ease_out")
            
            dim = tuple(int(c * 0.2 * alpha) for c in color)
            border = tuple(int(c * alpha) for c in color)
            text_col = tuple(int(c * alpha) for c in color)
            
            # Box with padding
            draw_rounded_rect(draw, [x, y_tokens, x + box_w, y_tokens + 50], 
                            10, dim, border, width=3)
            sw_w = int(draw.textlength(subword, font=f_main))
            draw.text((x + (box_w - sw_w)//2, y_tokens + PAD + 2), subword, font=f_main, fill=text_col)
            
            # Connector with gap
            if i > 0 and tok_phase > reveal_start + 8:
                conn_alpha = min(1.0, (tok_phase - reveal_start - 8) / 4.0)
                conn_color = tuple(int(100 * conn_alpha) for _ in range(3))
                conn_x = x - GAP//2
                draw.line([(conn_x - GAP//2, y_tokens + 25), (conn_x + GAP//2, y_tokens + 25)], 
                         fill=conn_color, width=2)
                plus_w = int(draw.textlength("+", font=f_small))
                draw.text((conn_x - plus_w//2, y_tokens + 16), "+", font=f_small, fill=conn_color)
            
            # Description with gap below box
            if tok_phase > reveal_start + 12:
                desc_alpha = min(1.0, (tok_phase - reveal_start - 12) / 6.0)
                desc_col = tuple(int(150 * desc_alpha) for _ in range(3))
                desc_w = int(draw.textlength(desc, font=f_cn))
                draw.text((x + box_w//2 - desc_w//2, y_tokens + 50 + GAP), desc, font=f_cn, fill=desc_col)
        
        x += box_w + GAP
    
    # Key insight with gap
    if tok_phase > 50:
        insight_t = min(1.0, (tok_phase - 50) / 8.0)
        insight_alpha = interpolate(0, 1, insight_t, "ease_out")
        insight_col = tuple(int(c * insight_alpha) for c in YELLOW)
        
        insight = "低频词 → 拆分为多个 subwords"
        iw = int(draw.textlength(insight, font=f_cn))
        draw.text((W//2 - iw//2, y_tokens + 50 + GAP_LG + 10), insight, font=f_cn, fill=insight_col)


def make_frame(idx: int) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    
    f_title = get_font(22)
    f_main = get_font(32)
    f_sub = get_font(16)
    f_small = get_font(14)
    f_note = get_font(12)
    f_cn_small = get_font(14, chinese=True)
    f_cn_sub = get_font(16, chinese=True)
    
    # ── Header with gap ───────────────────────────────────────────────────────
    title = "Tokenization Process"
    tw = int(draw.textlength(title, font=f_title))
    draw.text((W // 2 - tw // 2, GAP), title, font=f_title, fill=MUTED)
    
    sub_title = "文本分词过程"
    tw_sub = int(draw.textlength(sub_title, font=f_cn_sub))
    draw.text((W // 2 - tw_sub // 2, GAP + 26), sub_title, font=f_cn_sub, fill=tuple(int(c*0.7) for c in MUTED))
    
    # ── Phase 1 (0-24): Input text ────────────────────────────────────────────
    if idx < 25:
        label_y = 95
        label = "Input"
        draw.text((W//2 - 200, label_y), label, font=f_small, fill=MUTED)
        label_cn = "输入"
        draw.text((W//2 - 130, label_y), label_cn, font=f_cn_small, fill=MUTED)
        
        if idx <= 12:
            t = idx / 12
            n = max(1, int(len(SENTENCE) * t))
            partial = SENTENCE[:n]
        else:
            partial = SENTENCE
            
        pw = int(draw.textlength(partial, font=f_main))
        box_w = pw + PAD * 3
        
        box_color = tuple(int(c * 0.7) for c in DARK)
        draw_rounded_rect(draw, [W//2 - box_w//2, 120, W//2 + box_w//2, 175], 
                         12, box_color, MUTED, width=2)
        
        text_color = 230 if idx > 12 else int(interpolate(100, 230, idx/12, "ease_out"))
        draw.text((W // 2 - pw // 2, 120 + PAD + 4), partial, font=f_main, fill=(text_color,)*3)
    
    # ── Phase 2 (25-49): Tokenizer ────────────────────────────────────────────
    elif idx < 50:
        phase_idx = idx - 25
        
        # Input label with gap
        label_y = 95
        label = "Input"
        draw.text((W//2 - 200, label_y), label, font=f_small, fill=MUTED)
        label_cn = "输入"
        draw.text((W//2 - 130, label_y), label_cn, font=f_cn_small, fill=MUTED)
        
        # Input box with padding
        pw = int(draw.textlength(SENTENCE, font=f_main))
        box_w = pw + PAD * 3
        draw_rounded_rect(draw, [W//2 - box_w//2, 120, W//2 + box_w//2, 175], 
                         12, DARK, MUTED, width=2)
        draw.text((W // 2 - pw // 2, 120 + PAD + 4), SENTENCE, font=f_main, fill=TEXT)
        
        # Tokenizer
        if phase_idx <= 10:
            t = phase_idx / 10
            draw_tokenizer_box(draw, f_sub, f_cn_small, t, processing=False)
        else:
            draw_tokenizer_box(draw, f_sub, f_cn_small, 1.0, processing=True)
        
        if 11 <= phase_idx <= 18:
            dot_t = (phase_idx - 11) / 7
            dots = "." * (int(dot_t * 4) % 4)
            proc_text = f"Processing{dots}"
            tw_proc = int(draw.textlength(proc_text, font=f_note))
            draw.text((W//2 - tw_proc//2, 280), proc_text, font=f_note, fill=BLUE)
    
    # ── Phase 3 (50-89): Tokens ───────────────────────────────────────────────
    elif idx < 90:
        phase_idx = idx - 50
        
        # Input label with gap
        label_y = 85
        label = "Input"
        draw.text((W//2 - 200, label_y), label, font=f_small, fill=MUTED)
        label_cn = "输入"
        draw.text((W//2 - 130, label_y), label_cn, font=f_cn_small, fill=MUTED)
        
        # Input box with padding
        pw = int(draw.textlength(SENTENCE, font=f_main))
        box_w = pw + PAD * 3
        draw_rounded_rect(draw, [W//2 - box_w//2, 110, W//2 + box_w//2, 165], 
                         12, DARK, MUTED, width=2)
        draw.text((W // 2 - pw // 2, 110 + PAD + 4), SENTENCE, font=f_main, fill=TEXT)
        
        draw_tokenizer_box(draw, f_sub, f_cn_small, 0.6, processing=False)
        
        # Output label with gap
        out_label = "Output"
        draw.text((W//2 - 200, 290), out_label, font=f_small, fill=MUTED)
        out_label_cn = "输出"
        draw.text((W//2 - 130, 290), out_label_cn, font=f_cn_small, fill=MUTED)
        
        # Tokens with gaps
        tok_phase = phase_idx
        
        token_boxes = []
        for tok, color in TOKENS:
            tw = int(draw.textlength(tok, font=f_main))
            box_w = tw + PAD * 2
            token_boxes.append((tok, color, box_w, tw))
        
        total_width = sum(b[2] for b in token_boxes) + GAP * (len(token_boxes) - 1)
        x = W // 2 - total_width // 2
        y = 325
        
        for i, (tok, color, box_w, text_w) in enumerate(token_boxes):
            token_start = i * 8
            
            if phase_idx >= token_start:
                fade_frames = min(5, phase_idx - token_start)
                fade_t = fade_frames / 5.0
                
                dim = tuple(int(c * 0.2) for c in color)
                
                draw_rounded_rect(draw, [x, y, x + box_w, y + 48], 10, dim, color, width=3)
                draw.text((x + PAD, y + PAD + 4), tok, font=f_main, fill=color)
            else:
                draw.text((x + PAD, y + PAD + 4), tok, font=f_main, fill=tuple(int(c * 0.3) for c in MUTED))
            
            x += box_w + GAP
        
        # Key insight with gap
        if phase_idx > 32:
            insight_t = min(1.0, (phase_idx - 32) / 6.0)
            insight_alpha = interpolate(0, 1, insight_t, "ease_out")
            insight_col = tuple(int(c * insight_alpha) for c in GREEN)
            
            insight = "高频词 → 保持完整"
            iw = int(draw.textlength(insight, font=f_cn_small))
            draw.text((W//2 - iw//2, 395), insight, font=f_cn_small, fill=insight_col)
    
    # ── Phase 4 (90-149): Subword demo ────────────────────────────────────────
    # ── Phase 5 (150-194): 3-second pause with final frame held ───────────────
    else:
        # During pause (150+), keep showing the final state of subword demo
        draw_subword_demo(draw, f_main, f_small, f_cn_small, min(idx, 149), 90)
    
    return img


def main():
    os.makedirs("docs/coursewares/week1/imgs", exist_ok=True)
    builder = GIFBuilder(width=W, height=H, fps=FPS)
    for i in range(195):
        builder.add_frame(make_frame(i))
    builder.save("docs/coursewares/week1/imgs/gif_tokenization_demo.gif", num_colors=128)
    print("✅ Tokenization demo GIF saved to docs/coursewares/week1/imgs/gif_tokenization_demo.gif")


if __name__ == "__main__":
    main()
