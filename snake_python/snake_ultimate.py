#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Snake Ultimate - Python/Pygame Edition
A炫酷贪吃蛇游戏 with neon effects, combos, and more!
"""

import pygame
import pygame.mixer
import sys
import random
import math
import os
from collections import deque
import struct

# Constants
CELL = 20
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600

# Colors
BLACK = (0, 0, 0)
CYBER_GREEN = (0, 255, 204)
DARK_BG = (3, 13, 20)

# Skin definitions
SKINS = {
    'cyber': {
        'name': 'CYBERPUNK',
        'glow': (0, 255, 204),
        'eye': (5, 14, 20),
        'color_func': lambda i, n, frame: (
            int(0),
            int(255 - i/n * 50),
            int(204 - i/n * 40)
        ),
        'head': (0, 255, 204)
    },
    'rainbow': {
        'name': 'RAINBOW',
        'glow': (255, 0, 255),
        'eye': (0, 0, 0),
        'color_func': lambda i, n, frame: (
            int((i/n * 360 + frame * 3) % 360),
            100,
            60
        ),
        'head': None,
        'hsl': True
    },
    'fire': {
        'name': 'FIRE',
        'glow': (255, 51, 0),
        'eye': (0, 0, 0),
        'color_func': lambda i, n, frame: (
            int(30 - i/n * 30),
            100,
            int(60 - i/n * 30)
        ),
        'head': (255, 102, 0),
        'hsl': True
    },
    'pixel': {
        'name': 'PIXEL GREEN',
        'glow': (0, 255, 0),
        'eye': (0, 0, 0),
        'color_func': lambda i, n, frame: (
            0,
            int(220 - i/n * 120),
            0
        ),
        'head': (0, 255, 0)
    },
    'skull': {
        'name': 'SKULL DARK',
        'glow': (153, 102, 204),
        'eye': (255, 0, 102),
        'color_func': lambda i, n, frame: (
            int(260 + i/n * 20),
            int(60 - i/n * 30),
            int(35 - i/n * 15)
        ),
        'head': (153, 102, 204),
        'hsl': True
    },
    'neon': {
        'name': 'AURORA',
        'glow': (0, 255, 255),
        'eye': (0, 17, 34),
        'color_func': lambda i, n, frame: (
            int(180 + math.sin(frame * 0.1 + i * 0.5) * 40),
            100,
            int(55 + i/n * 15)
        ),
        'head': (0, 255, 255),
        'hsl': True
    }
}


def hsl_to_rgb(h, s, l):
    """Convert HSL color to RGB."""
    h = h % 360
    s = max(0, min(100, s)) / 100
    l = max(0, min(100, l)) / 100

    c = (1 - abs(2 * l - 1)) * s
    x = c * (1 - abs((h / 60) % 2 - 1))
    m = l - c / 2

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


class Particle:
    """Particle effect class."""

    def __init__(self, x, y, color, size=4):
        self.x = x
        self.y = y
        angle = random.random() * math.pi * 2
        speed = 1.5 + random.random() * 4
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = 1.0
        self.color = color
        self.size = size + random.random() * 4

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vx *= 0.94
        self.vy *= 0.94
        self.life -= 0.03
        return self.life > 0.05

    def draw(self, surface):
        alpha = int(self.life * 255)
        color = (*self.color[:3], alpha)
        size = int(self.size * self.life)
        if size < 1:
            size = 1

        temp_surf = pygame.Surface((size * 2 + 4, size * 2 + 4), pygame.SRCALPHA)
        pygame.draw.circle(temp_surf, color, (size + 2, size + 2), size)
        surface.blit(temp_surf, (self.x - size - 2, self.y - size - 2))


class SoundGenerator:
    """Generate simple sound effects programmatically."""

    def __init__(self):
        self.sample_rate = 44100
        self.sounds = {}
        self._generate_sounds()

    def _generate_wave(self, frequency, duration, wave_type='sine', volume=0.3):
        """Generate a wave buffer."""
        num_samples = int(self.sample_rate * duration)
        buffer = []
        for i in range(num_samples):
            t = i / self.sample_rate
            if wave_type == 'sine':
                sample = math.sin(2 * math.pi * frequency * t)
            elif wave_type == 'square':
                sample = 1.0 if math.sin(2 * math.pi * frequency * t) > 0 else -1.0
            elif wave_type == 'sawtooth':
                sample = 2 * (t * frequency - math.floor(0.5 + t * frequency))
            elif wave_type == 'triangle':
                sample = abs(4 * (t * frequency - math.floor(t * frequency + 0.5))) - 1
            else:
                sample = math.sin(2 * math.pi * frequency * t)

            # Apply envelope
            envelope = 1.0
            if i < num_samples * 0.1:
                envelope = i / (num_samples * 0.1)
            elif i > num_samples * 0.7:
                envelope = 1.0 - (i - num_samples * 0.7) / (num_samples * 0.3)

            buffer.append(int(sample * envelope * volume * 32767))
        return buffer

    def _create_sound(self, wave_data):
        """Create pygame Sound from wave data."""
        # Convert to stereo 16-bit
        stereo_data = []
        for sample in wave_data:
            stereo_data.append(sample)
            stereo_data.append(sample)

        byte_data = struct.pack('<' + 'h' * len(stereo_data), *stereo_data)
        return pygame.mixer.Sound(buffer=byte_data)

    def _generate_sounds(self):
        """Generate all game sounds."""
        # Eat normal food - ascending blip
        eat_wave = []
        for i, freq in enumerate([440, 550, 660]):
            eat_wave.extend(self._generate_wave(freq, 0.08, 'sine', 0.25))
        self.sounds['eat'] = self._create_sound(eat_wave)

        # Eat super food - bright chime
        super_wave = []
        for freq in [523, 659, 784, 1047]:
            super_wave.extend(self._generate_wave(freq, 0.1, 'sine', 0.3))
        self.sounds['super'] = self._create_sound(super_wave)

        # Level up - fanfare
        level_wave = []
        notes = [523, 659, 784, 659, 784, 1047]
        for freq in notes:
            level_wave.extend(self._generate_wave(freq, 0.12, 'triangle', 0.25))
        self.sounds['levelup'] = self._create_sound(level_wave)

        # Combo effect
        combo_wave = []
        for i in range(3):
            combo_wave.extend(self._generate_wave(880 + i * 110, 0.06, 'square', 0.15))
        self.sounds['combo'] = self._create_sound(combo_wave)

        # Death sound - descending buzz
        death_wave = []
        for i in range(20):
            freq = max(100, 400 - i * 15)
            death_wave.extend(self._generate_wave(freq, 0.05, 'sawtooth', 0.2 - i * 0.008))
        self.sounds['death'] = self._create_sound(death_wave)

        # Move/turn sound (subtle)
        move_wave = self._generate_wave(200, 0.03, 'sine', 0.05)
        self.sounds['move'] = self._create_sound(move_wave)

    def play(self, name):
        """Play a sound by name."""
        if name in self.sounds:
            try:
                self.sounds[name].play()
            except Exception:
                pass


class Trail:
    """Snake trail effect."""

    def __init__(self, x, y, size):
        self.x = x
        self.y = y
        self.life = 1.0
        self.size = size

    def update(self):
        self.life -= 0.06
        return self.life > 0.02

    def draw(self, surface, glow_color):
        alpha = int(self.life * 0.3 * 255)
        color = (*glow_color[:3], alpha)
        size = int(self.size * self.life / 2)
        if size < 1:
            size = 1
        temp_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        pygame.draw.circle(temp_surf, color, (size, size), size)
        surface.blit(temp_surf, (self.x - size, self.y - size))


class SnakeGame:
    """Main Snake Ultimate game class."""

    def __init__(self):
        pygame.init()
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        self.width = WINDOW_WIDTH
        self.height = WINDOW_HEIGHT
        self.screen = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE)
        pygame.display.set_caption("🐍 SNAKE ULTIMATE")
        self.clock = pygame.time.Clock()

        self.cols = self.width // CELL
        self.rows = self.height // CELL

        # Sound
        self.sound_enabled = True
        self.sound_gen = SoundGenerator()

        # Game state
        self.state = 'idle'  # idle, running, paused, dead
        self.snake = []
        self.dir = (1, 0)
        self.next_dir = (1, 0)
        self.food = None
        self.super_food = None
        self.obstacles = []
        self.score = 0
        self.best_score = 0
        self.level = 1
        self.frame = 0
        self.combo = 1
        self.last_eat_time = 0
        self.combo_timeout = 2000

        # Settings
        self.skin = 'cyber'
        self.speed = 110  # ms per frame
        self.wall_wrap = True

        # Effects
        self.particles = []
        self.trails = []
        self.shake_amount = 0
        self.shake_decay = 0.9
        self.show_combo = False
        self.combo_timer = 0

        # UI
        self.font_large = None
        self.font = None
        self.font_small = None
        self._init_fonts()

        # Last update time
        self.last_update = 0

        self.init_game()

    def _init_fonts(self):
        """Initialize fonts."""
        try:
            self.font_large = pygame.font.SysFont('Courier New', 48, bold=True)
            self.font = pygame.font.SysFont('Courier New', 24, bold=True)
            self.font_small = pygame.font.SysFont('Courier New', 14)
        except Exception:
            self.font_large = pygame.font.Font(None, 48)
            self.font = pygame.font.Font(None, 24)
            self.font_small = pygame.font.Font(None, 14)

    def init_game(self):
        """Initialize game state."""
        cx = self.cols // 2
        cy = self.rows // 2
        self.snake = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.dir = (1, 0)
        self.next_dir = (1, 0)
        self.score = 0
        self.level = 1
        self.frame = 0
        self.combo = 1
        self.last_eat_time = 0
        self.particles = []
        self.trails = []
        self.shake_amount = 0
        self.obstacles = self.gen_obstacles()
        self.food = self.rnd_food()
        self.super_food = None
        self.state = 'idle'

    def gen_obstacles(self):
        """Generate obstacles."""
        obs = []
        cx = self.cols // 2
        cy = self.rows // 2
        count = 10 + self.level * 2
        tries = 0
        while len(obs) < count and tries < 1000:
            x = random.randint(0, self.cols - 1)
            y = random.randint(0, self.rows - 1)
            safe = abs(x - cx) < 5 and abs(y - cy) < 5
            if not safe and not any(o[0] == x and o[1] == y for o in obs):
                obs.append((x, y))
            tries += 1
        return obs

    def rnd_food(self):
        """Generate random food position."""
        tries = 0
        while tries < 500:
            x = random.randint(0, self.cols - 1)
            y = random.randint(0, self.rows - 1)
            in_snake = any(s[0] == x and s[1] == y for s in self.snake)
            in_obs = any(o[0] == x and o[1] == y for o in self.obstacles)
            in_super = self.super_food and self.super_food[0] == x and self.super_food[1] == y
            if not in_snake and not in_obs and not in_super:
                return (x, y)
            tries += 1
        return (self.cols // 2, self.rows // 2)

    def spawn_super_food(self):
        """Chance to spawn super food."""
        if self.super_food is not None:
            return
        if random.random() < 0.15:
            tries = 0
            while tries < 500:
                x = random.randint(0, self.cols - 1)
                y = random.randint(0, self.rows - 1)
                in_snake = any(s[0] == x and s[1] == y for s in self.snake)
                in_obs = any(o[0] == x and o[1] == y for o in self.obstacles)
                in_food = self.food and self.food[0] == x and self.food[1] == y
                if not in_snake and not in_obs and not in_food:
                    self.super_food = (x, y, 300)
                    return
                tries += 1

    def shake(self, amount=10):
        """Trigger screen shake."""
        self.shake_amount = amount

    def play_sound(self, name):
        """Play a sound effect if enabled."""
        if self.sound_enabled:
            self.sound_gen.play(name)

    def spawn_particles(self, gx, gy, color, count=12):
        """Spawn particles at grid position."""
        cx = gx * CELL + CELL // 2
        cy = gy * CELL + CELL // 2
        for _ in range(count):
            self.particles.append(Particle(cx, cy, color))

    def show_combo_effect(self):
        """Show combo popup."""
        self.show_combo = True
        self.combo_timer = 60

    def step(self):
        """Main game step."""
        self.frame += 1
        self.dir = self.next_dir

        # Add trail
        if self.snake:
            hx, hy = self.snake[0]
            self.trails.insert(0, Trail(hx * CELL + CELL // 2, hy * CELL + CELL // 2, CELL * 0.7))
            if len(self.trails) > len(self.snake) * 3:
                self.trails.pop()

        # Move snake
        hx, hy = self.snake[0]
        dx, dy = self.dir
        new_hx = hx + dx
        new_hy = hy + dy

        # Wall wrap or collision
        if self.wall_wrap:
            new_hx = (new_hx + self.cols) % self.cols
            new_hy = (new_hy + self.rows) % self.rows
        else:
            if new_hx < 0 or new_hx >= self.cols or new_hy < 0 or new_hy >= self.rows:
                self.die()
                return

        # Self collision
        if any(s[0] == new_hx and s[1] == new_hy for s in self.snake):
            self.die()
            return

        # Obstacle collision
        if any(o[0] == new_hx and o[1] == new_hy for o in self.obstacles):
            self.shake(8)
            self.die()
            return

        self.snake.insert(0, (new_hx, new_hy))

        now = pygame.time.get_ticks()
        ate = False

        # Eat food
        if self.food and new_hx == self.food[0] and new_hy == self.food[1]:
            ate = True
            gain = 10 + self.level * 2
            if now - self.last_eat_time < self.combo_timeout:
                self.combo = min(self.combo + 1, 10)
                gain = int(gain * (1 + self.combo * 0.2))
                self.show_combo_effect()
                if self.combo > 2:
                    self.play_sound('combo')
            else:
                self.combo = 1
            self.last_eat_time = now
            self.score += gain
            if self.score > self.best_score:
                self.best_score = self.score
            self.spawn_particles(new_hx, new_hy, SKINS[self.skin]['glow'], 20)
            self.play_sound('eat')
            new_level = len(self.snake) // 10 + 1
            if new_level > self.level:
                self.level = new_level
                self.shake(10)
                self.play_sound('levelup')
            self.food = self.rnd_food()
            self.spawn_super_food()
        elif self.super_food and new_hx == self.super_food[0] and new_hy == self.super_food[1]:
            ate = True
            gain = 50 + self.level * 5
            self.score += gain
            if self.score > self.best_score:
                self.best_score = self.score
            self.spawn_particles(new_hx, new_hy, (255, 215, 0), 40)
            self.spawn_particles(new_hx, new_hy, (255, 102, 0), 30)
            self.shake(15)
            self.play_sound('super')
            self.super_food = None

        if not ate:
            self.snake.pop()

        # Update super food
        if self.super_food:
            sx, sy, life = self.super_food
            life -= 1
            if life <= 0:
                self.super_food = None
            else:
                self.super_food = (sx, sy, life)

    def die(self):
        """Handle death."""
        self.state = 'dead'
        self.shake(20)
        self.play_sound('death')
        for i, seg in enumerate(self.snake):
            self.spawn_particles(seg[0], seg[1], SKINS[self.skin]['glow'], 8)

    def handle_input(self):
        """Handle input events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.toggle_pause()
                elif event.key == pygame.K_r:
                    self.start_game()
                elif event.key == pygame.K_TAB:
                    skins = list(SKINS.keys())
                    idx = skins.index(self.skin)
                    self.skin = skins[(idx + 1) % len(skins)]
                elif self.state == 'running':
                    if (event.key == pygame.K_UP or event.key == pygame.K_w) and self.dir[1] != 1:
                        self.next_dir = (0, -1)
                    elif (event.key == pygame.K_DOWN or event.key == pygame.K_s) and self.dir[1] != -1:
                        self.next_dir = (0, 1)
                    elif (event.key == pygame.K_LEFT or event.key == pygame.K_a) and self.dir[0] != 1:
                        self.next_dir = (-1, 0)
                    elif (event.key == pygame.K_RIGHT or event.key == pygame.K_d) and self.dir[0] != -1:
                        self.next_dir = (1, 0)
            elif event.type == pygame.VIDEORESIZE:
                self.width = max(400, event.w)
                self.height = max(300, event.h)
                self.screen = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE)
                self.cols = self.width // CELL
                self.rows = self.height // CELL
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if self.state == 'idle' or self.state == 'dead':
                    self.start_game()
        return True

    def toggle_pause(self):
        """Toggle pause state."""
        if self.state == 'running':
            self.state = 'paused'
        elif self.state == 'paused':
            self.state = 'running'

    def start_game(self):
        """Start a new game."""
        self.init_game()
        self.state = 'running'
        self.last_update = pygame.time.get_ticks()

    def update(self):
        """Update game state."""
        self.particles = [p for p in self.particles if p.update()]
        self.trails = [t for t in self.trails if t.update()]

        if self.shake_amount > 0:
            self.shake_amount *= self.shake_decay

        if self.show_combo:
            self.combo_timer -= 1
            if self.combo_timer <= 0:
                self.show_combo = False

        if self.state == 'idle' or self.state == 'dead':
            self.frame += 1

        if self.state == 'running':
            now = pygame.time.get_ticks()
            if now - self.last_update >= self.speed:
                self.step()
                self.last_update = now

    def get_offset(self):
        """Get screen shake offset."""
        if self.shake_amount > 0:
            return (
                int((random.random() - 0.5) * self.shake_amount),
                int((random.random() - 0.5) * self.shake_amount)
            )
        return (0, 0)

    def get_skin_color(self, i, n):
        """Get color for snake segment based on skin."""
        skin = SKINS[self.skin]
        color_data = skin['color_func'](i, n, self.frame)
        if skin.get('hsl', False):
            return hsl_to_rgb(*color_data)
        return color_data

    def draw(self):
        """Draw everything."""
        offset_x, offset_y = self.get_offset()

        bg_grad = pygame.Surface((self.width, self.height))
        if self.skin == 'cyber':
            bg_color1 = (10, 26, 42)
            bg_color2 = (0, 5, 10)
        elif self.skin == 'fire':
            bg_color1 = (26, 10, 5)
            bg_color2 = (5, 2, 0)
        elif self.skin == 'neon':
            hue = (self.frame * 0.2) % 360
            bg_color1 = hsl_to_rgb(hue, 30, 10)
            bg_color2 = (0, 5, 10)
        else:
            bg_color1 = (5, 8, 16)
            bg_color2 = (0, 0, 0)

        for y in range(self.height):
            t = y / self.height
            r = int(bg_color1[0] * (1 - t) + bg_color2[0] * t)
            g = int(bg_color1[1] * (1 - t) + bg_color2[1] * t)
            b = int(bg_color1[2] * (1 - t) + bg_color2[2] * t)
            pygame.draw.line(bg_grad, (r, g, b), (0, y), (self.width, y))

        self.screen.blit(bg_grad, (0, 0))

        grid_alpha = int((0.15 + math.sin(self.frame * 0.05) * 0.05) * 255)
        grid_color = (0, 80, 100, grid_alpha)
        for x in range(0, self.width + 1, CELL):
            pygame.draw.line(self.screen, grid_color[:3], (x, 0), (x, self.height))
        for y in range(0, self.height + 1, CELL):
            pygame.draw.line(self.screen, grid_color[:3], (0, y), (self.width, y))

        draw_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

        trail_color = SKINS[self.skin]['glow']
        for trail in self.trails:
            trail.draw(draw_surf, trail_color)

        for obs in self.obstacles:
            ox, oy = obs
            x = ox * CELL
            y = oy * CELL
            pulse = 0.5 + 0.5 * math.sin(self.frame * 0.1 + ox + oy)
            pygame.draw.rect(draw_surf, (26, 26, 46), (x + 1, y + 1, CELL - 2, CELL - 2))
            pygame.draw.rect(draw_surf, (68, 68, 170), (x + 2, y + 2, CELL - 4, CELL - 4), 1)
            pygame.draw.rect(draw_surf, (34, 34, 68), (x + 5, y + 5, CELL - 10, CELL - 10))
            corner_alpha = int((0.3 + pulse * 0.3) * 255)
            pygame.draw.rect(draw_surf, (100, 100, 255, corner_alpha), (x + 2, y + 2, 4, 4))

        if self.food:
            fx, fy = self.food
            x = fx * CELL
            y = fy * CELL
            t = pygame.time.get_ticks() / 400
            pulse = 0.75 + 0.25 * math.sin(t)
            alpha = int(pulse * 255)
            pygame.draw.rect(draw_surf, (255, 60, 100, alpha), (x + 3, y + 3, CELL - 6, CELL - 6))
            pygame.draw.rect(draw_surf, (255, 120, 150, int(pulse * 0.9 * 255)), (x + 1, y + 1, CELL - 2, CELL - 2), 2)
            pygame.draw.rect(draw_surf, (255, 200, 200, int(pulse * 0.6 * 255)), (x + 7, y + 7, CELL - 14, CELL - 14))

        if self.super_food:
            sx, sy, life = self.super_food
            x = sx * CELL + CELL // 2
            y = sy * CELL + CELL // 2
            t = pygame.time.get_ticks() / 200
            pulse = 0.8 + 0.2 * math.sin(t)
            rot = self.frame * 0.1

            points = []
            for i in range(5):
                angle = (i * math.pi * 2) / 5 - math.pi / 2 + rot
                inner_angle = angle + math.pi / 5
                outer_r = (CELL / 2 - 2) * pulse
                inner_r = CELL / 4
                points.append((x + math.cos(angle) * outer_r, y + math.sin(angle) * outer_r))
                points.append((x + math.cos(inner_angle) * inner_r, y + math.sin(inner_angle) * inner_r))
            if len(points) >= 3:
                pygame.draw.polygon(draw_surf, (255, 215, 0, int(pulse * 255)), points)
                pygame.draw.polygon(draw_surf, (255, 255, 255, int(pulse * 255)), points, 2)
            pygame.draw.circle(draw_surf, (255, 255, 255, int(pulse * 0.8 * 255)), (x, y), 4)

            life_p = life / 300
            pygame.draw.rect(draw_surf, (255, 215, 0, int(0.5 * life_p * 255)),
                           (sx * CELL, sy * CELL - 4, int(CELL * life_p), 2))

        n = len(self.snake)
        skin = SKINS[self.skin]
        for i in reversed(range(n)):
            seg = self.snake[i]
            sx, sy = seg
            x = sx * CELL
            y = sy * CELL
            color = self.get_skin_color(i, n)

            if i == 0:
                head_color = skin.get('head')
                if head_color:
                    color = head_color
                pygame.draw.rect(draw_surf, color, (x, y, CELL, CELL))

                ex, ey = self.dir
                base_x = x + CELL // 2
                base_y = y + CELL // 2
                fwd = 5
                side = 4
                eye_color = skin['eye']
                pygame.draw.rect(draw_surf, eye_color,
                               (base_x + ex * fwd + ey * side - 2,
                                base_y + ey * fwd - ex * side - 2, 4, 4))
                pygame.draw.rect(draw_surf, eye_color,
                               (base_x + ex * fwd - ey * side - 2,
                                base_y + ey * fwd + ex * side - 2, 4, 4))

                if self.frame % 6 < 3:
                    tongue_color = (255, 68, 102)
                    t_points = [
                        (base_x + ex * CELL // 2, base_y + ey * CELL // 2),
                        (base_x + ex * (CELL // 2 + 5) + ey * 2, base_y + ey * (CELL // 2 + 5) - ex * 2),
                        (base_x + ex * (CELL // 2 + 8) + ey * 4, base_y + ey * (CELL // 2 + 8) - ex * 4),
                        (base_x + ex * (CELL // 2 + 5) + ey * 2, base_y + ey * (CELL // 2 + 5) - ex * 2),
                        (base_x + ex * (CELL // 2 + 8) - ey * 4, base_y + ey * (CELL // 2 + 8) + ex * 4),
                    ]
                    pygame.draw.lines(draw_surf, tongue_color, False, t_points, 2)
            else:
                if self.skin == 'skull':
                    pygame.draw.rect(draw_surf, color, (x + 1, y + 1, CELL - 2, CELL - 2))
                    if i % 3 == 0:
                        pygame.draw.rect(draw_surf, (255, 255, 255, 38), (x + 3, y + 3, 4, 4))
                        pygame.draw.rect(draw_surf, (255, 255, 255, 38), (x + CELL - 7, y + 3, 4, 4))
                elif self.skin == 'pixel':
                    pygame.draw.rect(draw_surf, color, (x + 1, y + 1, CELL - 2, CELL - 2))
                    pygame.draw.rect(draw_surf, (255, 255, 255, 51), (x + 2, y + 2, 3, 3))
                else:
                    pygame.draw.rect(draw_surf, color, (x + 1, y + 1, CELL - 2, CELL - 2))

        for p in self.particles:
            p.draw(draw_surf)

        self.screen.blit(draw_surf, (offset_x, offset_y))

        self.draw_ui()

        pygame.display.flip()

    def draw_ui(self):
        """Draw UI elements."""
        bar_surf = pygame.Surface((self.width, 50), pygame.SRCALPHA)
        bar_surf.fill((0, 0, 0, 191))
        self.screen.blit(bar_surf, (0, 0))

        title_text = self.font_small.render("SNAKE", True, CYBER_GREEN)
        self.screen.blit(title_text, (16, 16))

        stats = [
            f"SCORE: {self.score}",
            f"BEST: {self.best_score}",
            f"LENGTH: {len(self.snake)}",
            f"LEVEL: {self.level}",
            f"COMBO: x{self.combo}"
        ]
        combo_color = (255, 215, 0) if self.combo > 1 else CYBER_GREEN

        for i, stat in enumerate(stats):
            color = combo_color if i == 4 else CYBER_GREEN
            text = self.font_small.render(stat, True, color)
            self.screen.blit(text, (self.width - 200 + i % 3 * 100, 8 + (i // 3) * 18))

        skin_text = self.font_small.render(SKINS[self.skin]['name'] + " (TAB to switch)", True, (0, 255, 204, 136))
        self.screen.blit(skin_text, (self.width // 2 - 80, 16))

        if self.show_combo:
            combo_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            scale = 1.0 + (60 - self.combo_timer) / 60 * 0.2
            combo_text = self.font_large.render(f"COMBO x{self.combo}!", True, (255, 215, 0))
            text_rect = combo_text.get_rect(center=(self.width // 2, self.height // 2))
            scaled_surf = pygame.transform.smoothscale(combo_text,
                                                      (int(text_rect.width * scale), int(text_rect.height * scale)))
            scaled_rect = scaled_surf.get_rect(center=(self.width // 2, self.height // 2 - (60 - self.combo_timer) * 0.5))
            combo_surf.blit(scaled_surf, scaled_rect)
            self.screen.blit(combo_surf, (0, 0))

        if self.state == 'idle' or self.state == 'dead':
            overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            overlay.fill((0, 5, 10, 235))
            self.screen.blit(overlay, (0, 0))

            if self.state == 'idle':
                title = "SNAKE"
                sub = "ULTIMATE EDITION - Python"
                hint = "Arrow Keys / WASD to Move | Space to Pause | TAB to Switch Skin\nEat normal food +10 | Gold star +50 | Quick combos for bonus!"
                btn_text = "Click or Press R to Start"
            else:
                title = "GAME OVER"
                sub = f"SCORE: {self.score} | BEST: {self.best_score}"
                hint = f"Max Combo: x{self.combo}"
                btn_text = "Click or Press R to Restart"

            title_surf = self.font_large.render(title, True, CYBER_GREEN)
            self.screen.blit(title_surf, title_surf.get_rect(center=(self.width // 2, self.height // 2 - 100)))

            sub_surf = self.font_small.render(sub, True, (0, 255, 204, 102))
            self.screen.blit(sub_surf, sub_surf.get_rect(center=(self.width // 2, self.height // 2 - 40)))

            for i, line in enumerate(hint.split('\n')):
                hint_surf = self.font_small.render(line, True, (0, 255, 204, 85))
                self.screen.blit(hint_surf, hint_surf.get_rect(center=(self.width // 2, self.height // 2 + i * 20)))

            btn_surf = self.font.render(btn_text, True, CYBER_GREEN)
            btn_rect = btn_surf.get_rect(center=(self.width // 2, self.height // 2 + 80))
            pygame.draw.rect(self.screen, CYBER_GREEN, btn_rect.inflate(20, 10), 2)
            self.screen.blit(btn_surf, btn_rect)

        elif self.state == 'paused':
            pause_surf = self.font_large.render("PAUSED", True, CYBER_GREEN)
            self.screen.blit(pause_surf, pause_surf.get_rect(center=(self.width // 2, self.height // 2)))

    def run(self):
        """Main game loop."""
        running = True
        while running:
            running = self.handle_input()
            self.update()
            self.draw()
            self.clock.tick(60)
        pygame.quit()
        sys.exit()


def main():
    game = SnakeGame()
    game.run()


if __name__ == "__main__":
    main()
