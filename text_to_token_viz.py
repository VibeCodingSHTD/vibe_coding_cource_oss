#!/usr/bin/env python3
"""
可视化：Subword Tokenization 的核心机制
展示高频词 vs 低频词的差异化处理方式
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, Rectangle
import numpy as np

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['PingFang SC', 'Hiragino Sans GB', 'SimHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

# 配色方案
COLORS = {
    'bg': '#FAFAFA',
    'text': '#212121',
    'muted': '#757575',
    'arrow': '#616161',
    # 高频词 - 保持完整（深色）
    'freq_high': '#1565C0',      # 深蓝
    'freq_high_bg': '#E3F2FD',   # 浅蓝
    # 中频词 - 可能拆分（中等）
    'freq_med': '#F57C00',       # 橙色
    'freq_med_bg': '#FFF3E0',    # 浅橙
    # 低频/生僻词 - 必定拆分（醒目色）
    'freq_low': '#C62828',       # 深红
    'freq_low_bg': '#FFEBEE',    # 浅红
    # 标点/符号
    'punct': '#616161',
    'punct_bg': '#F5F5F5',
}

def create_subword_viz():
    fig, ax = plt.subplots(figsize=(14, 11))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 11)
    ax.set_facecolor(COLORS['bg'])
    ax.axis('off')
    
    # 标题
    ax.text(7, 10.5, 'Subword Tokenization 核心机制', 
            fontsize=18, fontweight='bold', ha='center', va='top', color=COLORS['text'])
    ax.text(7, 10.1, '高频词保持完整，生僻词拆分为子词单元', 
            fontsize=11, ha='center', va='top', color=COLORS['muted'])
    
    # ========== 示例1: 英文句子 ==========
    y_eng = 8.5
    
    # 原始文本
    eng_text = 'The transformer architecture enables unparalleled performance'
    ax.text(7, y_eng+0.5, f'原文: "{eng_text}"', fontsize=11, 
            ha='center', va='center', color=COLORS['muted'], style='italic')
    
    # Token 分解展示
    eng_tokens = [
        # (token, type, width_factor)
        ('The', 'high', 1.0),
        ('transformer', 'high', 1.4),
        ('architecture', 'high', 1.5),
        ('enables', 'high', 1.2),
        ('un', 'low', 0.6),        # 生僻词拆分
        ('parallele', 'low', 1.0), # un-parallel-ed
        ('ed', 'low', 0.5),
        ('performance', 'high', 1.5),
    ]
    
    x_start = 1.5
    y_token = y_eng - 0.3
    
    for i, (token, freq_type, width) in enumerate(eng_tokens):
        w = width * 0.9
        
        if freq_type == 'high':
            bg_color = COLORS['freq_high_bg']
            border_color = COLORS['freq_high']
            text_color = COLORS['freq_high']
        else:
            bg_color = COLORS['freq_low_bg']
            border_color = COLORS['freq_low']
            text_color = COLORS['freq_low']
        
        # 绘制 token 框
        rect = FancyBboxPatch((x_start, y_token-0.35), w, 0.7,
                              boxstyle="round,pad=0.02,rounding_size=0.08",
                              facecolor=bg_color,
                              edgecolor=border_color,
                              linewidth=2)
        ax.add_patch(rect)
        
        # 绘制 token 文本
        ax.text(x_start + w/2, y_token, token, fontsize=10, fontweight='bold',
                ha='center', va='center', color=text_color, family='monospace')
        
        # 添加连接虚线（如果是拆分词的一部分）
        if freq_type == 'low' and i > 0 and eng_tokens[i-1][1] == 'low':
            ax.plot([x_start-0.15, x_start], [y_token, y_token], 
                   '--', color=COLORS['freq_low'], linewidth=1.5, alpha=0.6)
        
        x_start += w + 0.15
    
    # 示例1标签
    ax.text(0.3, y_eng, '英文示例', fontsize=9, fontweight='bold', 
            ha='left', va='center', color=COLORS['text'], rotation=90)
    
    # 添加 "unparalleled" 注释
    ax.annotate('生僻词 "unparalleled"\n被拆分为 3 个 subword', 
                xy=(7.5, y_token), xytext=(9.5, y_token-1.2),
                fontsize=8, ha='center', va='center', color=COLORS['freq_low'],
                arrowprops=dict(arrowstyle='->', color=COLORS['freq_low'], lw=1.5),
                bbox=dict(boxstyle='round,pad=0.3', facecolor=COLORS['freq_low_bg'], 
                         edgecolor=COLORS['freq_low'], linewidth=1))
    
    # ========== 示例2: 中文句子 ==========
    y_cn = 5.8
    
    cn_text = '自然语言处理是人工智能的核心技术'
    ax.text(7, y_cn+0.5, f'原文: "{cn_text}"', fontsize=11, 
            ha='center', va='center', color=COLORS['muted'], style='italic')
    
    # 中文 token 分解
    cn_tokens = [
        ('自然', 'high'),
        ('语言', 'high'),
        ('处理', 'high'),
        ('是', 'high'),
        ('人工', 'high'),
        ('智能', 'high'),
        ('的', 'high'),
        ('核心', 'high'),
        ('技术', 'high'),
    ]
    
    x_start = 2.5
    y_token = y_cn - 0.3
    box_width = 1.0
    
    for token, freq_type in cn_tokens:
        bg_color = COLORS['freq_high_bg']
        border_color = COLORS['freq_high']
        text_color = COLORS['freq_high']
        
        rect = FancyBboxPatch((x_start, y_token-0.35), box_width, 0.7,
                              boxstyle="round,pad=0.02,rounding_size=0.08",
                              facecolor=bg_color,
                              edgecolor=border_color,
                              linewidth=2)
        ax.add_patch(rect)
        
        ax.text(x_start + box_width/2, y_token, token, fontsize=11, fontweight='bold',
                ha='center', va='center', color=text_color)
        
        x_start += box_width + 0.15
    
    ax.text(0.3, y_cn, '中文示例', fontsize=9, fontweight='bold', 
            ha='left', va='center', color=COLORS['text'], rotation=90)
    
    # 中文注释
    ax.text(7, y_cn-0.9, '中文高频词通常保持为双字词或单字，数量级与"词"相当', 
            fontsize=9, ha='center', va='center', color=COLORS['freq_high'])
    
    # ========== 核心机制说明 ==========
    y_mechanism = 3.5
    
    # 机制框
    mech_rect = FancyBboxPatch((1, y_mechanism-1.3), 12, 2.2,
                               boxstyle="round,pad=0.05,rounding_size=0.2",
                               facecolor='white',
                               edgecolor='#9E9E9E',
                               linewidth=1.5)
    ax.add_patch(mech_rect)
    
    ax.text(7, y_mechanism+0.7, 'Subword Tokenization 设计原理', 
            fontsize=12, fontweight='bold', ha='center', va='center', color=COLORS['text'])
    
    # 三列说明
    principles = [
        ('词汇表控制', [
            '• 避免 100万+ 单词',
            '• 固定 32K-100K 词表',
            '• OOV (未登录词) 问题解决',
        ], COLORS['freq_high']),
        ('高频保留', [
            '"the", "and", "是", "的"',
            '保持为独立 Token',
            '直接映射，无需拆分',
        ], COLORS['freq_high']),
        ('低频拆分', [
            '"unparalleled"',
            '→ un + parallel + ed',
            '组合表达无限词汇',
        ], COLORS['freq_low']),
    ]
    
    for i, (title, items, color) in enumerate(principles):
        x = 2.5 + i * 4
        
        # 标题
        ax.text(x, y_mechanism+0.3, title, fontsize=10, fontweight='bold',
                ha='center', va='center', color=color)
        
        # 内容
        content = '\n'.join(items)
        ax.text(x, y_mechanism-0.5, content, fontsize=8.5,
                ha='center', va='center', color=COLORS['muted'], linespacing=1.4)
    
    # ========== 图例 ==========
    legend_y = 1.0
    
    # 高频词图例
    high_rect = FancyBboxPatch((3, legend_y-0.15), 0.4, 0.3,
                               boxstyle="round,pad=0.02",
                               facecolor=COLORS['freq_high_bg'],
                               edgecolor=COLORS['freq_high'],
                               linewidth=1.5)
    ax.add_patch(high_rect)
    ax.text(3.6, legend_y, '高频词 → 保持完整', fontsize=8, 
            ha='left', va='center', color=COLORS['text'])
    
    # 低频词图例
    low_rect = FancyBboxPatch((7, legend_y-0.15), 0.4, 0.3,
                              boxstyle="round,pad=0.02",
                              facecolor=COLORS['freq_low_bg'],
                              edgecolor=COLORS['freq_low'],
                              linewidth=1.5)
    ax.add_patch(low_rect)
    ax.text(7.6, legend_y, '低频词 → 拆分为 subword', fontsize=8, 
            ha='left', va='center', color=COLORS['text'])
    
    plt.tight_layout()
    plt.savefig('text_to_token_flow.png', dpi=150, bbox_inches='tight', 
                facecolor=COLORS['bg'], edgecolor='none')
    plt.show()
    print("✅ 可视化已保存为 text_to_token_flow.png")

if __name__ == '__main__':
    create_subword_viz()
