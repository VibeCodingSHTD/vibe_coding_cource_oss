"""
Git Worktree 演示动画
展示 git worktree 如何创建隔离工作区，让 AI 在沙盒里安全实验

Canvas: 480x480, 15fps, 180 frames (~12s, including 3s pause at end)

Phases:
  0-45   初始状态：主仓库 + 主工作区
  46-75  创建 worktree：新工作区分支从主仓库分出
  76-120 AI 在沙盒工作：代码文件被修改
  121-150 结果分支：成功 merge / 失败 remove
  151-180 最终状态 + 停顿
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
BG      = (15,  15,  25)
BLUE    = (64,  150, 255)
ORANGE  = (255, 160, 50)
GREEN   = (80,  220, 130)
RED     = (255, 100, 100)
PURPLE  = (180, 100, 255)
YELLOW  = (255, 200, 80)
TEXT    = (230, 230, 240)
MUTED   = (100, 100, 120)
DARK    = (40,  40,  55)
DARKER  = (25,  25,  35)

W, H = 480, 480
FPS  = 15

# ── Layout Constants ─────────────────────────────────────────────────────────
REPO_X = 80
REPO_Y = 100
REPO_W = 120
REPO_H = 80

MAIN_WT_X = 80
MAIN_WT_Y = 260
MAIN_WT_W = 120
MAIN_WT_H = 80

SANDBOX_X = 280  # will animate from repo_x to here
SANDBOX_Y = 260
SANDBOX_W = 120
SANDBOX_H = 80


def get_font(size: int, chinese: bool = False) -> ImageFont.FreeTypeFont:
    return find_font(size, chinese=chinese)


def draw_rounded_rect(draw, xy, radius, fill, outline=None, width=1):
    x1, y1, x2, y2 = xy
    r = radius
    
    draw.rectangle([x1+r, y1, x2-r, y2], fill=fill)
    draw.rectangle([x1, y1+r, x2, y2-r], fill=fill)
    
    draw.ellipse([x1, y1, x1+2*r, y1+2*r], fill=fill)
    draw.ellipse([x2-2*r, y1, x2, y1+2*r], fill=fill)
    draw.ellipse([x1, y2-2*r, x1+2*r, y2], fill=fill)
    draw.ellipse([x2-2*r, y2-2*r, x2, y2], fill=fill)
    
    if outline:
        draw.arc([x1, y1, x1+2*r, y1+2*r], 180, 270, fill=outline, width=width)
        draw.arc([x2-2*r, y1, x2, y1+2*r], 270, 360, fill=outline, width=width)
        draw.arc([x1, y2-2*r, x1+2*r, y2], 90, 180, fill=outline, width=width)
        draw.arc([x2-2*r, y2-2*r, x2, y2], 0, 90, fill=outline, width=width)
        draw.line([(x1+r, y1), (x2-r, y1)], fill=outline, width=width)
        draw.line([(x1+r, y2), (x2-r, y2)], fill=outline, width=width)
        draw.line([(x1, y1+r), (x1, y2-r)], fill=outline, width=width)
        draw.line([(x2, y1+r), (x2, y2-r)], fill=outline, width=width)


def draw_folder_icon(draw, cx, cy, color, scale=1.0):
    """Draw a folder icon at center position."""
    w, h = int(40 * scale), int(32 * scale)
    x1, y1 = cx - w//2, cy - h//2
    x2, y2 = x1 + w, y1 + h
    
    # Folder body
    tab_w = int(14 * scale)
    tab_h = int(6 * scale)
    draw.rectangle([x1 + tab_w, y1, x2, y2], fill=color)
    draw.polygon([
        (x1, y1 + tab_h),
        (x1 + tab_w + 4, y1 + tab_h),
        (x1 + tab_w, y1),
        (x1, y1)
    ], fill=color)
    
    # Folder tab
    draw.rectangle([x1, y1 + tab_h, x2, y2], fill=color)
    
    # Highlight
    hl = tuple(min(255, c + 30) for c in color)
    draw.rectangle([x1 + 2, y1 + tab_h + 2, x2 - 2, y1 + tab_h + 6], fill=hl)


def draw_file_icon(draw, cx, cy, color, scale=1.0):
    """Draw a document/file icon."""
    w, h = int(22 * scale), int(28 * scale)
    x1, y1 = cx - w//2, cy - h//2
    x2, y2 = x1 + w, y1 + h
    fold = int(7 * scale)
    
    draw.rectangle([x1, y1, x2, y2], fill=color)
    draw.polygon([(x2 - fold, y1), (x2, y1 + fold), (x2 - fold, y1 + fold)], fill=BG)
    draw.polygon([(x2 - fold, y1), (x2, y1 + fold), (x2 - fold, y1 + fold)], fill=tuple(max(0, c - 20) for c in color))


def draw_connection_line(draw, x1, y1, x2, y2, color, width=3, progress=1.0):
    """Draw a connecting line with optional progress animation."""
    if progress <= 0:
        return
    
    dx = x2 - x1
    dy = y2 - y1
    
    # Draw elbow connector: down then right/left
    mid_y = y1 + dy // 2
    
    # Segment 1: vertical
    seg1_end = min(1.0, progress / 0.5)
    if seg1_end > 0:
        y1_end = int(y1 + (mid_y - y1) * seg1_end)
        draw.line([(x1, y1), (x1, y1_end)], fill=color, width=width)
    
    # Segment 2: horizontal
    if progress > 0.5:
        seg2_prog = (progress - 0.5) / 0.5
        x2_end = int(x1 + (x2 - x1) * seg2_prog)
        draw.line([(x1, mid_y), (x2_end, mid_y)], fill=color, width=width)
        
        # Segment 3: vertical to destination
        if seg2_prog >= 1.0:
            seg3_prog = min(1.0, (progress - 0.75) / 0.25) if progress > 0.75 else 0
            if seg3_prog > 0:
                y3_end = int(mid_y + (y2 - mid_y) * seg3_prog)
                draw.line([(x2, mid_y), (x2, y3_end)], fill=color, width=width)
            elif progress >= 1.0:
                draw.line([(x2, mid_y), (x2, y2)], fill=color, width=width)


def draw_arrow_head(draw, x, y, direction, color, size=8):
    """Draw an arrow head. direction: 'down', 'up', 'left', 'right'"""
    if direction == 'down':
        draw.polygon([(x, y), (x - size, y - size), (x + size, y - size)], fill=color)
    elif direction == 'up':
        draw.polygon([(x, y), (x - size, y + size), (x + size, y + size)], fill=color)
    elif direction == 'right':
        draw.polygon([(x, y), (x - size, y - size), (x - size, y + size)], fill=color)
    elif direction == 'left':
        draw.polygon([(x, y), (x + size, y - size), (x + size, y + size)], fill=color)


def make_frame(idx: int) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    
    f_title = get_font(20, chinese=True)
    f_label = get_font(15, chinese=True)
    f_small = get_font(13, chinese=True)
    f_code = get_font(12)
    
    # ── Title ────────────────────────────────────────────────────────────────
    title = "Git Worktree: AI 沙盒隔离"
    tw = int(draw.textlength(title, font=f_title))
    draw.text((W // 2 - tw // 2, 20), title, font=f_title, fill=TEXT)
    
    subtitle = "主工作区不受实验性改动影响"
    sw = int(draw.textlength(subtitle, font=f_small))
    draw.text((W // 2 - sw // 2, 48), subtitle, font=f_small, fill=MUTED)
    
    # ── Phase definitions ────────────────────────────────────────────────────
    # Phase 1: 0-45   初始状态
    # Phase 2: 46-75  创建 worktree
    # Phase 3: 76-120 AI 在沙盒工作
    # Phase 4: 121-150 结果分支
    # Phase 5: 151-180 最终状态 + 停顿
    
    phase = idx
    
    # ── Draw Repository (always present) ─────────────────────────────────────
    repo_label = "Git 仓库"
    rw = int(draw.textlength(repo_label, font=f_label))
    draw.text((REPO_X + REPO_W//2 - rw//2, REPO_Y - 28), repo_label, font=f_label, fill=MUTED)
    
    draw_rounded_rect(draw, 
        [REPO_X, REPO_Y, REPO_X + REPO_W, REPO_Y + REPO_H],
        radius=8, fill=DARK, outline=BLUE, width=2)
    
    # Git branch icon inside repo
    draw.ellipse([REPO_X + REPO_W//2 - 12, REPO_Y + 15, REPO_X + REPO_W//2 + 12, REPO_Y + 39], 
                 fill=BLUE, outline=BG, width=2)
    draw.text((REPO_X + REPO_W//2 - 6, REPO_Y + 20), "git", font=f_small, fill=BG)
    
    branch_text = "main"
    bw = int(draw.textlength(branch_text, font=f_small))
    draw.text((REPO_X + REPO_W//2 - bw//2, REPO_Y + 48), branch_text, font=f_small, fill=TEXT)
    
    # ── Draw Main Worktree (always present) ──────────────────────────────────
    main_label = "主工作区"
    mw = int(draw.textlength(main_label, font=f_label))
    draw.text((MAIN_WT_X + MAIN_WT_W//2 - mw//2, MAIN_WT_Y - 28), main_label, font=f_label, fill=GREEN)
    
    # Connection: repo -> main worktree
    draw.line([(REPO_X + REPO_W//2, REPO_Y + REPO_H), 
               (MAIN_WT_X + MAIN_WT_W//2, MAIN_WT_Y)], 
              fill=GREEN, width=2)
    draw_arrow_head(draw, MAIN_WT_X + MAIN_WT_W//2, MAIN_WT_Y, 'down', GREEN, 6)
    
    draw_rounded_rect(draw,
        [MAIN_WT_X, MAIN_WT_Y, MAIN_WT_X + MAIN_WT_W, MAIN_WT_Y + MAIN_WT_H],
        radius=8, fill=DARK, outline=GREEN, width=2)
    
    # Files in main worktree
    file_colors = [BLUE, ORANGE, PURPLE]
    for i, fc in enumerate(file_colors):
        fx = MAIN_WT_X + 18 + i * 34
        fy = MAIN_WT_Y + 28
        draw_file_icon(draw, fx, fy, fc, scale=0.8)
    
    main_status = "你的代码"
    msw = int(draw.textlength(main_status, font=f_small))
    draw.text((MAIN_WT_X + MAIN_WT_W//2 - msw//2, MAIN_WT_Y + 52), main_status, font=f_small, fill=MUTED)
    
    # ── Phase 2+: Sandbox Worktree ───────────────────────────────────────────
    if phase >= 46:
        # Animate sandbox appearance
        sandbox_prog = min(1.0, (phase - 46) / 20)
        
        # Connection: repo -> sandbox (appears with animation)
        conn_prog = min(1.0, (phase - 46) / 15)
        if conn_prog > 0:
            # Draw from repo to sandbox
            start_x = REPO_X + REPO_W//2
            start_y = REPO_Y + REPO_H
            end_x = SANDBOX_X + SANDBOX_W//2
            end_y = SANDBOX_Y
            
            mid_y = start_y + (end_y - start_y) // 2
            
            # Animate the line drawing
            if conn_prog < 0.5:
                # Down from repo
                y_progress = start_y + (mid_y - start_y) * (conn_prog / 0.5)
                draw.line([(start_x, start_y), (start_x, int(y_progress))], fill=ORANGE, width=2)
            else:
                # Full down + partial right + down
                draw.line([(start_x, start_y), (start_x, mid_y)], fill=ORANGE, width=2)
                horiz_prog = (conn_prog - 0.5) / 0.5
                if horiz_prog < 0.6:
                    x_progress = start_x + (end_x - start_x) * (horiz_prog / 0.6)
                    draw.line([(start_x, mid_y), (int(x_progress), mid_y)], fill=ORANGE, width=2)
                else:
                    draw.line([(start_x, mid_y), (end_x, mid_y)], fill=ORANGE, width=2)
                    vert_prog = (horiz_prog - 0.6) / 0.4
                    y_progress = mid_y + (end_y - mid_y) * vert_prog
                    draw.line([(end_x, mid_y), (end_x, int(y_progress))], fill=ORANGE, width=2)
            
            if conn_prog >= 1.0:
                draw_arrow_head(draw, end_x, end_y, 'down', ORANGE, 6)
        
        # Sandbox box with fade-in
        alpha = sandbox_prog
        box_color = tuple(int(DARK[i] + (DARKER[i] - DARK[i]) * (1 - alpha)) for i in range(3))
        
        sandbox_label = "AI 沙盒"
        sl = int(draw.textlength(sandbox_label, font=f_label))
        label_color = tuple(int(MUTED[i] + (ORANGE[i] - MUTED[i]) * alpha) for i in range(3))
        draw.text((SANDBOX_X + SANDBOX_W//2 - sl//2, SANDBOX_Y - 28), 
                  sandbox_label, font=f_label, fill=label_color)
        
        outline_color = tuple(int(MUTED[i] + (ORANGE[i] - MUTED[i]) * alpha) for i in range(3))
        draw_rounded_rect(draw,
            [SANDBOX_X, SANDBOX_Y, SANDBOX_X + SANDBOX_W, SANDBOX_Y + SANDBOX_H],
            radius=8, fill=DARK, outline=outline_color, width=2)
        
        # Files in sandbox (copied from main)
        for i, fc in enumerate(file_colors):
            fx = SANDBOX_X + 18 + i * 34
            fy = SANDBOX_Y + 28
            file_alpha = max(0, min(1, (sandbox_prog - 0.3) / 0.7))
            faded_color = tuple(int(fc[j] * file_alpha + DARK[j] * (1 - file_alpha)) for j in range(3))
            draw_file_icon(draw, fx, fy, faded_color, scale=0.8)
        
        sandbox_status = "实验分支"
        ssw = int(draw.textlength(sandbox_status, font=f_small))
        status_color = tuple(int(MUTED[i] + (TEXT[i] - MUTED[i]) * alpha) for i in range(3))
        draw.text((SANDBOX_X + SANDBOX_W//2 - ssw//2, SANDBOX_Y + 52), 
                  sandbox_status, font=f_small, fill=status_color)
    
    # ── Phase 3: AI Working in Sandbox ───────────────────────────────────────
    if phase >= 76:
        work_prog = min(1.0, (phase - 76) / 30)
        
        # AI indicator above sandbox
        ai_pulse = abs((phase % 20) - 10) / 10  # 0->1->0
        ai_color = tuple(int(ORANGE[i] * (0.5 + 0.5 * ai_pulse)) for i in range(3))
        ai_label = "AI 工作中..."
        ai_w = int(draw.textlength(ai_label, font=f_small))
        draw.text((SANDBOX_X + SANDBOX_W//2 - ai_w//2, SANDBOX_Y - 52), 
                  ai_label, font=f_small, fill=ai_color)
        
        # Files being modified in sandbox
        if work_prog > 0.2:
            # File 1 turns orange (being modified)
            mod1_prog = min(1.0, (work_prog - 0.2) / 0.3)
            fx1 = SANDBOX_X + 18 + 0 * 34
            fy1 = SANDBOX_Y + 28
            mod_color1 = tuple(int(BLUE[i] * (1 - mod1_prog) + ORANGE[i] * mod1_prog) for i in range(3))
            draw_file_icon(draw, fx1, fy1, mod_color1, scale=0.8)
            
            # Sparkle effect
            if mod1_prog > 0.5:
                spark_alpha = (mod1_prog - 0.5) / 0.5
                spark_color = tuple(int(ORANGE[i] * spark_alpha + BG[i] * (1 - spark_alpha)) for i in range(3))
                draw.polygon([
                    (fx1, fy1 - 18), (fx1 + 3, fy1 - 12), (fx1 + 9, fy1 - 12),
                    (fx1 + 4, fy1 - 8), (fx1 + 6, fy1 - 2), (fx1, fy1 - 5),
                    (fx1 - 6, fy1 - 2), (fx1 - 4, fy1 - 8), (fx1 - 9, fy1 - 12),
                    (fx1 - 3, fy1 - 12)
                ], fill=spark_color)
        
        if work_prog > 0.5:
            # File 2 turns red (error/experiment)
            mod2_prog = min(1.0, (work_prog - 0.5) / 0.3)
            fx2 = SANDBOX_X + 18 + 1 * 34
            fy2 = SANDBOX_Y + 28
            mod_color2 = tuple(int(ORANGE[i] * (1 - mod2_prog) + RED[i] * mod2_prog) for i in range(3))
            draw_file_icon(draw, fx2, fy2, mod_color2, scale=0.8)
        
        if work_prog > 0.8:
            # File 3 turns green (fixed/working)
            mod3_prog = min(1.0, (work_prog - 0.8) / 0.2)
            fx3 = SANDBOX_X + 18 + 2 * 34
            fy3 = SANDBOX_Y + 28
            mod_color3 = tuple(int(PURPLE[i] * (1 - mod3_prog) + GREEN[i] * mod3_prog) for i in range(3))
            draw_file_icon(draw, fx3, fy3, mod_color3, scale=0.8)
    
    # ── Phase 4: Results ─────────────────────────────────────────────────────
    if phase >= 121:
        result_prog = min(1.0, (phase - 121) / 20)
        
        # Show two outcome paths
        # Left path: Success -> merge
        # Right path: Fail -> remove
        
        # Success path (left side)
        success_y = SANDBOX_Y + SANDBOX_H + 40
        success_x = SANDBOX_X + SANDBOX_W//2 - 50
        
        # Arrow from sandbox to success
        arrow_prog = min(1.0, result_prog / 0.5)
        if arrow_prog > 0:
            start_y = SANDBOX_Y + SANDBOX_H
            end_y = success_y - 15
            curr_y = start_y + (end_y - start_y) * arrow_prog
            draw.line([(success_x, start_y), (success_x, int(curr_y))], fill=GREEN, width=2)
            if arrow_prog >= 1.0:
                draw_arrow_head(draw, success_x, end_y + 10, 'down', GREEN, 6)
        
        # Success label
        succ_label = "✓ 成功 → merge"
        succ_color = tuple(int(MUTED[i] + (GREEN[i] - MUTED[i]) * result_prog) for i in range(3))
        succ_w = int(draw.textlength(succ_label, font=f_small))
        draw.text((success_x - succ_w//2, success_y), succ_label, font=f_small, fill=succ_color)
        
        # Failure path (right side)
        fail_x = SANDBOX_X + SANDBOX_W//2 + 50
        
        # Arrow from sandbox to fail
        if arrow_prog > 0:
            start_y = SANDBOX_Y + SANDBOX_H
            end_y = success_y - 15
            curr_y = start_y + (end_y - start_y) * arrow_prog
            draw.line([(fail_x, start_y), (fail_x, int(curr_y))], fill=RED, width=2)
            if arrow_prog >= 1.0:
                draw_arrow_head(draw, fail_x, end_y + 10, 'down', RED, 6)
        
        # Fail label
        fail_label = "✗ 失败 → remove"
        fail_color = tuple(int(MUTED[i] + (RED[i] - MUTED[i]) * result_prog) for i in range(3))
        fail_w = int(draw.textlength(fail_label, font=f_small))
        draw.text((fail_x - fail_w//2, success_y), fail_label, font=f_small, fill=fail_color)
        
        # Main worktree shield indicator
        if result_prog > 0.5:
            shield_alpha = (result_prog - 0.5) / 0.5
            shield_color = tuple(int(MUTED[i] + (GREEN[i] - MUTED[i]) * shield_alpha) for i in range(3))
            shield_label = "🛡 主工作区安全"
            shield_w = int(draw.textlength(shield_label, font=f_small))
            draw.text((MAIN_WT_X + MAIN_WT_W//2 - shield_w//2, MAIN_WT_Y + MAIN_WT_H + 15), 
                      shield_label, font=f_small, fill=shield_color)
    
    # ── Phase 5: Final pause with command hint ───────────────────────────────
    if phase >= 151:
        cmd_alpha = min(1.0, (phase - 151) / 15)
        cmd_color = tuple(int(MUTED[i] + (TEXT[i] - MUTED[i]) * cmd_alpha) for i in range(3))
        
        cmd_text = "git worktree add ../sandbox -b experiment"
        cmd_w = int(draw.textlength(cmd_text, font=f_code))
        
        # Command box background
        box_pad = 8
        draw_rounded_rect(draw,
            [W//2 - cmd_w//2 - box_pad, H - 55, W//2 + cmd_w//2 + box_pad, H - 30],
            radius=4, fill=DARK, outline=MUTED, width=1)
        draw.text((W//2 - cmd_w//2, H - 50), cmd_text, font=f_code, fill=cmd_color)
    
    # ── Phase indicators (timeline) ──────────────────────────────────────────
    timeline_y = H - 80
    phases = ["初始化", "创建", "实验", "收尾"]
    phase_width = W // len(phases)
    
    current_phase_idx = 0
    if phase >= 46:
        current_phase_idx = 1
    if phase >= 76:
        current_phase_idx = 2
    if phase >= 121:
        current_phase_idx = 3
    
    for i, p_name in enumerate(phases):
        px = i * phase_width + phase_width // 2
        
        # Dot
        if i <= current_phase_idx:
            dot_color = GREEN if i < current_phase_idx else ORANGE
            draw.ellipse([px - 5, timeline_y - 5, px + 5, timeline_y + 5], fill=dot_color)
        else:
            draw.ellipse([px - 5, timeline_y - 5, px + 5, timeline_y + 5], outline=MUTED, width=1)
        
        # Label
        pw = int(draw.textlength(p_name, font=f_small))
        label_color = TEXT if i <= current_phase_idx else MUTED
        draw.text((px - pw//2, timeline_y + 12), p_name, font=f_small, fill=label_color)
        
        # Connection line
        if i < len(phases) - 1:
            next_px = (i + 1) * phase_width + phase_width // 2
            line_color = GREEN if i < current_phase_idx else MUTED
            draw.line([(px + 6, timeline_y), (next_px - 6, timeline_y)], fill=line_color, width=1)
    
    return img


def main():
    os.makedirs("docs/coursewares/week3", exist_ok=True)
    builder = GIFBuilder(width=W, height=H, fps=FPS)
    
    for i in range(180):
        builder.add_frame(make_frame(i))
    
    builder.save("docs/coursewares/week3/git_worktree_demo.gif", num_colors=128)
    print("Saved: docs/coursewares/week3/git_worktree_demo.gif")


if __name__ == "__main__":
    main()
