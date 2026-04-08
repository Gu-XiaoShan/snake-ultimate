#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit tests for Snake Ultimate game.
"""

import unittest
import sys
import os
import random
import math

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Mock pygame before importing the game module
from unittest.mock import MagicMock, patch

# Create mock for pygame
pygame_mock = MagicMock()
pygame_mock.mixer = MagicMock()
pygame_mock.mixer.Sound = MagicMock()
pygame_mock.SRCALPHA = 0
pygame_mock.RESIZABLE = 0
pygame_mock.QUIT = 1
pygame_mock.KEYDOWN = 2
pygame_mock.VIDEORESIZE = 3
pygame_mock.MOUSEBUTTONDOWN = 4
pygame_mock.K_SPACE = 32
pygame_mock.K_r = 114
pygame_mock.K_TAB = 9
pygame_mock.K_UP = 273
pygame_mock.K_DOWN = 274
pygame_mock.K_LEFT = 276
pygame_mock.K_RIGHT = 275
pygame_mock.K_w = 119
pygame_mock.K_s = 115
pygame_mock.K_a = 97
pygame_mock.K_d = 100
pygame_mock.time = MagicMock()
pygame_mock.time.get_ticks = MagicMock(return_value=0)
pygame_mock.font = MagicMock()
pygame_mock.font.SysFont = MagicMock(return_value=MagicMock())
pygame_mock.Surface = MagicMock()
pygame_mock.draw = MagicMock()

sys.modules['pygame'] = pygame_mock
sys.modules['pygame.mixer'] = pygame_mock.mixer

from snake_ultimate import (
    hsl_to_rgb, Particle, Trail, SnakeGame, SKINS,
    CELL, WINDOW_WIDTH, WINDOW_HEIGHT
)


class TestHSLToRGB(unittest.TestCase):
    """Tests for the hsl_to_rgb function."""

    def test_red(self):
        """Test HSL red color conversion."""
        result = hsl_to_rgb(0, 100, 50)
        self.assertEqual(result[0], 255)  # R
        self.assertAlmostEqual(result[1], 0, delta=1)  # G
        self.assertAlmostEqual(result[2], 0, delta=1)  # B

    def test_green(self):
        """Test HSL green color conversion."""
        result = hsl_to_rgb(120, 100, 50)
        self.assertAlmostEqual(result[0], 0, delta=1)  # R
        self.assertEqual(result[1], 255)  # G
        self.assertAlmostEqual(result[2], 0, delta=1)  # B

    def test_blue(self):
        """Test HSL blue color conversion."""
        result = hsl_to_rgb(240, 100, 50)
        self.assertAlmostEqual(result[0], 0, delta=1)  # R
        self.assertAlmostEqual(result[1], 0, delta=1)  # G
        self.assertEqual(result[2], 255)  # B

    def test_white(self):
        """Test HSL white color conversion."""
        result = hsl_to_rgb(0, 0, 100)
        self.assertEqual(result, (255, 255, 255))

    def test_black(self):
        """Test HSL black color conversion."""
        result = hsl_to_rgb(0, 0, 0)
        self.assertEqual(result, (0, 0, 0))

    def test_gray(self):
        """Test HSL gray color conversion."""
        result = hsl_to_rgb(0, 0, 50)
        # Due to rounding, gray 50% lightness may be 127 or 128
        self.assertAlmostEqual(result[0], 128, delta=1)
        self.assertAlmostEqual(result[1], 128, delta=1)
        self.assertAlmostEqual(result[2], 128, delta=1)

    def test_hue_wrap(self):
        """Test that hue wraps around 360."""
        result1 = hsl_to_rgb(0, 100, 50)
        result2 = hsl_to_rgb(360, 100, 50)
        result3 = hsl_to_rgb(720, 100, 50)
        self.assertEqual(result1, result2)
        self.assertEqual(result2, result3)

    def test_saturation_clamp(self):
        """Test that saturation is clamped to 0-100."""
        result1 = hsl_to_rgb(0, -50, 50)
        result2 = hsl_to_rgb(0, 0, 50)
        self.assertEqual(result1, result2)

        result3 = hsl_to_rgb(0, 150, 50)
        result4 = hsl_to_rgb(0, 100, 50)
        self.assertEqual(result3, result4)

    def test_lightness_clamp(self):
        """Test that lightness is clamped to 0-100."""
        result1 = hsl_to_rgb(0, 100, -50)
        result2 = hsl_to_rgb(0, 100, 0)
        self.assertEqual(result1, result2)

        result3 = hsl_to_rgb(0, 100, 150)
        result4 = hsl_to_rgb(0, 100, 100)
        self.assertEqual(result3, result4)


class TestParticle(unittest.TestCase):
    """Tests for the Particle class."""

    def setUp(self):
        """Set up test fixtures."""
        random.seed(42)  # For reproducible tests

    def test_particle_creation(self):
        """Test particle creation with default values."""
        particle = Particle(100, 100, (255, 0, 0))
        self.assertEqual(particle.x, 100)
        self.assertEqual(particle.y, 100)
        self.assertEqual(particle.life, 1.0)
        self.assertEqual(particle.color, (255, 0, 0))

    def test_particle_creation_with_size(self):
        """Test particle creation with custom size."""
        particle = Particle(100, 100, (255, 0, 0), size=8)
        self.assertGreaterEqual(particle.size, 8)
        self.assertLessEqual(particle.size, 12)

    def test_particle_update_decreases_life(self):
        """Test that updating a particle decreases its life."""
        particle = Particle(100, 100, (255, 0, 0))
        initial_life = particle.life
        particle.update()
        self.assertLess(particle.life, initial_life)

    def test_particle_update_changes_position(self):
        """Test that updating a particle changes its position."""
        particle = Particle(100, 100, (255, 0, 0))
        initial_x = particle.x
        initial_y = particle.y
        particle.update()
        # Position should change due to velocity
        self.assertNotEqual(particle.x, initial_x)
        self.assertNotEqual(particle.y, initial_y)

    def test_particle_update_applies_friction(self):
        """Test that velocity decreases due to friction."""
        particle = Particle(100, 100, (255, 0, 0))
        initial_vx = particle.vx
        initial_vy = particle.vy
        particle.update()
        self.assertLess(abs(particle.vx), abs(initial_vx))
        self.assertLess(abs(particle.vy), abs(initial_vy))

    def test_particle_lifecycle(self):
        """Test particle lifecycle - should die after enough updates."""
        particle = Particle(100, 100, (255, 0, 0))
        # Particle loses 0.03 life per update, starts at 1.0
        # Should die when life <= 0.05
        # Need at least 32 updates: (1.0 - 0.05) / 0.03 ≈ 31.67
        for _ in range(35):
            alive = particle.update()
        self.assertFalse(alive)

    def test_particle_initial_updates_return_true(self):
        """Test that particle returns True for initial updates."""
        particle = Particle(100, 100, (255, 0, 0))
        for _ in range(20):
            self.assertTrue(particle.update())


class TestTrail(unittest.TestCase):
    """Tests for the Trail class."""

    def test_trail_creation(self):
        """Test trail creation."""
        trail = Trail(100, 100, 20)
        self.assertEqual(trail.x, 100)
        self.assertEqual(trail.y, 100)
        self.assertEqual(trail.life, 1.0)
        self.assertEqual(trail.size, 20)

    def test_trail_update_decreases_life(self):
        """Test that updating a trail decreases its life."""
        trail = Trail(100, 100, 20)
        initial_life = trail.life
        trail.update()
        self.assertLess(trail.life, initial_life)

    def test_trail_lifecycle(self):
        """Test trail lifecycle - should die after enough updates."""
        trail = Trail(100, 100, 20)
        # Trail loses 0.06 life per update, starts at 1.0
        # Should die when life <= 0.02
        for _ in range(17):
            alive = trail.update()
        self.assertFalse(alive)

    def test_trail_initial_updates_return_true(self):
        """Test that trail returns True for initial updates."""
        trail = Trail(100, 100, 20)
        for _ in range(10):
            self.assertTrue(trail.update())


class TestSnakeGame(unittest.TestCase):
    """Tests for the SnakeGame class."""

    def setUp(self):
        """Set up test fixtures."""
        random.seed(42)  # For reproducible tests
        pygame_mock.time.get_ticks.return_value = 0
        self.game = SnakeGame()

    def test_game_initialization(self):
        """Test game initializes correctly."""
        self.assertEqual(self.game.state, 'idle')
        self.assertEqual(self.game.score, 0)
        self.assertEqual(self.game.level, 1)
        self.assertEqual(self.game.combo, 1)
        self.assertIsNotNone(self.game.snake)
        self.assertGreater(len(self.game.snake), 0)

    def test_init_game_resets_state(self):
        """Test that init_game resets game state."""
        self.game.score = 100
        self.game.level = 5
        self.game.state = 'running'
        
        self.game.init_game()
        
        self.assertEqual(self.game.score, 0)
        self.assertEqual(self.game.level, 1)
        self.assertEqual(self.game.state, 'idle')

    def test_snake_initial_length(self):
        """Test that snake starts with correct length."""
        self.assertEqual(len(self.game.snake), 3)

    def test_snake_initial_direction(self):
        """Test that snake starts moving right."""
        self.assertEqual(self.game.dir, (1, 0))
        self.assertEqual(self.game.next_dir, (1, 0))

    def test_gen_obstacles_count(self):
        """Test obstacle generation creates correct count."""
        self.game.level = 1
        obstacles = self.game.gen_obstacles()
        expected_count = 10 + self.game.level * 2
        self.assertEqual(len(obstacles), expected_count)

    def test_gen_obstacles_avoids_center(self):
        """Test that obstacles avoid the center area."""
        cx = self.game.cols // 2
        cy = self.game.rows // 2
        obstacles = self.game.gen_obstacles()
        
        # Check no obstacles are in the safe zone (5 cells from center)
        for obs in obstacles:
            safe = abs(obs[0] - cx) < 5 and abs(obs[1] - cy) < 5
            self.assertFalse(safe)

    def test_rnd_food_not_in_snake(self):
        """Test that random food doesn't spawn in snake."""
        food = self.game.rnd_food()
        in_snake = any(s[0] == food[0] and s[1] == food[1] for s in self.game.snake)
        self.assertFalse(in_snake)

    def test_rnd_food_not_in_obstacles(self):
        """Test that random food doesn't spawn in obstacles."""
        food = self.game.rnd_food()
        in_obstacle = any(o[0] == food[0] and o[1] == food[1] for o in self.game.obstacles)
        self.assertFalse(in_obstacle)

    def test_start_game_changes_state(self):
        """Test that start_game changes state to running."""
        self.game.start_game()
        self.assertEqual(self.game.state, 'running')

    def test_toggle_pause_running_to_paused(self):
        """Test toggling pause from running to paused."""
        self.game.state = 'running'
        self.game.toggle_pause()
        self.assertEqual(self.game.state, 'paused')

    def test_toggle_pause_paused_to_running(self):
        """Test toggling pause from paused to running."""
        self.game.state = 'paused'
        self.game.toggle_pause()
        self.assertEqual(self.game.state, 'running')

    def test_shake_sets_amount(self):
        """Test that shake sets the shake amount."""
        self.game.shake(15)
        self.assertEqual(self.game.shake_amount, 15)

    def test_get_offset_returns_nonzero_when_shaking(self):
        """Test that get_offset returns non-zero when shaking."""
        self.game.shake_amount = 10
        offset = self.game.get_offset()
        # Offset should be non-zero when shaking
        self.assertTrue(offset[0] != 0 or offset[1] != 0)

    def test_get_offset_returns_zero_when_not_shaking(self):
        """Test that get_offset returns zero when not shaking."""
        self.game.shake_amount = 0
        offset = self.game.get_offset()
        self.assertEqual(offset, (0, 0))

    def test_get_skin_color_cyber(self):
        """Test getting skin color for cyber skin."""
        self.game.skin = 'cyber'
        color = self.game.get_skin_color(0, 5)
        self.assertEqual(len(color), 3)
        self.assertIsInstance(color[0], int)
        self.assertIsInstance(color[1], int)
        self.assertIsInstance(color[2], int)

    def test_get_skin_color_rainbow(self):
        """Test getting skin color for rainbow skin (HSL)."""
        self.game.skin = 'rainbow'
        color = self.game.get_skin_color(0, 5)
        self.assertEqual(len(color), 3)

    def test_spawn_particles_adds_particles(self):
        """Test that spawn_particles adds particles to the list."""
        initial_count = len(self.game.particles)
        self.game.spawn_particles(10, 10, (255, 0, 0), count=5)
        self.assertEqual(len(self.game.particles), initial_count + 5)

    def test_show_combo_effect_sets_flags(self):
        """Test that show_combo_effect sets the combo display flags."""
        self.game.show_combo_effect()
        self.assertTrue(self.game.show_combo)
        self.assertEqual(self.game.combo_timer, 60)

    def test_update_filters_dead_particles(self):
        """Test that update removes dead particles."""
        self.game.spawn_particles(10, 10, (255, 0, 0), count=5)
        # Update many times to kill particles
        for _ in range(50):
            self.game.update()
        # All particles should be dead
        self.assertEqual(len(self.game.particles), 0)

    def test_update_filters_dead_trails(self):
        """Test that update removes dead trails."""
        self.game.trails.append(Trail(100, 100, 20))
        # Update many times to kill trails
        for _ in range(30):
            self.game.update()
        # All trails should be dead
        self.assertEqual(len(self.game.trails), 0)

    def test_update_decreases_shake_amount(self):
        """Test that update decreases shake amount over time."""
        self.game.shake_amount = 20
        initial_shake = self.game.shake_amount
        for _ in range(10):
            self.game.update()
        self.assertLess(self.game.shake_amount, initial_shake)

    def test_update_decreases_combo_timer(self):
        """Test that update decreases combo timer."""
        self.game.show_combo = True
        self.game.combo_timer = 10
        for _ in range(15):
            self.game.update()
        self.assertFalse(self.game.show_combo)

    def test_skin_definitions_exist(self):
        """Test that all defined skins have required properties."""
        required_keys = ['name', 'glow', 'eye', 'color_func']
        for skin_name, skin_data in SKINS.items():
            for key in required_keys:
                self.assertIn(key, skin_data, f"Skin {skin_name} missing {key}")

    def test_wall_wrap_behavior(self):
        """Test wall wrap setting exists and can be toggled."""
        original = self.game.wall_wrap
        self.game.wall_wrap = not original
        self.assertEqual(self.game.wall_wrap, not original)

    def test_speed_setting_exists(self):
        """Test speed setting exists."""
        self.assertGreater(self.game.speed, 0)
        self.game.speed = 50
        self.assertEqual(self.game.speed, 50)


class TestComboSystem(unittest.TestCase):
    """Tests for the combo system."""

    def setUp(self):
        """Set up test fixtures."""
        random.seed(42)
        pygame_mock.time.get_ticks.return_value = 0
        self.game = SnakeGame()

    def test_combo_starts_at_one(self):
        """Test that combo starts at 1."""
        self.assertEqual(self.game.combo, 1)

    def test_combo_timeout_exists(self):
        """Test that combo timeout is set."""
        self.assertGreater(self.game.combo_timeout, 0)


class TestSkins(unittest.TestCase):
    """Tests for skin definitions."""

    def test_all_skins_have_unique_names(self):
        """Test that all skins have unique names."""
        names = [skin['name'] for skin in SKINS.values()]
        self.assertEqual(len(names), len(set(names)))

    def test_cyber_skin(self):
        """Test cyber skin definition."""
        skin = SKINS['cyber']
        self.assertEqual(skin['name'], 'CYBERPUNK')
        self.assertEqual(skin['glow'], (0, 255, 204))

    def test_rainbow_skin(self):
        """Test rainbow skin definition."""
        skin = SKINS['rainbow']
        self.assertEqual(skin['name'], 'RAINBOW')
        self.assertTrue(skin.get('hsl', False))

    def test_fire_skin(self):
        """Test fire skin definition."""
        skin = SKINS['fire']
        self.assertEqual(skin['name'], 'FIRE')
        self.assertTrue(skin.get('hsl', False))

    def test_pixel_skin(self):
        """Test pixel skin definition."""
        skin = SKINS['pixel']
        self.assertEqual(skin['name'], 'PIXEL GREEN')
        self.assertEqual(skin['glow'], (0, 255, 0))

    def test_skull_skin(self):
        """Test skull skin definition."""
        skin = SKINS['skull']
        self.assertEqual(skin['name'], 'SKULL DARK')
        self.assertTrue(skin.get('hsl', False))

    def test_neon_skin(self):
        """Test neon skin definition."""
        skin = SKINS['neon']
        self.assertEqual(skin['name'], 'AURORA')
        self.assertTrue(skin.get('hsl', False))


if __name__ == '__main__':
    unittest.main()
