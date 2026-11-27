"""
LLM 下一个 Token 预测过程动画
展示基于语义向量上下文，模型计算概率分布并预测下一个 Token 的过程

Canvas: 480x480, 15fps, 165 frames (~11s, including 3s pause at end)
"""

import os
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
import math

BG = (15, 15, 25)
BLUE = (64, 150, 255)
ORANGE = (255, 160, 50)
GREEN = (80, 220, 130)
PURPLE = (180, 100, 255)
YELLOW = (255, 200, 80)
CYAN = (80, 200, 220)
TEXT = (230, 230, 240)
MUTED = (100, 100, 120)
DARK = (40, 40, 55)

W, H = 480, 480
FPS = 15
PAD = 12
GAP = 16

CONTEXT = "The cat sat on the"
CANDIDATES = [
    ("mat", 0.45, GREEN),
    ("floor", 0.25, BLUE),
    ("chair", 0.15, ORANGE),
    ("bed", 0.10, PURPLE),
    ("...", 0.05, MUTED),
]


def get_font(size: int, chinese: bool = False) -> ImageFont.FreeTypeFont:
    return find_font(size, chinese=chinese)


def draw_rounded_rect(draw, xy, radius, fill, outline=None, width=1):
    x1, y1, x2, y2 = xy
    r = min(radius, (x2-x1)//2, (y2-y1)//2)
    if x2 - x1 < 2 or y2 - y1 < 2:
        draw.rectangle([x1, y1, x2, y2], fill=fill)
        return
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


def draw_neural_network_nodes(draw, cx, cy, layer_sizes, phase_idx):
    layer_gap = 30
    node_gap = 14
    layer_x_positions = [cx - layer_gap, cx, cx + layer_gap]
    for layer_idx, (x_pos, size) in enumerate(zip(layer_x_positions, layer_sizes)):
        layer_reveal_start = layer_idx * 8
        if phase_idx < layer_reveal_start:
            continue
        alpha = min(1.0, (phase_idx - layer_reveal_start) / 6.0)
        node_color = tuple(int(c * alpha) for c in BLUE)
        start_y = cy - (size - 1) * node_gap // 2
        for node_idx in range(size):
            node_y = start_y + node_idx * node_gap
            if layer_idx < len(layer_sizes) - 1 and phase_idx > layer_reveal_start + 5:
                next_size = layer_sizes[layer_idx + 1]
                next_y_start = cy - (next_size - 1) * node_gap // 2
                conn_alpha = min(0.4, (phase_idx - layer_reveal_start - 5) / 5.0 * 0.4)
                conn_color = tuple(int(100 * conn_alpha) for _ in range(3))
                for next_node_idx in range(next_size):
                    next_node_y = next_y_start + next_node_idx * node_gap
                    draw.line([(x_pos + 6, node_y), (layer_x_positions[layer_idx + 1] - 6, next_node_y)],
                             fill=conn_color, width=1)
            draw.ellipse([x_pos-5, node_y-5, x_pos+5, node_y+5], fill=node_color)


def draw_probability_bar(draw, x, y, width, height, progress, color, label, prob_value,
                         f_label, f_prob, is_highlighted=False):
    bg_color = (35, 35, 45)
    draw_rounded_rect(draw, [x, y, x + width, y + height], 4, bg_color)
    if progress > 0.01:
        bar_width = max(2, int(width * progress))
        bar_color = tuple(int(c * 0.7) for c in color)
        draw_rounded_rect(draw, [x, y, x + bar_width, y + height], 4, bar_color)
    label_color = TEXT if is_highlighted else MUTED
    draw.text((x + 8, y + 4), label, font=f_label, fill=label_color)
    prob_text = f"{prob_value:.0%}"
    prob_w = int(draw.textlength(prob_text, font=f_prob))
    draw.text((x + width - prob_w - 8, y + 4), prob_text, font=f_prob,
              fill=color if is_highlighted else MUTED)


def make_frame(idx):
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    f_title = get_font(22)
    f_main = get_font(28)
    f_sub = get_font(16)
    f_small = get_font(14)
    f_cn = get_font(16, chinese=True)
    f_cn_small = get_font(14, chinese=True)
    f_prob = get_font(12)

    title = "Next Token Prediction"
    tw = int(draw.textlength(title, font=f_title))
    draw.text((W // 2 - tw // 2, GAP), title, font=f_title, fill=MUTED)
    sub_title = "下一个词元预测"
    tw_sub = int(draw.textlength(sub_title, font=f_cn))
    draw.text((W // 2 - tw_sub // 2, GAP + 26), sub_title, font=f_cn, fill=tuple(int(c*0.7) for c in MUTED))

    if idx < 45:
        phase_idx = idx
        label_y = 80
        draw.text((W//2 - 180, label_y), "Context", font=f_small, fill=MUTED)
        draw.text((W//2 - 100, label_y), "上下文", font=f_cn_small, fill=MUTED)
        ctx_w = int(draw.textlength(CONTEXT, font=f_main))
        box_w = ctx_w + PAD * 3
        box_h = 50
        box_x = W//2 - box_w//2
        box_y = 105
        draw_rounded_rect(draw, [box_x, box_y, box_x + box_w, box_y + box_h],
                         12, DARK, MUTED, width=2)
        if phase_idx <= 20:
            t = phase_idx / 20
            n = max(1, int(len(CONTEXT) * t))
            partial = CONTEXT[:n]
            text_color = int(interpolate(100, 230, t, "ease_out"))
        else:
            partial = CONTEXT
            text_color = 230
        draw.text((W // 2 - ctx_w // 2, box_y + PAD + 4), partial, font=f_main, fill=(text_color,)*3)
        if phase_idx > 20 and phase_idx % 10 < 5:
            cursor_x = W // 2 + ctx_w // 2 + 5
            cursor_color = BLUE
            draw.line([(cursor_x, box_y + 12), (cursor_x, box_y + box_h - 12)],
                     fill=cursor_color, width=2)
        arrow_y = box_y + box_h + GAP
        if phase_idx > 8:
            arrow_alpha = min(1.0, (phase_idx - 8) / 5.0)
            arrow_color = tuple(int(150 * arrow_alpha) for _ in range(3))
            draw.line([(W//2, arrow_y), (W//2, arrow_y + 25)], fill=arrow_color, width=3)
            draw.polygon([(W//2-6, arrow_y+20), (W//2+6, arrow_y+20), (W//2, arrow_y+28)], fill=arrow_color)
        if phase_idx > 12:
            nn_alpha = min(1.0, (phase_idx - 12) / 8.0)
            nn_color = tuple(int(c * nn_alpha) for c in BLUE)
            nn_y = 215
            draw_neural_network_nodes(draw, W//2, nn_y, [4, 6, 4], phase_idx - 12)
            if phase_idx > 25:
                proc_t = (phase_idx - 25) % 15
                dots = "." * (int(proc_t / 4) + 1)
                proc_text = f"Computing{dots}"
                proc_w = int(draw.textlength(proc_text, font=f_small))
                proc_color = tuple(int(c * nn_alpha) for c in CYAN)
                draw.text((W//2 - proc_w//2, nn_y + 55), proc_text, font=f_small, fill=proc_color)
        if phase_idx > 30:
            status_alpha = min(1.0, (phase_idx - 30) / 8.0)
            status_color = tuple(int(150 * status_alpha) for _ in range(3))
            status = "基于语义向量计算概率分布"
            sw = int(draw.textlength(status, font=f_cn_small))
            draw.text((W//2 - sw//2, 310), status, font=f_cn_small, fill=status_color)

    elif idx < 90:
        phase_idx = idx - 45
        ctx_w = int(draw.textlength(CONTEXT, font=f_main))
        box_w = ctx_w + PAD * 3
        draw_rounded_rect(draw, [W//2 - box_w//2, 75, W//2 + box_w//2, 125],
                         10, DARK, MUTED, width=1)
        draw.text((W // 2 - ctx_w // 2, 85), CONTEXT, font=f_main, fill=tuple(int(c*0.6) for c in TEXT))
        label_y = 145
        draw.text((W//2 - 180, label_y), "Probability Distribution", font=f_small, fill=MUTED)
        draw.text((W//2 + 20, label_y), "词表概率分布", font=f_cn_small, fill=MUTED)
        bar_start_y = 175
        bar_height = 28
        bar_width = 280
        bar_gap = 36
        bar_x = W//2 - bar_width//2
        for i, (token, prob, color) in enumerate(CANDIDATES):
            bar_y = bar_start_y + i * bar_gap
            reveal_start = i * 6
            if phase_idx >= reveal_start:
                anim_frames = 12
                if phase_idx < reveal_start + anim_frames:
                    t = (phase_idx - reveal_start) / anim_frames
                    display_prob = interpolate(0, prob, t, "ease_out")
                else:
                    display_prob = prob
                is_top = (i == 0)
                draw_probability_bar(draw, bar_x, bar_y, bar_width, bar_height,
                                   display_prob, color, token, display_prob,
                                   f_small, f_prob, is_highlighted=is_top)
                if is_top and phase_idx > reveal_start + 15:
                    highlight_alpha = min(0.5, (phase_idx - reveal_start - 15) / 8.0 * 0.5)
                    highlight_color = tuple(int(c * highlight_alpha) for c in YELLOW)
                    draw_rounded_rect(draw, [bar_x - 4, bar_y - 4,
                                           bar_x + bar_width + 4, bar_y + bar_height + 4],
                                    6, None, highlight_color, width=2)
        if phase_idx > 35:
            insight_alpha = min(1.0, (phase_idx - 35) / 8.0)
            insight_color = tuple(int(c * insight_alpha) for c in YELLOW)
            insight = "选择概率最高的词元"
            iw = int(draw.textlength(insight, font=f_cn))
            draw.text((W//2 - iw//2, 370), insight, font=f_cn, fill=insight_color)

    elif idx < 135:
        phase_idx = idx - 90
        ctx_w = int(draw.textlength(CONTEXT, font=f_main))
        box_w = ctx_w + PAD * 3
        draw_rounded_rect(draw, [W//2 - box_w//2, 75, W//2 + box_w//2, 125],
                         10, DARK, MUTED, width=1)
        draw.text((W // 2 - ctx_w // 2, 85), CONTEXT, font=f_main, fill=tuple(int(c*0.6) for c in TEXT))
        if phase_idx <= 15:
            arrow_progress = phase_idx / 15.0
            arrow_y = 125 + int(50 * arrow_progress)
            arrow_alpha = interpolate(0.3, 1.0, math.sin(arrow_progress * math.pi), "linear")
            arrow_color = tuple(int(GREEN[i] * arrow_alpha) for i in range(3))
            for offset in range(3):
                glow_alpha = arrow_alpha * (0.5 - offset * 0.15)
                glow_color = tuple(int(GREEN[i] * glow_alpha) for i in range(3))
                draw.line([(W//2 - offset, 125 + 15 + offset), (W//2 - offset, arrow_y)],
                         fill=glow_color, width=4-offset)
            draw.line([(W//2, 125 + 15), (W//2, arrow_y)], fill=arrow_color, width=4)
            draw.polygon([(W//2-8, arrow_y-5), (W//2+8, arrow_y-5), (W//2, arrow_y+8)], fill=arrow_color)
        else:
            draw.line([(W//2, 140), (W//2, 175)], fill=GREEN, width=4)
            draw.polygon([(W//2-8, 170), (W//2+8, 170), (W//2, 183)], fill=GREEN)
        token_y = 190
        token = "mat"
        token_color = GREEN
        token_w = int(draw.textlength(token, font=f_main))
        token_box_w = token_w + PAD * 4
        token_box_h = 55
        if phase_idx > 10:
            glow_alpha = min(0.4, (phase_idx - 10) / 10.0 * 0.4)
            for i in range(4):
                glow_r = 8 - i * 2
                glow_col = tuple(int(token_color[j] * glow_alpha * (0.6 - i*0.1)) for j in range(3))
                draw_rounded_rect(draw,
                    [W//2 - token_box_w//2 - glow_r, token_y - glow_r,
                     W//2 + token_box_w//2 + glow_r, token_y + token_box_h + glow_r],
                    12 + glow_r, glow_col)
        draw_rounded_rect(draw,
            [W//2 - token_box_w//2, token_y, W//2 + token_box_w//2, token_y + token_box_h],
            12, tuple(int(c * 0.2) for c in token_color), token_color, width=4)
        token_alpha = min(1.0, phase_idx / 8.0)
        token_text_color = tuple(int(token_color[j] * token_alpha) for j in range(3))
        draw.text((W//2 - token_w//2, token_y + PAD + 4), token, font=f_main, fill=token_text_color)
        if phase_idx > 15:
            label_alpha = min(1.0, (phase_idx - 15) / 8.0)
            label_color = tuple(int(c * label_alpha) for c in GREEN)
            sel_label = "Predicted Token"
            sel_w = int(draw.textlength(sel_label, font=f_small))
            draw.text((W//2 - sel_w//2, token_y - 25), sel_label, font=f_small, fill=label_color)
            sel_cn = "预测生成的词元"
            sel_cn_w = int(draw.textlength(sel_cn, font=f_cn_small))
            draw.text((W//2 - sel_cn_w//2, token_y + token_box_h + 10), sel_cn, font=f_cn_small, fill=label_color)
        if phase_idx > 25:
            full_sentence = CONTEXT + " mat"
            sentence_alpha = min(1.0, (phase_idx - 25) / 10.0)
            sent_y = 310
            sent_w = int(draw.textlength(full_sentence, font=f_main))
            sent_box_w = sent_w + PAD * 3
            box_color = tuple(int(DARK[j] * sentence_alpha) for j in range(3))
            border_color = tuple(int(GREEN[j] * sentence_alpha * 0.5) for j in range(3))
            draw_rounded_rect(draw,
                [W//2 - sent_box_w//2, sent_y, W//2 + sent_box_w//2, sent_y + 50],
                10, box_color, border_color, width=2)
            ctx_part = CONTEXT
            ctx_w_part = int(draw.textlength(ctx_part, font=f_main))
            ctx_color = tuple(int(TEXT[j] * sentence_alpha * 0.6) for j in range(3))
            draw.text((W//2 - sent_w//2, sent_y + PAD + 4), ctx_part, font=f_main, fill=ctx_color)
            token_x = W//2 - sent_w//2 + ctx_w_part
            tok_color = tuple(int(GREEN[j] * sentence_alpha) for j in range(3))
            draw.text((token_x, sent_y + PAD + 4), " mat", font=f_main, fill=tok_color)
        if phase_idx > 35:
            insight_alpha = min(1.0, (phase_idx - 35) / 8.0)
            insight_color = tuple(int(YELLOW[j] * insight_alpha) for j in range(3))
            insight = "自回归生成: 每次预测一个 Token"
            iw = int(draw.textlength(insight, font=f_cn))
            draw.text((W//2 - iw//2, 390), insight, font=f_cn, fill=insight_color)

    else:
        ctx_w = int(draw.textlength(CONTEXT, font=f_main))
        box_w = ctx_w + PAD * 3
        draw_rounded_rect(draw, [W//2 - box_w//2, 75, W//2 + box_w//2, 125],
                         10, DARK, MUTED, width=1)
        draw.text((W // 2 - ctx_w // 2, 85), CONTEXT, font=f_main, fill=tuple(int(c*0.6) for c in TEXT))
        draw.line([(W//2, 140), (W//2, 175)], fill=GREEN, width=4)
        draw.polygon([(W//2-8, 170), (W//2+8, 170), (W//2, 183)], fill=GREEN)
        token_y = 190
        token = "mat"
        token_color = GREEN
        token_w = int(draw.textlength(token, font=f_main))
        token_box_w = token_w + PAD * 4
        token_box_h = 55
        pulse = 0.3 + 0.1 * math.sin(idx * 0.5)
        for i in range(3):
            glow_r = 6 - i * 2
            glow_col = tuple(int(token_color[j] * pulse * (0.5 - i*0.15)) for j in range(3))
            draw_rounded_rect(draw,
                [W//2 - token_box_w//2 - glow_r, token_y - glow_r,
                 W//2 + token_box_w//2 + glow_r, token_y + token_box_h + glow_r],
                12 + glow_r, glow_col)
        draw_rounded_rect(draw,
            [W//2 - token_box_w//2, token_y, W//2 + token_box_w//2, token_y + token_box_h],
            12, tuple(int(c * 0.2) for c in token_color), token_color, width=4)
        draw.text((W//2 - token_w//2, token_y + PAD + 4), token, font=f_main, fill=token_color)
        sel_label = "Predicted Token"
        sel_w = int(draw.textlength(sel_label, font=f_small))
        draw.text((W//2 - sel_w//2, token_y - 25), sel_label, font=f_small, fill=GREEN)
        sel_cn = "预测生成的词元"
        sel_cn_w = int(draw.textlength(sel_cn, font=f_cn_small))
        draw.text((W//2 - sel_cn_w//2, token_y + token_box_h + 10), sel_cn, font=f_cn_small, fill=GREEN)
        full_sentence = CONTEXT + " mat"
        sent_y = 310
        sent_w = int(draw.textlength(full_sentence, font=f_main))
        sent_box_w = sent_w + PAD * 3
        draw_rounded_rect(draw,
            [W//2 - sent_box_w//2, sent_y, W//2 + sent_box_w//2, sent_y + 50],
            10, DARK, tuple(int(c * 0.5) for c in GREEN), width=2)
        ctx_part = CONTEXT
        draw.text((W//2 - sent_w//2, sent_y + PAD + 4), ctx_part, font=f_main, fill=tuple(int(c*0.6) for c in TEXT))
        token_x = W//2 - sent_w//2 + ctx_w
        draw.text((token_x, sent_y + PAD + 4), " mat", font=f_main, fill=GREEN)
        insight = "自回归生成: 每次预测一个 Token"
        iw = int(draw.textlength(insight, font=f_cn))
        draw.text((W//2 - iw//2, 390), insight, font=f_cn, fill=YELLOW)

    return img


def main():
    os.makedirs("docs/coursewares/week1/imgs", exist_ok=True)
    builder = GIFBuilder(width=W, height=H, fps=FPS)
    for i in range(165):
        builder.add_frame(make_frame(i))
    builder.save("docs/coursewares/week1/imgs/gif_next_token_prediction.gif", num_colors=128)
    print("Saved to docs/coursewares/week1/imgs/gif_next_token_prediction.gif")


if __name__ == "__main__":
    main()
