#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
游戏配置文件 - 所有常量和设置集中管理
将散落在代码各处的魔数统一到此文件，方便维护和调整
"""

# ========== 网格与窗口 ==========
CELL = 20                    # 每个格子的像素大小
DEFAULT_WIDTH = 800           # 默认窗口宽度
DEFAULT_HEIGHT = 600          # 默认窗口高度
MIN_WIDTH = 400               # 最小窗口宽度
MIN_HEIGHT = 300              # 最小窗口高度
FPS = 60                      # 目标帧率

# ========== 颜色定义 ==========
BLACK = (0, 0, 0)
CYBER_GREEN = (0, 255, 204)
DARK_BG = (3, 13, 20)

# ========== 难度设置 ==========
DIFFICULTIES = {
    'easy':   {'speed': 150, 'obs_per_level': 1,  'label': '简单'},
    'normal': {'speed': 110, 'obs_per_level': 2,  'label': '普通'},
    'hard':   {'speed': 75,  'obs_per_level': 3,  'label': '困难'},
}

# ========== 分数与连击 ==========
FOOD_SCORE_BASE = 10          # 普通食物基础分
FOOD_SCORE_PER_LEVEL = 2      # 每级额外加分
SUPER_SCORE_BASE = 50         # 超级食物基础分
SUPER_SCORE_PER_LEVEL = 5     # 超级食物每级额外加分
COMBO_TIMEOUT = 2000          # 连击超时时间（毫秒）
MAX_COMBO = 10                # 最大连击倍数
COMBO_BONUS_PER = 0.2         # 每级连击额外加成比例（20%）
LEVEL_UP_THRESHOLD = 10       # 每增加多少节蛇身升一级

# ========== 超级食物 ==========
SUPER_FOOD_CHANCE = 0.15      # 每次吃普通食物后出现超级食物的概率
SUPER_FOOD_LIFETIME = 300     # 超级食物持续帧数

# ========== 障碍物 ==========
BASE_OBSTACLES = 10           # 基础障碍物数量
SAFE_ZONE = 5                 # 蛇出生点周围的安全区域半径
MAX_OBSTACLE_TRIES = 1000     # 障碍物生成最大尝试次数
MAX_FOOD_TRIES = 500          # 食物生成最大尝试次数

# ========== 视觉特效 ==========
SHAKE_DECAY = 0.9             # 屏幕震动衰减系数（每帧乘以此值）
MAX_TRAILS_MULTIPLIER = 3     # 拖尾数量 = 蛇身长度 × 此系数
COMBO_POPUP_FRAMES = 60       # 连击弹窗显示持续帧数

# ========== 存档 ==========
SAVE_FILE = 'snake_save.json' # 最高分存档文件名
