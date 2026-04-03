#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
皮肤定义与颜色工具模块
包含所有蛇皮肤的外观参数和 HSL/RGB 颜色转换函数
"""

import math


# ========== 皮肤定义 ==========
# 每种皮肤包含以下字段:
#   name       - 皮肤中文名称
#   glow       - 发光/粒子颜色 (RGB)
#   eye        - 蛇眼颜色 (RGB)
#   color_func - 体色计算函数 (参数: i=节段索引, n=蛇总长, frame=当前帧号)
#                返回 (h, s, l) 或 (r, g, b)，取决于 hsl 字段
#   head       - 蛇头颜色 (RGB)，None 表示使用 color_func 计算
#   hsl        - 是否为 HSL 模式（True 时 color_func 返回 HSL 需转换）
SKINS = {
    'cyber': {
        'name': '赛博霓虹',
        'glow': (0, 255, 204),
        'eye': (5, 14, 20),
        'color_func': lambda i, n, frame: (
            0,
            max(0, 255 - int(i / max(n, 1) * 50)),
            max(0, 204 - int(i / max(n, 1) * 40))
        ),
        'head': (0, 255, 204)
    },
    'rainbow': {
        'name': '彩虹',
        'glow': (255, 0, 255),
        'eye': (0, 0, 0),
        'color_func': lambda i, n, frame: (
            int((i / max(n, 1) * 360 + frame * 3) % 360),
            100,
            60
        ),
        'head': None,
        'hsl': True
    },
    'fire': {
        'name': '烈焰',
        'glow': (255, 51, 0),
        'eye': (0, 0, 0),
        'color_func': lambda i, n, frame: (
            int(30 - i / max(n, 1) * 30),
            100,
            int(60 - i / max(n, 1) * 30)
        ),
        'head': (255, 102, 0),
        'hsl': True
    },
    'pixel': {
        'name': '像素绿',
        'glow': (0, 255, 0),
        'eye': (0, 0, 0),
        'color_func': lambda i, n, frame: (
            0,
            int(220 - i / max(n, 1) * 120),
            0
        ),
        'head': (0, 255, 0)
    },
    'skull': {
        'name': '暗夜骷髅',
        'glow': (153, 102, 204),
        'eye': (255, 0, 102),
        'color_func': lambda i, n, frame: (
            int(260 + i / max(n, 1) * 20),
            int(60 - i / max(n, 1) * 30),
            int(35 - i / max(n, 1) * 15)
        ),
        'head': (153, 102, 204),
        'hsl': True
    },
    'neon': {
        'name': '极光',
        'glow': (0, 255, 255),
        'eye': (0, 17, 34),
        'color_func': lambda i, n, frame: (
            int(180 + math.sin(frame * 0.1 + i * 0.5) * 40),
            100,
            int(55 + i / max(n, 1) * 15)
        ),
        'head': (0, 255, 255),
        'hsl': True
    }
}


def hsl_to_rgb(h: float, s: float, l: float) -> tuple:
    """
    将 HSL 颜色空间转换为 RGB 颜色空间

    参数:
        h - 色相 (0-360)
        s - 饱和度 (0-100)
        l - 亮度 (0-100)

    返回:
        (r, g, b) 元组，每个分量范围 0-255
    """
    h = h % 360
    s = max(0, min(100, s)) / 100
    l = max(0, min(100, l)) / 100

    # 计算色度、中间值和亮度偏移
    c = (1 - abs(2 * l - 1)) * s
    x = c * (1 - abs((h / 60) % 2 - 1))
    m = l - c / 2

    # 根据色相区间确定 RGB 分量
    if 0 <= h < 60:
        r, g, b = c, x, 0
    elif 60 <= h < 120:
        r, g, b = x, c, 0
    elif 120 <= h < 180:
        r, g, b = 0, c, x
    elif 180 <= h < 240:
        r, g, b = 0, x, c
    elif 240 <= h < 300:
        r, g, b = x, 0, c
    else:
        r, g, b = c, 0, x

    return (int((r + m) * 255), int((g + m) * 255), int((b + m) * 255))
