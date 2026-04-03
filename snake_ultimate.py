#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Snake Ultimate - 贪吃蛇终极版
程序入口文件 - 启动游戏主循环

功能特性:
  - 6种炫酷皮肤 (TAB切换)
  - 3种难度等级 (暂停中按D切换)
  - 连击系统 (2秒内连续进食获得分数加成)
  - 视觉特效 (粒子爆炸、拖尾残影、屏幕震动)
  - 完整音效系统 (程序化生成，无需外部文件)
  - 最高分自动保存

操作方式:
  方向键/WASD - 移动
  空格 - 暂停/继续
  TAB - 切换皮肤
  M - 静音/开启音效
  R - 重新开始
  D (暂停中) - 切换难度
  鼠标点击 - 开始/重新开始
"""

from game import SnakeGame


def main():
    """程序入口：创建游戏实例并启动主循环"""
    game = SnakeGame()
    game.run()


if __name__ == "__main__":
    main()
