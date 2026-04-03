#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
视觉特效模块 - 粒子爆炸效果与蛇身拖尾残影
提供游戏中所有动态视觉效果
"""

import pygame
import math
import random


class Particle:
    """
    粒子效果类
    用于食物爆炸、死亡等场景的粒子动画
    粒子具有位置、速度、生命值和颜色属性，随时间衰减直至消亡
    """

    def __init__(self, x: float, y: float, color: tuple, size: float = 4):
        """
        创建一个粒子

        参数:
            x     - 初始 X 坐标（像素）
            y     - 初始 Y 坐标（像素）
            color - 粒子颜色 (R, G, B)
            size  - 初始大小（像素）
        """
        self.x = x
        self.y = y
        # 随机方向和速度
        angle = random.random() * math.pi * 2
        speed = 1.5 + random.random() * 4
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = 1.0               # 生命值 (1.0=满, 0.0=消亡)
        self.color = color
        self.size = size + random.random() * 4  # 加上随机偏移让粒子大小不一

    def update(self) -> bool:
        """
        更新粒子状态

        返回:
            True 表示粒子仍然存活，False 表示应移除
        """
        self.x += self.vx             # 按速度移动
        self.y += self.vy
        self.vx *= 0.94               # 摩擦力减速
        self.vy *= 0.94
        self.life -= 0.03             # 生命衰减
        return self.life > 0.05

    def draw(self, surface: pygame.Surface):
        """在指定表面上绘制粒子（带透明度）"""
        alpha = int(self.life * 255)
        color = (*self.color[:3], alpha)
        size = max(1, int(self.size * self.life))  # 随生命值缩小

        # 在临时透明表面上绘制圆形粒子
        dim = size * 2 + 4
        temp_surf = pygame.Surface((dim, dim), pygame.SRCALPHA)
        pygame.draw.circle(temp_surf, color, (size + 2, size + 2), size)
        surface.blit(temp_surf, (self.x - size - 2, self.y - size - 2))


class Trail:
    """
    蛇身拖尾残影效果
    蛇头经过的位置会留下逐渐消散的光点，增强运动感
    """

    def __init__(self, x: float, y: float, size: float):
        """
        创建一个拖尾残影

        参数:
            x     - 残影中心 X 坐标（像素）
            y     - 残影中心 Y 坐标（像素）
            size  - 残影初始大小（像素）
        """
        self.x = x
        self.y = y
        self.life = 1.0   # 生命值 (1.0=满, 0.0=消亡)
        self.size = size

    def update(self) -> bool:
        """
        更新残影状态

        返回:
            True 表示残影仍然可见，False 表示应移除
        """
        self.life -= 0.06  # 拖尾衰减比粒子快
        return self.life > 0.02

    def draw(self, surface: pygame.Surface, glow_color: tuple):
        """
        在指定表面上绘制拖尾残影

        参数:
            surface    - 绘制目标表面
            glow_color - 皮肤发光颜色 (R, G, B)，用于残影颜色
        """
        alpha = int(self.life * 0.3 * 255)  # 拖尾透明度较低
        color = (*glow_color[:3], alpha)
        size = max(1, int(self.size * self.life / 2))

        temp_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        pygame.draw.circle(temp_surf, color, (size, size), size)
        surface.blit(temp_surf, (self.x - size, self.y - size))
