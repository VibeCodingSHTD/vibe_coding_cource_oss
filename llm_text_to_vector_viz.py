import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from mpl_toolkits.mplot3d import Axes3D
import matplotlib.patches as mpatches

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 创建图形
fig = plt.figure(figsize=(14, 10))

# ===== 左侧面板：文本到向量的转换流程 =====
ax1 = fig.add_subplot(121)
ax1.set_xlim(0, 10)
ax1.set_ylim(0, 10)
ax1.axis('off')
ax1.set_title('文本 → 向量转换过程', fontsize=16, fontweight='bold', pad=20)

# 输入文本框
text_box = FancyBboxPatch((0.5, 7.5), 4, 1.5, boxstyle="round,pad=0.1", 
                           facecolor='#E3F2FD', edgecolor='#1976D2', linewidth=2)
ax1.add_patch(text_box)
ax1.text(2.5, 8.5, '输入文本', fontsize=12, fontweight='bold', ha='center', va='center', color='#1976D2')
ax1.text(2.5, 8.0, '"今天天气很好"', fontsize=10, ha='center', va='center', color='#333')

# 箭头1
arrow1 = FancyArrowPatch((2.5, 7.5), (2.5, 6.2), arrowstyle='->', mutation_scale=20, 
                         linewidth=2, color='#1976D2')
ax1.add_patch(arrow1)
ax1.text(3.2, 6.9, '分词/编码', fontsize=9, color='#666', style='italic')

# Token化框
token_box = FancyBboxPatch((0.5, 4.7), 4, 1.5, boxstyle="round,pad=0.1", 
                            facecolor='#FFF3E0', edgecolor='#F57C00', linewidth=2)
ax1.add_patch(token_box)
ax1.text(2.5, 5.7, 'Token 序列', fontsize=12, fontweight='bold', ha='center', va='center', color='#F57C00')
ax1.text(2.5, 5.2, '[今天, 天气, 很好]', fontsize=10, ha='center', va='center', color='#333')

# 箭头2
arrow2 = FancyArrowPatch((2.5, 4.7), (2.5, 3.4), arrowstyle='->', mutation_scale=20, 
                         linewidth=2, color='#F57C00')
ax1.add_patch(arrow2)
ax1.text(3.8, 4.1, '神经网络编码', fontsize=9, color='#666', style='italic')

# 向量输出框
vector_box = FancyBboxPatch((0.5, 1.9), 4, 1.5, boxstyle="round,pad=0.1", 
                             facecolor='#E8F5E9', edgecolor='#388E3C', linewidth=2)
ax1.add_patch(vector_box)
ax1.text(2.5, 2.9, '语义向量', fontsize=12, fontweight='bold', ha='center', va='center', color='#388E3C')
ax1.text(2.5, 2.4, '[0.23, -0.56, 0.89, ...]', fontsize=9, ha='center', va='center', color='#333')
ax1.text(2.5, 2.0, '768维或更高', fontsize=8, ha='center', va='center', color='#666', style='italic')

# 右侧说明
info_box = FancyBboxPatch((5.5, 2), 4, 6), 
ax1.text(7.5, 8.5, '关键概念', fontsize=13, fontweight='bold', ha='center', color='#333')
concepts = [
    '• 文本被分割成tokens',
    '• 通过复杂算法（如Transformer）',
    '• 生成高维向量表示',
    '• 向量位置 = 语义含义',
    '• 向量越近 → 语义越近'
]
for i, concept in enumerate(concepts):
    ax1.text(5.7, 7.8 - i*0.6, concept, fontsize=10, color='#555')

# ===== 右侧面板：3D语义空间可视化 =====
ax2 = fig.add_subplot(122, projection='3d')

# 设置随机种子保证可重复
np.random.seed(42)

# 生成语义向量点
# 类别1：天气相关（聚集在一起）
weather_points = np.array([
    [2.0, 3.0, 2.5],
    [2.3, 2.8, 2.7],
    [1.8, 3.2, 2.3],
    [2.1, 2.9, 2.6],
])
weather_labels = ['今天天气很好', '明天会下雨', '阳光明媚', '温度适宜']

# 类别2：食物相关（聚集在一起，远离天气）
food_points = np.array([
    [6.0, 5.0, 4.5],
    [6.2, 5.3, 4.3],
    [5.8, 4.8, 4.7],
    [6.1, 5.1, 4.4],
])
food_labels = ['这个菜很美味', '味道不错', '我喜欢吃辣', '餐厅推荐']

# 类别3：技术相关（另一个区域）
tech_points = np.array([
    [3.0, 6.0, 6.0],
    [3.2, 6.2, 5.8],
    [2.8, 5.9, 6.1],
])
tech_labels = ['Python编程', '机器学习', '神经网络']

# 绘制所有点
ax2.scatter(weather_points[:, 0], weather_points[:, 1], weather_points[:, 2], 
           c='#2196F3', s=150, alpha=0.8, label='天气相关', depthshade=False)
ax2.scatter(food_points[:, 0], food_points[:, 1], food_points[:, 2], 
           c='#FF9800', s=150, alpha=0.8, label='食物相关', depthshade=False)
ax2.scatter(tech_points[:, 0], tech_points[:, 1], tech_points[:, 2], 
           c='#4CAF50', s=150, alpha=0.8, label='技术相关', depthshade=False)

# 添加标签
for i, label in enumerate(weather_labels):
    ax2.text(weather_points[i, 0], weather_points[i, 1], weather_points[i, 2]+0.3, 
             label, fontsize=8, color='#1976D2')
for i, label in enumerate(food_labels):
    ax2.text(food_points[i, 0], food_points[i, 1], food_points[i, 2]+0.3, 
             label, fontsize=8, color='#F57C00')
for i, label in enumerate(tech_labels):
    ax2.text(tech_points[i, 0], tech_points[i, 1], tech_points[i, 2]+0.3, 
             label, fontsize=8, color='#388E3C')

# 绘制连接线展示语义相似度（同类别内的点连接）
for i in range(len(weather_points)):
    for j in range(i+1, len(weather_points)):
        ax2.plot3D([weather_points[i, 0], weather_points[j, 0]],
                  [weather_points[i, 1], weather_points[j, 1]],
                  [weather_points[i, 2], weather_points[j, 2]], 
                  'b--', alpha=0.3, linewidth=1)

for i in range(len(food_points)):
    for j in range(i+1, len(food_points)):
        ax2.plot3D([food_points[i, 0], food_points[j, 0]],
                  [food_points[i, 1], food_points[j, 1]],
                  [food_points[i, 2], food_points[j, 2]], 
                  'orange', linestyle='--', alpha=0.3, linewidth=1)

# 设置坐标轴
ax2.set_xlabel('维度 X', fontsize=10)
ax2.set_ylabel('维度 Y', fontsize=10)
ax2.set_zlabel('维度 Z', fontsize=10)
ax2.set_title('语义向量空间\n（向量距离近 = 语义相似）', fontsize=14, fontweight='bold', pad=20)

# 添加图例
ax2.legend(loc='upper left', fontsize=9)

# 添加说明文字
fig.text(0.5, 0.02, '大语言模型将文本转换为高维向量，相似的文本在向量空间中距离更近', 
         ha='center', fontsize=12, style='italic', color='#666')

plt.tight_layout()
plt.subplots_adjust(bottom=0.08)
plt.savefig('llm_text_to_vector.png', dpi=150, bbox_inches='tight', facecolor='white')
# plt.show()  # 不显示GUI，直接保存

print("可视化已保存为 llm_text_to_vector.png")
