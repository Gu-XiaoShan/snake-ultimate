#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
字体管理模块
提供跨平台的字体加载方案，支持直接加载 TTF/TTC 文件，
带有完善的回退链和错误处理机制

解决以下问题:
  1. pygame SysFont 在 Python 3.13+ Windows 上存在 get_fonts() bug
  2. SysFont 名称匹配不可靠（不同系统名称不同）
  3. 默认字体不支持中文，需要回退到英文显示
"""

import os
import pygame
import platform

# ========== 字体回退链 ==========
# 按优先级排列的字体文件名（在系统字体目录中搜索）
# 每项: (文件名匹配关键词, 字体友好名称)
CN_FONT_CANDIDATES = [
    # 微软雅黑 - Windows 10/11 默认中文字体，覆盖面广
    ('msyh',         'Microsoft YaHei'),
    # 思源黑体 (Noto Sans CJK) - 开源中文字体，Linux/Mac/Windows 通用
    ('notosanssc',   'Noto Sans SC'),
    ('notosanscjk',  'Noto Sans CJK SC'),
    # 黑体 - Windows 经典中文字体
    ('simhei',       'SimHei'),
    # macOS 中文字体
    ('pingfang',     'PingFang SC'),
    ('stheiti',      'STHeiti'),
    ('hiraginosansgb', 'Hiragino Sans GB'),
    # 宋体 - 通用回退
    ('simsun',       'SimSun'),
    # Linux 常见中文字体
    ('wenquanyimicrohei', 'WenQuanYi Micro Hei'),
    ('droidfallback',     'Droid Sans Fallback'),
    # 其他可选字体
    ('dengxian',     'DengXian'),
    ('simfang',      'SimFang'),
    ('stkaiti',      'STKaiti'),
]

# SysFont 回退链（当直接加载文件失败时使用）
SYSFONT_CANDIDATES = [
    'Microsoft YaHei', 'SimHei', 'PingFang SC', 'STHeiti',
    'Noto Sans CJK SC', 'WenQuanYi Micro Hei',
    'Hiragino Sans GB', 'SimSun', 'DengXian',
    'Noto Sans SC', 'Source Han Sans CN',
    'Arial Unicode MS',
]

# 各操作系统默认字体目录
SYSTEM_FONT_DIRS = {
    'Windows': r'C:\Windows\Fonts',
    'Darwin': '/System/Library/Fonts',           # macOS
    'Linux': '/usr/share/fonts',
}


def _find_font_file() -> str:
    """
    在系统字体目录中搜索可用的中文字体文件

    返回:
        找到的字体文件完整路径，未找到返回空字符串
    """
    system = platform.system()

    # 收集所有字体搜索目录
    search_dirs = []

    # 系统默认字体目录
    sys_dir = SYSTEM_FONT_DIRS.get(system)
    if sys_dir and os.path.isdir(sys_dir):
        search_dirs.append(sys_dir)

    # Windows: 同时搜索用户字体目录
    if system == 'Windows':
        user_font_dir = os.path.join(
            os.environ.get('LOCALAPPDATA', ''),
            'Microsoft', 'Windows', 'Fonts'
        )
        if os.path.isdir(user_font_dir):
            search_dirs.append(user_font_dir)

    # Linux: 常见额外字体目录
    if system == 'Linux':
        extra_dirs = [
            '/usr/share/fonts/truetype',
            '/usr/share/fonts/opentype',
            '/usr/local/share/fonts',
            os.path.expanduser('~/.fonts'),
            os.path.expanduser('~/.local/share/fonts'),
        ]
        for d in extra_dirs:
            if os.path.isdir(d):
                search_dirs.append(d)

    # macOS: 额外字体目录
    if system == 'Darwin':
        extra_dirs = [
            '/Library/Fonts',
            os.path.expanduser('~/Library/Fonts'),
        ]
        for d in extra_dirs:
            if os.path.isdir(d):
                search_dirs.append(d)

    # 在所有目录中按优先级搜索字体文件
    supported_ext = {'.ttf', '.ttc', '.otf'}

    for font_dir in search_dirs:
        if not os.path.isdir(font_dir):
            continue
        try:
            font_files = os.listdir(font_dir)
        except PermissionError:
            continue

        for keyword, _ in CN_FONT_CANDIDATES:
            for filename in font_files:
                fname_lower = filename.lower()
                if keyword in fname_lower and os.path.splitext(fname_lower)[1] in supported_ext:
                    return os.path.join(font_dir, filename)

    return ""


def _try_load_font_file(filepath: str, size: int, bold: bool = False) -> pygame.font.Font:
    """
    尝试从文件路径加载字体，并进行中文渲染测试

    参数:
        filepath - 字体文件路径
        size     - 字体大小
        bold     - 是否粗体

    返回:
        成功返回 pygame.font.Font，失败抛出异常
    """
    font = pygame.font.Font(filepath, size)
    # 中文渲染测试：如果字体不支持中文，render 不会报错但显示为方块
    # 这里我们只验证字体能正常加载
    return font


def load_font(size: int, bold: bool = False) -> tuple:
    """
    加载字体，带有完整的回退链

    回退策略:
      1. 直接从系统字体目录搜索 TTF/TTC 文件并加载（最可靠）
      2. 通过 SysFont 按名称尝试加载（跨平台兼容）
      3. 使用 pygame 默认字体（不支持中文，显示为方块）

    参数:
        size - 字体大小
        bold - 是否粗体

    返回:
        (font, font_name) 元组
        font      - pygame.font.Font 对象
        font_name - 字体名称字符串（用于调试/显示）
    """
    # ---- 策略1: 直接加载字体文件 ----
    font_path = _find_font_file()
    if font_path:
        try:
            font = _try_load_font_file(font_path, size, bold)
            # 获取友好名称
            basename = os.path.basename(font_path).lower()
            for keyword, name in CN_FONT_CANDIDATES:
                if keyword in basename:
                    return (font, name)
            return (font, os.path.basename(font_path))
        except Exception:
            pass

    # ---- 策略2: SysFont 按名称尝试 ----
    for font_name in SYSFONT_CANDIDATES:
        try:
            font = pygame.font.SysFont(font_name, size, bold=bold)
            if font:
                return (font, font_name)
        except Exception:
            continue

    # ---- 策略3: 回退到默认字体 ----
    try:
        font = pygame.font.Font(None, size)
        return (font, 'Default (no CN support)')
    except Exception:
        # 最终兜底
        font = pygame.font.SysFont(None, size)
        return (font, 'System Default')


def init_game_fonts() -> dict:
    """
    初始化游戏所需的全部字体（大/中/小三种尺寸）

    返回:
        {
            'large': (font, name),
            'medium': (font, name),
            'small': (font, name),
            'cn_ok': bool  # 是否成功加载了中文字体
        }
    """
    fonts = {}

    # 加载三种尺寸
    fonts['large'], fonts['large_name'] = load_font(48, bold=True)
    fonts['medium'], fonts['medium_name'] = load_font(24, bold=True)
    fonts['small'], fonts['small_name'] = load_font(14)

    # 检测中文支持：尝试渲染中文字符，检查结果宽度是否合理
    # 如果字体不支持中文，渲染出的文字宽度会非常小（每个字接近0宽度）
    cn_ok = False
    test_surface = fonts['medium'].render('测', True, (255, 255, 255))
    # 正常中文字符宽度应大于 8 像素，方块/空字符通常更小
    if test_surface.get_width() >= 8:
        cn_ok = True

    fonts['cn_ok'] = cn_ok

    # 打印字体加载信息到控制台
    if cn_ok:
        print(f"[字体] 已加载中文字体: {fonts['medium_name']}")
    else:
        print(f"[字体] 警告: 未找到中文字体，使用回退字体: {fonts['medium_name']}")
        print("[字体] 中文文字可能无法正确显示，建议安装微软雅黑或思源黑体")

    return fonts
