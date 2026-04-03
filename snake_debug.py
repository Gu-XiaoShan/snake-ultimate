#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
贪吃蛇终极版 - 调试版本
在控制台输出关键事件，帮助理解程序运行与代码间的关系
"""

import pygame
import sys
import random
import math
import json
import os

from config import *
from skins import SKINS, hsl_to_rgb
from audio import SoundGenerator, BackgroundMusic
from effects import Particle, Trail
from font_manager import init_game_fonts


# ========== 调试开关 ==========
DEBUG_ENABLED = True          # 总开关
DEBUG_INPUT = True            # 输入事件
DEBUG_MENU = True             # 菜单状态变化
DEBUG_GAME = True             # 游戏逻辑
DEBUG_RENDER = False          # 渲染 (太频繁)
DEBUG_COLLISION = True        # 碰撞检测
DEBUG_EAT = True              # 吃食物


def debug_print(category: str, msg: str):
    """带分类的调试输出"""
    if DEBUG_ENABLED:
        print(f"[{category}] {msg}")


class Button:
    """可交互的UI按钮组件"""

    def __init__(self, x: int, y: int, width: int, height: int, text: str,
                 font, callback=None, data=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        self.callback = callback
        self.data = data
        self.hovered = False
        self.enabled = True
        self.hover_sound_played = False

    def handle_event(self, event, sound_gen=None):
        """处理鼠标事件"""
        if not self.enabled:
            return False
        if event.type == pygame.MOUSEMOTION:
            was_hovered = self.hovered
            self.hovered = self.rect.collidepoint(event.pos)
            if self.hovered and not was_hovered and sound_gen:
                sound_gen.play('hover')
            return False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                if DEBUG_INPUT:
                    debug_print('INPUT', f"按钮点击: {self.text}")
                if sound_gen:
                    sound_gen.play('click')
                if self.callback:
                    if self.data is not None:
                        self.callback(self.data)
                    else:
                        self.callback()
                return True
        return False

    def draw(self, surface, base_color=(0, 255, 204), hover_color=(100, 255, 220),
             disabled_color=(100, 100, 100)):
        """绘制按钮"""
        color = base_color if self.enabled else disabled_color
        if self.hovered and self.enabled:
            color = hover_color

        bg_color = (10, 30, 40) if self.enabled else (20, 20, 20)
        pygame.draw.rect(surface, bg_color, self.rect, border_radius=5)
        pygame.draw.rect(surface, color, self.rect, 2, border_radius=5)

        text_color = color if self.enabled else disabled_color
        text_surf = self.font.render(self.text, True, text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)


class Slider:
    """可交互的滑块组件"""

    def __init__(self, x: int, y: int, width: int, height: int,
                 min_val: float, max_val: float, value: float, label: str, font):
        self.rect = pygame.Rect(x, y, width, height)
        self.min_val = min_val
        self.max_val = max_val
        self.value = value
        self.label = label
        self.font = font
        self.dragging = False
        self.hovered = False

    def _get_handle_x(self):
        """获取滑块把手的X坐标"""
        ratio = (self.value - self.min_val) / (self.max_val - self.min_val)
        return self.rect.x + 10 + ratio * (self.rect.width - 30)

    def handle_event(self, event, sound_gen=None):
        """处理鼠标事件"""
        if event.type == pygame.MOUSEMOTION:
            handle_rect = pygame.Rect(self._get_handle_x() - 8, self.rect.y + 12, 16, 24)
            self.hovered = handle_rect.collidepoint(event.pos) or self.rect.collidepoint(event.pos)
            if self.dragging:
                x = max(self.rect.x + 10, min(event.pos[0], self.rect.x + self.rect.width - 20))
                ratio = (x - self.rect.x - 10) / (self.rect.width - 30)
                self.value = self.min_val + ratio * (self.max_val - self.min_val)
            return False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            handle_rect = pygame.Rect(self._get_handle_x() - 8, self.rect.y + 12, 16, 24)
            if handle_rect.collidepoint(event.pos) or self.rect.collidepoint(event.pos):
                if DEBUG_INPUT:
                    debug_print('INPUT', f"滑块拖动: {self.label}")
                self.dragging = True
                if sound_gen:
                    sound_gen.play('click')
                x = max(self.rect.x + 10, min(event.pos[0], self.rect.x + self.rect.width - 20))
                ratio = (x - self.rect.x - 10) / (self.rect.width - 30)
                self.value = self.min_val + ratio * (self.max_val - self.min_val)
            return False
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
            return False
        return False

    def draw(self, surface, color=(0, 255, 204)):
        """绘制滑块"""
        label_surf = self.font.render(self.label, True, color)
        surface.blit(label_surf, (self.rect.x, self.rect.y))

        track_rect = pygame.Rect(self.rect.x + 10, self.rect.y + 20, self.rect.width - 20, 8)
        pygame.draw.rect(surface, (30, 50, 60), track_rect, border_radius=4)

        fill_width = int((self.value - self.min_val) / (self.max_val - self.min_val) * (self.rect.width - 20))
        fill_rect = pygame.Rect(self.rect.x + 10, self.rect.y + 20, fill_width, 8)
        pygame.draw.rect(surface, color, fill_rect, border_radius=4)

        handle_x = self._get_handle_x()
        handle_color = (200, 255, 240) if (self.hovered or self.dragging) else color
        pygame.draw.rect(surface, handle_color,
                        (handle_x - 8, self.rect.y + 12, 16, 24), border_radius=3)

        val_text = f"{self.value:.1f}" if isinstance(self.value, float) else str(self.value)
        val_surf = self.font.render(val_text, True, color)
        surface.blit(val_surf, (self.rect.x + self.rect.width - 50, self.rect.y))


class SnakeGame:
    """贪吃蛇游戏主类 - 管理所有游戏状态、菜单、逻辑和渲染"""

    MENU_MAIN = 'main_menu'
    MENU_SETTINGS = 'settings'
    MENU_PLAYING = 'playing'
    MENU_PAUSED = 'paused'
    MENU_DEAD = 'dead'
    MENU_IDLE = 'idle'

    def __init__(self):
        pygame.init()
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)

        self.width = DEFAULT_WIDTH
        self.height = DEFAULT_HEIGHT
        self.screen = pygame.display.set_mode(
            (self.width, self.height), pygame.RESIZABLE
        )
        pygame.display.set_caption("🐍 贪吃蛇终极版 [调试模式]")
        self.clock = pygame.time.Clock()

        self.cols = self.width // CELL
        self.rows = self.height // CELL

        self.sound_enabled = True
        self.sound_gen = SoundGenerator()
        self.music_gen = BackgroundMusic()
        self.current_music_style = 'ambient'

        self.difficulty = 'normal'
        self._apply_difficulty()

        self.menu_state = self.MENU_MAIN
        self.snake: list = []
        self.dir: tuple = (1, 0)
        self.next_dir: tuple = (1, 0)
        self.food: tuple = None
        self.super_food: tuple = None
        self.obstacles: list = []

        self.score = 0
        self.best_score = self._load_best_score()
        self.level = 1
        self.frame = 0
        self.combo = 1
        self.max_combo = 1
        self.last_eat_time = 0
        self.start_time = 0

        self.skin = 'cyber'
        self.wall_wrap = True

        self.particles: list = []
        self.trails: list = []
        self.shake_amount = 0
        self.show_combo = False
        self.combo_timer = 0

        game_fonts = init_game_fonts()
        self.font_large = game_fonts['large']
        self.font = game_fonts['medium']
        self.font_small = game_fonts['small']
        self.cn_font_ok = game_fonts['cn_ok']

        self.buttons = []
        self.sliders = []
        self._rebuild_ui()

        self.bg_surface = None
        self.bg_dirty = True
        self._last_neon_hue = -1

        self.last_update = 0

    def _rebuild_ui(self):
        """重建所有UI组件（按钮、滑块等）"""
        self.buttons = []
        self.sliders = []

        cx = self.width // 2
        cy = self.height // 2

        if self.menu_state == self.MENU_MAIN:
            self.buttons = [
                Button(cx - 100, cy - 100, 200, 50, "开始游戏", self.font, self._start_game),
                Button(cx - 100, cy - 30, 200, 50, "设置", self.font, self._goto_settings),
                Button(cx - 100, cy + 40, 200, 50, "退出", self.font, self._quit_game),
            ]
        elif self.menu_state == self.MENU_SETTINGS:
            self.buttons = [
                Button(cx - 100, cy + 180, 200, 50, "返回", self.font, self._goto_main),
            ]

            diffs = list(DIFFICULTIES.keys())
            for i, diff in enumerate(diffs):
                btn = Button(cx - 170 + i * 115, cy - 150, 100, 40,
                           DIFFICULTIES[diff]['label'], self.font_small,
                           self._set_difficulty, diff)
                self.buttons.append(btn)

            skins = list(SKINS.keys())
            for i, skin in enumerate(skins):
                col = i % 3
                row = i // 3
                btn = Button(cx - 170 + col * 115, cy - 90 + row * 45, 100, 35,
                           SKINS[skin]['name'], self.font_small,
                           self._set_skin, skin)
                self.buttons.append(btn)

            music_styles = list(self.music_gen.MUSIC_STYLES.keys())
            for i, style in enumerate(music_styles):
                btn = Button(cx - 170 + i * 115, cy + 20, 100, 35,
                           self.music_gen.MUSIC_STYLES[style]['name'], self.font_small,
                           self._set_music_style, style)
                self.buttons.append(btn)

            self.sliders = [
                Slider(cx - 150, cy + 75, 300, 40, 0.0, 1.0,
                       self.music_gen.music_volume, "音乐音量", self.font_small),
                Slider(cx - 150, cy + 120, 300, 40, 0.0, 1.0,
                       1.0 if self.sound_enabled else 0.0, "音效音量", self.font_small),
            ]
        elif self.menu_state == self.MENU_PAUSED:
            self.buttons = [
                Button(cx - 100, cy - 40, 200, 45, "继续游戏", self.font, self._resume_game),
                Button(cx - 100, cy + 20, 200, 45, "设置", self.font, self._goto_settings),
                Button(cx - 100, cy + 80, 200, 45, "重新开始", self.font, self._start_game),
                Button(cx - 100, cy + 140, 200, 45, "返回主菜单", self.font_small, self._goto_main),
            ]
        elif self.menu_state == self.MENU_DEAD:
            self.buttons = [
                Button(cx - 120, cy + 50, 240, 50, "点击或按 R 重新开始", self.font, self._start_game),
                Button(cx - 100, cy + 120, 200, 40, "返回主菜单", self.font_small, self._goto_main),
            ]

    def _apply_difficulty(self):
        """根据当前难度名称设置游戏速度和障碍物系数"""
        diff = DIFFICULTIES[self.difficulty]
        self.speed = diff['speed']
        self.obs_per_level = diff['obs_per_level']

    def _start_game(self):
        if DEBUG_MENU:
            debug_print('MENU', "状态变化: → 游戏开始 (MENU_PLAYING)")
        self.init_game()
        self.menu_state = self.MENU_PLAYING
        self._rebuild_ui()
        self.last_update = pygame.time.get_ticks()
        self.start_time = pygame.time.get_ticks()

    def _goto_settings(self):
        if DEBUG_MENU:
            debug_print('MENU', f"状态变化: {self.menu_state} → MENU_SETTINGS")
        self.menu_state = self.MENU_SETTINGS
        if hasattr(self, 'sliders'):
            for slider in self.sliders:
                if slider.label == "音乐音量":
                    slider.value = self.music_gen.music_volume
                elif slider.label == "音效音量":
                    slider.value = 1.0 if self.sound_enabled else 0.0
        self._rebuild_ui()

    def _goto_main(self):
        if DEBUG_MENU:
            debug_print('MENU', f"状态变化: {self.menu_state} → MENU_MAIN")
        self.menu_state = self.MENU_MAIN
        self._rebuild_ui()

    def _quit_game(self):
        if DEBUG_MENU:
            debug_print('MENU', "退出游戏")
        pygame.quit()
        sys.exit()

    def _resume_game(self):
        if DEBUG_MENU:
            debug_print('MENU', "状态变化: MENU_PAUSED → MENU_PLAYING")
        self.menu_state = self.MENU_PLAYING
        self._rebuild_ui()

    def _set_difficulty(self, diff):
        if DEBUG_MENU:
            debug_print('MENU', f"设置难度: {diff} ({DIFFICULTIES[diff]['label']})")
        self.difficulty = diff
        self._apply_difficulty()

    def _set_skin(self, skin):
        if DEBUG_MENU:
            debug_print('MENU', f"设置皮肤: {skin} ({SKINS[skin]['name']})")
        self.skin = skin
        self.bg_dirty = True

    def _set_music_style(self, style):
        if DEBUG_MENU:
            debug_print('MENU', f"设置音乐: {style} ({self.music_gen.MUSIC_STYLES[style]['name']})")
        self.current_music_style = style
        if self.music_gen.music_enabled:
            self.music_gen.play_music(style)

    def _load_best_score(self) -> int:
        try:
            if os.path.exists(SAVE_FILE):
                with open(SAVE_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get('best_score', 0)
        except Exception:
            pass
        return 0

    def _save_best_score(self):
        try:
            data = {'best_score': self.best_score}
            with open(SAVE_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f)
        except Exception:
            pass

    def _rebuild_background(self):
        self.bg_surface = pygame.Surface((self.width, self.height))

        if self.skin == 'cyber':
            bg_top, bg_bottom = (10, 26, 42), (0, 5, 10)
        elif self.skin == 'fire':
            bg_top, bg_bottom = (26, 10, 5), (5, 2, 0)
        elif self.skin == 'neon':
            hue = int((self.frame * 0.2) % 360)
            self._last_neon_hue = hue
            bg_top = hsl_to_rgb(hue, 30, 10)
            bg_bottom = (0, 5, 10)
        else:
            bg_top, bg_bottom = (5, 8, 16), (0, 0, 0)

        for y in range(self.height):
            t = y / max(1, self.height - 1)
            r = int(bg_top[0] * (1 - t) + bg_bottom[0] * t)
            g = int(bg_top[1] * (1 - t) + bg_bottom[1] * t)
            b = int(bg_top[2] * (1 - t) + bg_bottom[2] * t)
            pygame.draw.line(self.bg_surface, (r, g, b), (0, y), (self.width, y))

        self.bg_dirty = False

    def _get_occupied_set(self) -> set:
        occupied = set()
        for seg in self.snake:
            occupied.add(seg)
        for obs in self.obstacles:
            occupied.add(obs)
        if self.food:
            occupied.add(self.food)
        if self.super_food:
            occupied.add((self.super_food[0], self.super_food[1]))
        return occupied

    def init_game(self):
        if DEBUG_GAME:
            debug_print('GAME', "初始化游戏状态")
        cx, cy = self.cols // 2, self.rows // 2
        self.snake = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.dir = (1, 0)
        self.next_dir = (1, 0)
        self.score = 0
        self.level = 1
        self.frame = 0
        self.combo = 1
        self.max_combo = 1
        self.last_eat_time = 0
        self.start_time = 0
        self.particles = []
        self.trails = []
        self.shake_amount = 0
        self.obstacles = self._gen_obstacles()
        self.food = self._rnd_food()
        self.super_food = None
        if DEBUG_GAME:
            debug_print('GAME', f"蛇初始位置: {self.snake}, 食物位置: {self.food}")

    def _gen_obstacles(self) -> list:
        obs = []
        cx, cy = self.cols // 2, self.rows // 2
        count = BASE_OBSTACLES + self.level * self.obs_per_level
        tries = 0
        obs_set = set()

        while len(obs) < count and tries < MAX_OBSTACLE_TRIES:
            x = random.randint(0, self.cols - 1)
            y = random.randint(0, self.rows - 1)
            pos = (x, y)
            safe = abs(x - cx) < SAFE_ZONE and abs(y - cy) < SAFE_ZONE
            if not safe and pos not in obs_set:
                obs.append(pos)
                obs_set.add(pos)
            tries += 1
        if DEBUG_GAME:
            debug_print('GAME', f"生成 {len(obs)} 个障碍物")
        return obs

    def _rnd_food(self) -> tuple:
        occupied = self._get_occupied_set()
        tries = 0
        while tries < MAX_FOOD_TRIES:
            pos = (random.randint(0, self.cols - 1), random.randint(0, self.rows - 1))
            if pos not in occupied:
                if DEBUG_EAT:
                    debug_print('EAT', f"食物生成位置: {pos}")
                return pos
            tries += 1
        for x in range(self.cols):
            for y in range(self.rows):
                pos = (x, y)
                if pos not in occupied:
                    return pos
        if self.snake:
            return self.snake[0]
        return (self.cols // 2, self.rows // 2)

    def _spawn_super_food(self):
        if self.super_food is not None:
            return
        if random.random() < SUPER_FOOD_CHANCE:
            occupied = self._get_occupied_set()
            tries = 0
            while tries < MAX_FOOD_TRIES:
                pos = (random.randint(0, self.cols - 1), random.randint(0, self.rows - 1))
                if pos not in occupied:
                    self.super_food = (pos[0], pos[1], SUPER_FOOD_LIFETIME)
                    if DEBUG_EAT:
                        debug_print('EAT', f"★ 超级食物出现: {pos}")
                    return
                tries += 1
            for x in range(self.cols):
                for y in range(self.rows):
                    pos = (x, y)
                    if pos not in occupied:
                        self.super_food = (pos[0], pos[1], SUPER_FOOD_LIFETIME)
                        return

    def _shake(self, amount: float = 10):
        if DEBUG_GAME:
            debug_print('GAME', f"屏幕震动: {amount}")
        self.shake_amount = amount

    def _play_sound(self, name: str):
        if self.sound_enabled:
            self.sound_gen.play(name)

    def _spawn_particles(self, gx: int, gy: int, color: tuple, count: int = 12):
        if DEBUG_GAME:
            debug_print('GAME', f"生成 {count} 个粒子在 ({gx}, {gy})")
        cx = gx * CELL + CELL // 2
        cy = gy * CELL + CELL // 2
        for _ in range(count):
            self.particles.append(Particle(cx, cy, color))

    def _show_combo_effect(self):
        self.show_combo = True
        self.combo_timer = COMBO_POPUP_FRAMES

    def step(self):
        self.frame += 1
        self.dir = self.next_dir

        if self.snake:
            hx, hy = self.snake[0]
            self.trails.insert(0, Trail(hx * CELL + CELL // 2, hy * CELL + CELL // 2, CELL * 0.7))
            max_trails = len(self.snake) * MAX_TRAILS_MULTIPLIER
            if len(self.trails) > max_trails:
                self.trails.pop()

        hx, hy = self.snake[0]
        dx, dy = self.dir
        new_hx, new_hy = hx + dx, hy + dy

        if DEBUG_GAME and self.frame % 30 == 0:
            debug_print('GAME', f"蛇头位置: ({hx}, {hy}), 方向: {self.dir}")

        if self.wall_wrap:
            new_hx = (new_hx + self.cols) % self.cols
            new_hy = (new_hy + self.rows) % self.rows
        else:
            if new_hx < 0 or new_hx >= self.cols or new_hy < 0 or new_hy >= self.rows:
                if DEBUG_COLLISION:
                    debug_print('COLLISION', f"撞墙: ({new_hx}, {new_hy})")
                self._die()
                return

        for seg in self.snake[:-1]:
            if seg[0] == new_hx and seg[1] == new_hy:
                if DEBUG_COLLISION:
                    debug_print('COLLISION', f"撞到自己: {seg}")
                self._die()
                return

        for obs in self.obstacles:
            if obs[0] == new_hx and obs[1] == new_hy:
                if DEBUG_COLLISION:
                    debug_print('COLLISION', f"撞到障碍物: {obs}")
                self._shake(8)
                self._die()
                return

        self.snake.insert(0, (new_hx, new_hy))

        now = pygame.time.get_ticks()
        ate = False

        if self.food and new_hx == self.food[0] and new_hy == self.food[1]:
            ate = True
            gain = FOOD_SCORE_BASE + self.level * FOOD_SCORE_PER_LEVEL

            if now - self.last_eat_time < COMBO_TIMEOUT:
                self.combo = min(self.combo + 1, MAX_COMBO)
                gain = int(gain * (1 + self.combo * COMBO_BONUS_PER))
                self._show_combo_effect()
                if self.combo > 2:
                    self._play_sound('combo')
            else:
                self.combo = 1

            if self.combo > self.max_combo:
                self.max_combo = self.combo

            self.last_eat_time = now
            self.score += gain

            if self.score > self.best_score:
                self.best_score = self.score
                self._save_best_score()

            if DEBUG_EAT:
                debug_print('EAT', f"吃普通食物! +{gain}分, 连击:x{self.combo}, 总分:{self.score}")

            self._spawn_particles(new_hx, new_hy, SKINS[self.skin]['glow'], 20)
            self._play_sound('eat')

            new_level = len(self.snake) // LEVEL_UP_THRESHOLD + 1
            if new_level > self.level:
                self.level = new_level
                self._shake(10)
                self._play_sound('levelup')
                if DEBUG_GAME:
                    debug_print('GAME', f"★ 升级! Lv.{self.level}")

            self.food = self._rnd_food()
            self._spawn_super_food()

        elif self.super_food and new_hx == self.super_food[0] and new_hy == self.super_food[1]:
            ate = True
            gain = SUPER_SCORE_BASE + self.level * SUPER_SCORE_PER_LEVEL
            self.score += gain

            if self.score > self.best_score:
                self.best_score = self.score
                self._save_best_score()

            if DEBUG_EAT:
                debug_print('EAT', f"★★★ 吃超级食物! +{gain}分, 总分:{self.score}")

            self._spawn_particles(new_hx, new_hy, (255, 215, 0), 40)
            self._spawn_particles(new_hx, new_hy, (255, 102, 0), 30)
            self._shake(15)
            self._play_sound('super')
            self.super_food = None

        if not ate:
            self.snake.pop()

        if self.super_food:
            sx, sy, life = self.super_food
            life -= 1
            if life <= 0:
                if DEBUG_EAT:
                    debug_print('EAT', "超级食物消失了")
                self.super_food = None
            else:
                self.super_food = (sx, sy, life)

    def _die(self):
        if DEBUG_GAME:
            debug_print('GAME', f"游戏结束! 最终分数: {self.score}, 蛇长: {len(self.snake)}")
        self.menu_state = self.MENU_DEAD
        self._rebuild_ui()
        self._shake(20)
        self._play_sound('death')
        for seg in self.snake:
            self._spawn_particles(seg[0], seg[1], SKINS[self.skin]['glow'], 8)

    def handle_input(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            handled = False
            for btn in self.buttons:
                if btn.handle_event(event, self.sound_gen if self.sound_enabled else None):
                    handled = True
                    break
            if not handled:
                for slider in self.sliders:
                    if slider.handle_event(event, self.sound_gen if self.sound_enabled else None):
                        handled = True
                        break
            if handled:
                continue

            if event.type == pygame.KEYDOWN:
                key_name = pygame.key.name(event.key)

                if event.key == pygame.K_ESCAPE:
                    if DEBUG_INPUT:
                        debug_print('INPUT', f"按键: ESC")
                    if self.menu_state == self.MENU_PLAYING:
                        self.menu_state = self.MENU_PAUSED
                        self._rebuild_ui()
                    elif self.menu_state == self.MENU_PAUSED:
                        self.menu_state = self.MENU_PLAYING
                        self._rebuild_ui()
                    elif self.menu_state == self.MENU_SETTINGS:
                        self.menu_state = self.MENU_MAIN
                        self._rebuild_ui()
                    elif self.menu_state == self.MENU_DEAD:
                        self.menu_state = self.MENU_MAIN
                        self._rebuild_ui()

                elif event.key == pygame.K_SPACE:
                    if DEBUG_INPUT:
                        debug_print('INPUT', f"按键: SPACE")
                    if self.menu_state == self.MENU_PLAYING:
                        self.menu_state = self.MENU_PAUSED
                        self._rebuild_ui()
                    elif self.menu_state == self.MENU_PAUSED:
                        self.menu_state = self.MENU_PLAYING
                        self._rebuild_ui()

                elif event.key == pygame.K_r:
                    if DEBUG_INPUT:
                        debug_print('INPUT', f"按键: R")
                    if self.menu_state in (self.MENU_PLAYING, self.MENU_PAUSED, self.MENU_DEAD):
                        self._start_game()

                elif event.key == pygame.K_m:
                    if DEBUG_INPUT:
                        debug_print('INPUT', f"按键: M, 音效切换")
                    self.sound_enabled = not self.sound_enabled

                elif event.key == pygame.K_p:
                    if DEBUG_INPUT:
                        debug_print('INPUT', f"按键: P, 穿墙模式切换")
                    self.wall_wrap = not self.wall_wrap

                if self.menu_state == self.MENU_PLAYING:
                    dir_changed = False
                    if (event.key in (pygame.K_UP, pygame.K_w)) and self.next_dir[1] != 1:
                        if DEBUG_INPUT:
                            debug_print('INPUT', f"按键: {key_name}, 方向: ↑")
                        self.next_dir = (0, -1)
                        dir_changed = True
                    elif (event.key in (pygame.K_DOWN, pygame.K_s)) and self.next_dir[1] != -1:
                        if DEBUG_INPUT:
                            debug_print('INPUT', f"按键: {key_name}, 方向: ↓")
                        self.next_dir = (0, 1)
                        dir_changed = True
                    elif (event.key in (pygame.K_LEFT, pygame.K_a)) and self.next_dir[0] != 1:
                        if DEBUG_INPUT:
                            debug_print('INPUT', f"按键: {key_name}, 方向: ←")
                        self.next_dir = (-1, 0)
                        dir_changed = True
                    elif (event.key in (pygame.K_RIGHT, pygame.K_d)) and self.next_dir[0] != -1:
                        if DEBUG_INPUT:
                            debug_print('INPUT', f"按键: {key_name}, 方向: →")
                        self.next_dir = (1, 0)
                        dir_changed = True

            elif event.type == pygame.VIDEORESIZE:
                if DEBUG_INPUT:
                    debug_print('INPUT', f"窗口调整: {event.w}x{event.h}")
                self.width = max(MIN_WIDTH, event.w)
                self.height = max(MIN_HEIGHT, event.h)
                self.screen = pygame.display.set_mode(
                    (self.width, self.height), pygame.RESIZABLE
                )
                new_cols = self.width // CELL
                new_rows = self.height // CELL

                if not self.snake:
                    self.snake = [(new_cols // 2, new_rows // 2)]

                self.obstacles = [(x, y) for x, y in self.obstacles if x < new_cols and y < new_rows]

                if self.food and (self.food[0] >= new_cols or self.food[1] >= new_rows):
                    self.food = self._rnd_food()
                if self.super_food and (self.super_food[0] >= new_cols or self.super_food[1] >= new_rows):
                    self.super_food = None

                self.cols = new_cols
                self.rows = new_rows
                self.bg_dirty = True
                self._rebuild_ui()

        return True

    def update(self):
        for slider in self.sliders:
            if slider.label == "音乐音量":
                self.music_gen.set_volume(slider.value)
            elif slider.label == "音效音量":
                self.sound_enabled = slider.value > 0.01

        self.particles = [p for p in self.particles if p.update()]
        self.trails = [t for t in self.trails if t.update()]

        if self.shake_amount > 0:
            self.shake_amount *= SHAKE_DECAY

        if self.show_combo:
            self.combo_timer -= 1
            if self.combo_timer <= 0:
                self.show_combo = False

        if self.menu_state in (self.MENU_MAIN, self.MENU_SETTINGS, self.MENU_DEAD, self.MENU_PAUSED):
            self.frame += 1

        if self.skin == 'neon':
            current_hue = int((self.frame * 0.2) % 360)
            if abs(current_hue - self._last_neon_hue) >= 2:
                self.bg_dirty = True

        if self.menu_state == self.MENU_PLAYING:
            now = pygame.time.get_ticks()
            if now - self.last_update >= self.speed:
                self.step()
                self.last_update = now

    def _get_shake_offset(self) -> tuple:
        if self.shake_amount > 0:
            return (
                int((random.random() - 0.5) * self.shake_amount),
                int((random.random() - 0.5) * self.shake_amount)
            )
        return (0, 0)

    def _get_skin_color(self, i: int, n: int) -> tuple:
        skin = SKINS[self.skin]
        color_data = skin['color_func'](i, n, self.frame)
        if skin.get('hsl', False):
            return hsl_to_rgb(*color_data)
        return color_data

    def draw(self):
        if self.bg_dirty or self.bg_surface is None:
            self._rebuild_background()

        self.screen.blit(self.bg_surface, (0, 0))

        if self.menu_state in (self.MENU_PLAYING, self.MENU_PAUSED, self.MENU_DEAD):
            self._draw_game_scene()
        elif self.menu_state == self.MENU_MAIN:
            self._draw_main_menu()
        elif self.menu_state == self.MENU_SETTINGS:
            self._draw_settings_menu()

        pygame.display.flip()

    def _draw_game_scene(self):
        grid_alpha = int((0.15 + math.sin(self.frame * 0.05) * 0.05) * 255)
        grid_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        grid_color = (0, 80, 100, grid_alpha)
        for x in range(0, self.width + 1, CELL):
            pygame.draw.line(grid_surf, grid_color, (x, 0), (x, self.height))
        for y in range(0, self.height + 1, CELL):
            pygame.draw.line(grid_surf, grid_color, (0, y), (self.width, y))
        self.screen.blit(grid_surf, (0, 0))

        draw_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self._draw_trails(draw_surf)
        self._draw_obstacles(draw_surf)
        self._draw_food(draw_surf)
        self._draw_super_food(draw_surf)
        self._draw_snake(draw_surf)
        self._draw_particles(draw_surf)

        offset_x, offset_y = self._get_shake_offset()
        self.screen.blit(draw_surf, (offset_x, offset_y))

        self._draw_game_ui()

        if self.menu_state == self.MENU_PAUSED:
            self._draw_pause_overlay()
        elif self.menu_state == self.MENU_DEAD:
            self._draw_death_overlay()

    def _draw_main_menu(self):
        title_surf = self.font_large.render("SNAKE", True, CYBER_GREEN)
        title_rect = title_surf.get_rect(center=(self.width // 2, self.height // 2 - 180))
        self.screen.blit(title_surf, title_rect)

        subtitle_surf = self.font_small.render("贪吃蛇终极版 - 调试模式", True, (255, 200, 100))
        subtitle_rect = subtitle_surf.get_rect(center=(self.width // 2, self.height // 2 - 140))
        self.screen.blit(subtitle_surf, subtitle_rect)

        hint_surf = self.font_small.render("(查看控制台输出了解程序运行)", True, (150, 150, 150))
        hint_rect = hint_surf.get_rect(center=(self.width // 2, self.height // 2 - 115))
        self.screen.blit(hint_surf, hint_rect)

        for btn in self.buttons:
            btn.draw(self.screen)

        self._draw_menu_hints()

    def _draw_settings_menu(self):
        title_surf = self.font.render("设置", True, CYBER_GREEN)
        title_rect = title_surf.get_rect(center=(self.width // 2, 60))
        self.screen.blit(title_surf, title_rect)

        cx = self.width // 2

        diff_label = self.font_small.render("难度", True, CYBER_GREEN)
        self.screen.blit(diff_label, (cx - 170, 120))

        skin_label = self.font_small.render("皮肤", True, CYBER_GREEN)
        self.screen.blit(skin_label, (cx - 170, 180))

        music_label = self.font_small.render("背景音乐", True, CYBER_GREEN)
        self.screen.blit(music_label, (cx - 170, 290))

        for btn in self.buttons:
            is_selected = False
            if btn.data == self.difficulty or btn.data == self.skin or btn.data == self.current_music_style:
                is_selected = True
            if is_selected:
                pygame.draw.rect(self.screen, (255, 215, 0), btn.rect.inflate(4, 4), 2, border_radius=5)
            btn.draw(self.screen)

        for slider in self.sliders:
            slider.draw(self.screen)

    def _draw_menu_hints(self):
        hints = [
            f"最高分: {self.best_score}",
            f"当前皮肤: {SKINS[self.skin]['name']}",
            f"当前难度: {DIFFICULTIES[self.difficulty]['label']}",
        ]
        for i, hint in enumerate(hints):
            surf = self.font_small.render(hint, True, (0, 200, 160, 120))
            self.screen.blit(surf, (20, self.height - 80 + i * 22))

    def _draw_trails(self, surface: pygame.Surface):
        glow_color = SKINS[self.skin]['glow']
        for trail in self.trails:
            trail.draw(surface, glow_color)

    def _draw_obstacles(self, surface: pygame.Surface):
        for obs in self.obstacles:
            ox, oy = obs
            x, y = ox * CELL, oy * CELL
            pulse = 0.5 + 0.5 * math.sin(self.frame * 0.1 + ox + oy)
            pygame.draw.rect(surface, (26, 26, 46), (x + 1, y + 1, CELL - 2, CELL - 2))
            pygame.draw.rect(surface, (68, 68, 170), (x + 2, y + 2, CELL - 4, CELL - 4), 1)
            pygame.draw.rect(surface, (34, 34, 68), (x + 5, y + 5, CELL - 10, CELL - 10))
            corner_alpha = int((0.3 + pulse * 0.3) * 255)
            pygame.draw.rect(surface, (100, 100, 255, corner_alpha), (x + 2, y + 2, 4, 4))

    def _draw_food(self, surface: pygame.Surface):
        if not self.food:
            return
        fx, fy = self.food
        x, y = fx * CELL, fy * CELL
        t = pygame.time.get_ticks() / 400
        pulse = 0.75 + 0.25 * math.sin(t)
        pygame.draw.rect(surface, (255, 60, 100, int(pulse * 255)),
                         (x + 3, y + 3, CELL - 6, CELL - 6))
        pygame.draw.rect(surface, (255, 120, 150, int(pulse * 0.9 * 255)),
                         (x + 1, y + 1, CELL - 2, CELL - 2), 2)
        pygame.draw.rect(surface, (255, 200, 200, int(pulse * 0.6 * 255)),
                         (x + 7, y + 7, CELL - 14, CELL - 14))

    def _draw_super_food(self, surface: pygame.Surface):
        if not self.super_food:
            return
        sx, sy, life = self.super_food
        cx = sx * CELL + CELL // 2
        cy = sy * CELL + CELL // 2
        t = pygame.time.get_ticks() / 200
        pulse = 0.8 + 0.2 * math.sin(t)
        rot = self.frame * 0.1

        points = []
        for i in range(5):
            angle = (i * math.pi * 2) / 5 - math.pi / 2 + rot
            inner_angle = angle + math.pi / 5
            outer_r = (CELL / 2 - 2) * pulse
            inner_r = CELL / 4
            points.append((cx + math.cos(angle) * outer_r, cy + math.sin(angle) * outer_r))
            points.append((cx + math.cos(inner_angle) * inner_r, cy + math.sin(inner_angle) * inner_r))

        if len(points) >= 3:
            pygame.draw.polygon(surface, (255, 215, 0, int(pulse * 255)), points)
            pygame.draw.polygon(surface, (255, 255, 255, int(pulse * 255)), points, 2)
        pygame.draw.circle(surface, (255, 255, 255, int(pulse * 0.8 * 255)), (cx, cy), 4)

        life_pct = life / SUPER_FOOD_LIFETIME
        bar_w = int(CELL * life_pct)
        pygame.draw.rect(surface, (255, 215, 0, int(0.5 * life_pct * 255)),
                         (sx * CELL, sy * CELL - 4, bar_w, 2))

    def _draw_snake(self, surface: pygame.Surface):
        n = len(self.snake)
        skin = SKINS[self.skin]

        for i in reversed(range(n)):
            seg = self.snake[i]
            sx, sy = seg
            x, y = sx * CELL, sy * CELL
            color = self._get_skin_color(i, n)

            if i == 0:
                head_color = skin.get('head')
                if head_color:
                    color = head_color
                pygame.draw.rect(surface, color, (x, y, CELL, CELL))

                ex, ey = self.dir
                base_x, base_y = x + CELL // 2, y + CELL // 2
                fwd, side = 5, 4
                eye_color = skin['eye']
                pygame.draw.rect(surface, eye_color,
                                 (base_x + ex * fwd + ey * side - 2,
                                  base_y + ey * fwd - ex * side - 2, 4, 4))
                pygame.draw.rect(surface, eye_color,
                                 (base_x + ex * fwd - ey * side - 2,
                                  base_y + ey * fwd + ex * side - 2, 4, 4))

                if self.frame % 6 < 3:
                    tongue_color = (255, 68, 102)
                    tx = base_x + ex * CELL // 2
                    ty = base_y + ey * CELL // 2
                    t_points = [
                        (tx, ty),
                        (tx + ex * 5 + ey * 2, ty + ey * 5 - ex * 2),
                        (tx + ex * 8 + ey * 4, ty + ey * 8 - ex * 4),
                        (tx + ex * 5 + ey * 2, ty + ey * 5 - ex * 2),
                        (tx + ex * 8 - ey * 4, ty + ey * 8 + ex * 4),
                    ]
                    pygame.draw.lines(surface, tongue_color, False, t_points, 2)

            else:
                if self.skin == 'skull':
                    pygame.draw.rect(surface, color, (x + 1, y + 1, CELL - 2, CELL - 2))
                    if i % 3 == 0:
                        pygame.draw.rect(surface, (255, 255, 255, 38), (x + 3, y + 3, 4, 4))
                        pygame.draw.rect(surface, (255, 255, 255, 38),
                                         (x + CELL - 7, y + 3, 4, 4))
                elif self.skin == 'pixel':
                    pygame.draw.rect(surface, color, (x + 1, y + 1, CELL - 2, CELL - 2))
                    pygame.draw.rect(surface, (255, 255, 255, 51), (x + 2, y + 2, 3, 3))
                else:
                    pygame.draw.rect(surface, color, (x + 1, y + 1, CELL - 2, CELL - 2))

    def _draw_particles(self, surface: pygame.Surface):
        for p in self.particles:
            p.draw(surface)

    def _draw_game_ui(self):
        bar_surf = pygame.Surface((self.width, 50), pygame.SRCALPHA)
        bar_surf.fill((0, 0, 0, 191))
        self.screen.blit(bar_surf, (0, 0))

        self.screen.blit(
            self.font_small.render("SNAKE [DEBUG]", True, (255, 200, 100)), (16, 8)
        )

        stats = [
            (f"分数:{self.score}", CYBER_GREEN),
            (f"最高:{self.best_score}", CYBER_GREEN),
            (f"长度:{len(self.snake)}", CYBER_GREEN),
            (f"等级:{self.level}", CYBER_GREEN),
            (f"连击:x{self.combo}", (255, 215, 0) if self.combo > 1 else CYBER_GREEN),
        ]
        spacing = min(130, (self.width - 300) // max(len(stats), 1))
        start_x = self.width - len(stats) * spacing
        for i, (text, color) in enumerate(stats):
            surf = self.font_small.render(text, True, color)
            self.screen.blit(surf, (start_x + i * spacing, 8))

        skin_label = SKINS[self.skin]['name']
        diff_label = DIFFICULTIES[self.difficulty]['label']
        wall_label = "穿墙" if self.wall_wrap else "撞墙"
        info_text = f"{skin_label} | {diff_label} | {wall_label} [ESC菜单 P穿墙]"
        info_surf = self.font_small.render(info_text, True, (0, 255, 204, 136))
        self.screen.blit(info_surf, (self.width // 2 - info_surf.get_width() // 2, 32))

        if self.show_combo:
            self._draw_combo_popup()

    def _draw_combo_popup(self):
        combo_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        progress = (COMBO_POPUP_FRAMES - self.combo_timer) / COMBO_POPUP_FRAMES
        scale = 1.0 + progress * 0.2

        combo_text = self.font_large.render(f"连击 x{self.combo}!", True, (255, 215, 0))
        text_rect = combo_text.get_rect(center=(self.width // 2, self.height // 2))
        scaled = pygame.transform.smoothscale(
            combo_text,
            (int(text_rect.width * scale), int(text_rect.height * scale))
        )
        scaled_rect = scaled.get_rect(
            center=(self.width // 2, self.height // 2 - progress * 30)
        )
        combo_surf.blit(scaled, scaled_rect)
        self.screen.blit(combo_surf, (0, 0))

    def _draw_pause_overlay(self):
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 5, 10, 200))
        self.screen.blit(overlay, (0, 0))

        self._draw_centered_text("暂停", self.font_large, CYBER_GREEN,
                                 self.height // 2 - 150)

        sound_label = "开" if self.sound_enabled else "关"
        wall_label = "开" if self.wall_wrap else "关"
        menu_items = [
            f"穿墙模式: {wall_label} [P切换]",
            f"音效: {sound_label} [M切换]",
            f"难度: {DIFFICULTIES[self.difficulty]['label']}",
            f"皮肤: {SKINS[self.skin]['name']}",
        ]
        for i, item in enumerate(menu_items):
            self._draw_centered_text(item, self.font_small, (0, 255, 204, 140),
                                     self.height // 2 - 100 + i * 22)

        for btn in self.buttons:
            btn.hovered = btn.rect.collidepoint(pygame.mouse.get_pos())
            btn.draw(self.screen)

    def _draw_death_overlay(self):
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 5, 10, 235))
        self.screen.blit(overlay, (0, 0))

        self._draw_centered_text("游戏结束", self.font_large, CYBER_GREEN,
                                 self.height // 2 - 130)
        self._draw_centered_text(f"分数: {self.score} | 最高分: {self.best_score}",
                                 self.font_small, (0, 255, 204, 102),
                                 self.height // 2 - 80)

        elapsed = (pygame.time.get_ticks() - self.start_time) / 1000 if self.start_time else 0
        if elapsed < 60:
            time_str = f"{elapsed:.1f}s"
        else:
            minutes = int(elapsed) // 60
            seconds = int(elapsed) % 60
            time_str = f"{minutes}m{seconds}s"

        stats_lines = [
            f"蛇长度: {len(self.snake)} | 等级: {self.level}",
            f"最大连击: x{self.max_combo} | 存活: {time_str}",
            f"难度: {DIFFICULTIES[self.difficulty]['label']}",
        ]
        for i, line in enumerate(stats_lines):
            self._draw_centered_text(line, self.font_small, (0, 255, 204, 85),
                                     self.height // 2 - 40 + i * 22)

        for btn in self.buttons:
            btn.hovered = btn.rect.collidepoint(pygame.mouse.get_pos())
            btn.draw(self.screen)

    def _draw_centered_text(self, text: str, font, color, y: int) -> pygame.Rect:
        text_surf = font.render(text, True, color)
        rect = text_surf.get_rect(center=(self.width // 2, y))
        self.screen.blit(text_surf, rect)
        return rect

    def run(self):
        print("\n" + "="*60)
        print("[SNAKE] 贪吃蛇终极版 - 调试模式")
        print("="*60)
        print("观察控制台输出，了解程序运行与代码间的关系！")
        print("="*60 + "\n")

        # 先测试音效系统
        print("[DEBUG] 测试音效系统...")
        if self.sound_enabled:
            self.sound_gen.play('click')
            print("[DEBUG] 已播放点击音效，你听到了吗？")

        # 然后播放背景音乐
        print(f"[DEBUG] 准备播放背景音乐: {self.current_music_style}")
        print(f"[DEBUG] music_gen.music_enabled = {self.music_gen.music_enabled}")
        print(f"[DEBUG] music_gen.music_volume = {self.music_gen.music_volume}")
        if self.music_gen.music_enabled:
            self.music_gen.play_music(self.current_music_style)

        running = True
        while running:
            running = self.handle_input()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


def main():
    game = SnakeGame()
    game.run()


if __name__ == "__main__":
    main()
