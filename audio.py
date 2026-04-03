#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
音效与背景音乐模块 - 程序化生成游戏音效和背景音乐
无需外部音频文件，通过数学波形合成生成所有游戏音频
"""

import pygame
import math
import struct


class SoundGenerator:
    """程序化音效生成器 - 使用波形合成生成各种游戏音效"""

    def __init__(self):
        """初始化音效生成器，预生成所有音效"""
        self.sample_rate = 44100  # 采样率 (Hz)
        self.sounds = {}           # 音效字典 {名称: pygame.Sound}
        self._generate_sounds()

    def _generate_wave(self, frequency: float, duration: float,
                       wave_type: str = 'sine', volume: float = 0.3) -> list:
        """
        生成指定波形的采样数据

        参数:
            frequency - 频率 (Hz)
            duration  - 持续时间 (秒)
            wave_type - 波形类型: sine(正弦), square(方波), sawtooth(锯齿), triangle(三角)
            volume    - 音量 (0.0-1.0)

        返回:
            采样数据列表 (16位整数)
        """
        num_samples = int(self.sample_rate * duration)
        buffer = []

        for i in range(num_samples):
            t = i / self.sample_rate

            # 根据波形类型计算采样值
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

            # 应用包络（淡入淡出），避免爆音
            envelope = 1.0
            if i < num_samples * 0.1:
                envelope = i / (num_samples * 0.1)       # 淡入
            elif i > num_samples * 0.7:
                envelope = 1.0 - (i - num_samples * 0.7) / (num_samples * 0.3)  # 淡出

            buffer.append(int(sample * envelope * volume * 32767))

        return buffer

    def _create_sound(self, wave_data: list) -> pygame.mixer.Sound:
        """
        将采样数据转换为 pygame Sound 对象（立体声 16位 PCM）

        参数:
            wave_data - 单声道采样数据列表

        返回:
            pygame.mixer.Sound 对象
        """
        # 转换为立体声（复制左声道到右声道）
        stereo_data = []
        for sample in wave_data:
            stereo_data.append(sample)  # 左声道
            stereo_data.append(sample)  # 右声道

        # 打包为二进制数据（小端序 16位有符号整数）
        byte_data = struct.pack('<' + 'h' * len(stereo_data), *stereo_data)
        return pygame.mixer.Sound(buffer=byte_data)

    def _generate_sounds(self):
        """预生成所有游戏音效"""
        # ---- 吃普通食物: 上升三音 ----
        eat_wave = []
        for freq in [440, 550, 660]:
            eat_wave.extend(self._generate_wave(freq, 0.08, 'sine', 0.25))
        self.sounds['eat'] = self._create_sound(eat_wave)

        # ---- 吃超级食物: 明亮和弦 ----
        super_wave = []
        for freq in [523, 659, 784, 1047]:
            super_wave.extend(self._generate_wave(freq, 0.1, 'sine', 0.3))
        self.sounds['super'] = self._create_sound(super_wave)

        # ---- 升级: 号角声 ----
        level_wave = []
        for freq in [523, 659, 784, 659, 784, 1047]:
            level_wave.extend(self._generate_wave(freq, 0.12, 'triangle', 0.25))
        self.sounds['levelup'] = self._create_sound(level_wave)

        # ---- 连击: 快速上升方波 ----
        combo_wave = []
        for i in range(3):
            combo_wave.extend(self._generate_wave(880 + i * 110, 0.06, 'square', 0.15))
        self.sounds['combo'] = self._create_sound(combo_wave)

        # ---- 死亡: 下降锯齿波噪音 ----
        death_wave = []
        for i in range(20):
            freq = max(100, 400 - i * 15)
            death_wave.extend(self._generate_wave(freq, 0.05, 'sawtooth', 0.2 - i * 0.008))
        self.sounds['death'] = self._create_sound(death_wave)

        # ---- 按钮点击: 短嘀声 ----
        click_wave = self._generate_wave(800, 0.05, 'sine', 0.2)
        self.sounds['click'] = self._create_sound(click_wave)

        # ---- 按钮悬停: 轻嗒声 ----
        hover_wave = self._generate_wave(600, 0.03, 'sine', 0.1)
        self.sounds['hover'] = self._create_sound(hover_wave)

    def play(self, name: str):
        """
        按名称播放音效，异常时静默忽略

        参数:
            name - 音效名称 ('eat', 'super', 'levelup', 'combo', 'death', 'click', 'hover')
        """
        if name in self.sounds:
            try:
                self.sounds[name].play()
            except Exception:
                pass


class BackgroundMusic:
    """背景音乐生成器 - 程序化生成循环背景音乐"""

    # 预定义的音乐风格
    MUSIC_STYLES = {
        'ambient': {
            'name': '环境电子',
            'tempo': 80,
            'wave_type': 'sine',
            'volume': 0.15,
            'notes': [523, 659, 784, 1047, 784, 659, 523, 392],
        },
        'cyberpunk': {
            'name': '赛博朋克',
            'tempo': 120,
            'wave_type': 'square',
            'volume': 0.12,
            'notes': [220, 330, 440, 330, 220, 165, 220, 330],
        },
        'chill': {
            'name': '轻松旋律',
            'tempo': 100,
            'wave_type': 'triangle',
            'volume': 0.18,
            'notes': [392, 494, 587, 659, 587, 494, 392, 294],
        },
        'retro': {
            'name': '复古游戏',
            'tempo': 140,
            'wave_type': 'sawtooth',
            'volume': 0.1,
            'notes': [262, 330, 392, 523, 392, 330, 262, 196],
        },
    }

    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
        self.current_style = None
        self.is_playing = False
        self.music_volume = 0.3  # 音乐音量 (0.0-1.0)
        self.music_enabled = True

    def _generate_note(self, frequency: float, duration: float,
                       wave_type: str = 'sine', volume: float = 0.3) -> list:
        """生成单个音符的采样数据"""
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

            # ADSR 包络
            envelope = 0.0
            if i < num_samples * 0.1:
                envelope = i / (num_samples * 0.1)  # Attack
            elif i < num_samples * 0.3:
                envelope = 1.0 - (i - num_samples * 0.1) / (num_samples * 0.2) * 0.3  # Decay
            elif i < num_samples * 0.7:
                envelope = 0.7  # Sustain
            else:
                envelope = 0.7 * (1.0 - (i - num_samples * 0.7) / (num_samples * 0.3))  # Release

            buffer.append(int(sample * envelope * volume * 32767))

        return buffer

    def generate_music_loop(self, style_name: str) -> pygame.mixer.Sound:
        """生成指定风格的音乐循环片段"""
        if style_name not in self.MUSIC_STYLES:
            style_name = 'ambient'

        style = self.MUSIC_STYLES[style_name]
        tempo = style['tempo']
        beat_duration = 60.0 / tempo
        wave_type = style['wave_type']
        base_volume = style['volume'] * self.music_volume
        notes = style['notes']

        # 生成和声层（低八度根音）
        harmony_wave = []
        for i, note_freq in enumerate(notes):
            # 每两拍一个和声
            if i % 2 == 0:
                harmony_note = note_freq / 2  # 低八度
                harmony_wave.extend(self._generate_note(harmony_note, beat_duration * 2,
                                                         'sine', base_volume * 0.5))

        # 生成旋律层
        melody_wave = []
        for note_freq in notes:
            melody_wave.extend(self._generate_note(note_freq, beat_duration,
                                                     wave_type, base_volume))

        # 混合和声和旋律
        combined = []
        max_len = max(len(harmony_wave), len(melody_wave))
        for i in range(max_len):
            h = harmony_wave[i] if i < len(harmony_wave) else 0
            m = melody_wave[i] if i < len(melody_wave) else 0
            # 混合并防止溢出
            combined.append(max(-32767, min(32767, h + m)))

        # 转换为立体声
        stereo_data = []
        for sample in combined:
            stereo_data.append(sample)
            stereo_data.append(sample)

        byte_data = struct.pack('<' + 'h' * len(stereo_data), *stereo_data)
        return pygame.mixer.Sound(buffer=byte_data)

    def play_music(self, style_name: str):
        """播放指定风格的背景音乐（循环）"""
        if not self.music_enabled:
            return

        try:
            pygame.mixer.music.stop()
        except Exception:
            pass

        try:
            music_sound = self.generate_music_loop(style_name)

            # 保存到临时文件然后播放（pygame.mixer.music 支持更好的循环）
            import tempfile
            import os
            import wave
            temp_dir = tempfile.gettempdir()
            temp_path = os.path.join(temp_dir, f'snake_music_{style_name}.wav')

            # 使用 wave 模块手动创建 WAV 文件
            raw_data = music_sound.get_raw()
            with wave.open(temp_path, 'wb') as wav_file:
                wav_file.setnchannels(2)  # 立体声
                wav_file.setsampwidth(2)  # 16位
                wav_file.setframerate(self.sample_rate)
                wav_file.writeframes(raw_data)

            pygame.mixer.music.load(temp_path)
            pygame.mixer.music.set_volume(self.music_volume)
            pygame.mixer.music.play(-1)  # 无限循环
            self.current_style = style_name
            self.is_playing = True
        except Exception as e:
            print(f"[背景音乐] 播放出错: {e}")

    def stop_music(self):
        """停止背景音乐"""
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass
        self.is_playing = False

    def set_volume(self, volume: float):
        """设置背景音乐音量 (0.0-1.0)"""
        self.music_volume = max(0.0, min(1.0, volume))
        try:
            pygame.mixer.music.set_volume(self.music_volume)
        except Exception:
            pass

    def toggle_music(self):
        """切换音乐开关状态"""
        self.music_enabled = not self.music_enabled
        if self.music_enabled:
            if self.current_style:
                self.play_music(self.current_style)
        else:
            self.stop_music()
        return self.music_enabled
