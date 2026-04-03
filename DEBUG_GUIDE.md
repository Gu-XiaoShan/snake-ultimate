# 贪吃蛇终极版 - 调试观察指南

## 程序架构概览

```
snake_ultimate.py (入口)
    ↓
game.py (核心游戏类 SnakeGame)
    ├── config.py (配置常量)
    ├── skins.py (皮肤定义)
    ├── audio.py (音效/音乐)
    ├── effects.py (粒子/拖尾特效)
    └── font_manager.py (字体管理)
```

---

## 主循环流程 (game.py:1083-1096)

```python
def run(self):
    # 1. 初始化背景音乐
    if self.music_gen.music_enabled:
        self.music_gen.play_music(self.current_music_style)
    
    running = True
    while running:
        # 步骤1: 处理输入 (handle_input)
        running = self.handle_input()
        
        # 步骤2: 更新游戏状态 (update)
        self.update()
        
        # 步骤3: 渲染画面 (draw)
        self.draw()
        
        # 步骤4: 控制帧率
        self.clock.tick(FPS)  # 60 FPS
```

### 观察点 1: 菜单状态机

**代码位置**: `game.py:152-158`

```python
# 5种菜单状态
MENU_MAIN = 'main_menu'        # 主菜单
MENU_SETTINGS = 'settings'     # 设置界面
MENU_PLAYING = 'playing'       # 游戏中
MENU_PAUSED = 'paused'         # 暂停
MENU_DEAD = 'dead'             # 死亡界面
```

**操作观察**:
- 启动游戏 → `MENU_MAIN`
- 点击"开始游戏" → `MENU_PLAYING`
- 按 ESC/空格 → `MENU_PAUSED`
- 撞墙/撞自己 → `MENU_DEAD`

---

### 观察点 2: 输入处理流程

**代码位置**: `game.py:611-703`

```python
def handle_input(self):
    for event in pygame.event.get():
        # 1. 先让按钮/滑块处理事件
        for btn in self.buttons:
            if btn.handle_event(event, sound_gen):
                handled = True
                break
        
        # 2. 处理键盘事件
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                # 切换暂停/菜单
            if self.menu_state == MENU_PLAYING:
                # 方向键/WASD 控制蛇
                if event.key in (K_UP, K_w):
                    self.next_dir = (0, -1)
        
        # 3. 处理窗口调整
        elif event.type == pygame.VIDEORESIZE:
            self.width = max(MIN_WIDTH, event.w)
            self.height = max(MIN_HEIGHT, event.h)
```

**按键观察**:
- **W/↑**: 向上 (game.py:666-667)
- **S/↓**: 向下 (game.py:668-669) 
- **A/←**: 向左 (game.py:670-671)
- **D/→**: 向右 (game.py:672-673)

---

### 观察点 3: 游戏逻辑更新

**代码位置**: `game.py:502-600`

```python
def step(self):
    # 1. 保存蛇头位置，添加拖尾
    hx, hy = self.snake[0]
    self.trails.insert(0, Trail(hx * CELL + CELL//2, ...))
    
    # 2. 计算新蛇头位置
    new_hx = hx + self.dir[0]
    new_hy = hy + self.dir[1]
    
    # 3. 穿墙检测
    if self.wall_wrap:
        new_hx = (new_hx + self.cols) % self.cols
        new_hy = (new_hy + self.rows) % self.rows
    
    # 4. 碰撞检测
    for seg in self.snake[:-1]:  # 撞自己
        if seg == (new_hx, new_hy):
            self._die()
            return
    for obs in self.obstacles:   # 撞障碍物
        if obs == (new_hx, new_hy):
            self._die()
            return
    
    # 5. 移动蛇 (插入新头)
    self.snake.insert(0, (new_hx, new_hy))
    
    # 6. 吃食物检测
    if new_hx == self.food[0] and new_hy == self.food[1]:
        self.score += gain
        self._spawn_particles(...)  # 粒子特效
        self._play_sound('eat')     # 音效
        self.food = self._rnd_food()
    else:
        self.snake.pop()  # 没吃到，移除蛇尾
```

**游戏速度观察**:
- 简单: 150ms/帧 (config.py:23)
- 普通: 110ms/帧 (config.py:24)
- 困难: 75ms/帧 (config.py:25)

---

### 观察点 4: 渲染流程

**代码位置**: `game.py:755-797`

```python
def draw(self):
    # 1. 绘制背景
    if self.bg_dirty or self.bg_surface is None:
        self._rebuild_background()
    self.screen.blit(self.bg_surface, (0, 0))
    
    # 2. 根据菜单状态绘制不同界面
    if self.menu_state in (MENU_PLAYING, MENU_PAUSED, MENU_DEAD):
        self._draw_game_scene()
    elif self.menu_state == MENU_MAIN:
        self._draw_main_menu()
    elif self.menu_state == MENU_SETTINGS:
        self._draw_settings_menu()
    
    # 3. 翻转显示缓冲区
    pygame.display.flip()
```

**游戏场景绘制顺序** (game.py:770-797):
```
1. 网格线 (_draw_game_scene:771-779)
2. 拖尾残影 (_draw_trails)
3. 障碍物 (_draw_obstacles)
4. 普通食物 (_draw_food)
5. 超级食物 (_draw_super_food)
6. 蛇身 (_draw_snake)
7. 粒子特效 (_draw_particles)
8. 应用屏幕震动偏移
9. UI状态栏 (_draw_game_ui)
10. 暂停/死亡覆盖层
```

---

### 观察点 5: 蛇身渲染与皮肤系统

**代码位置**: `game.py:914-966` + `skins.py`

```python
def _draw_snake(self, surface):
    n = len(self.snake)
    skin = SKINS[self.skin]  # 从 skins.py 获取皮肤
    
    # 从后往前绘制 (蛇尾 → 蛇头)
    for i in reversed(range(n)):
        seg = self.snake[i]
        color = self._get_skin_color(i, n)  # 计算节段颜色
        
        if i == 0:  # 蛇头
            # 绘制眼睛、舌头
            pygame.draw.rect(surface, color, (x, y, CELL, CELL))
            self._draw_eyes(...)
            if self.frame % 6 < 3:  # 舌头动画
                self._draw_tongue(...)
        else:  # 蛇身
            pygame.draw.rect(surface, color, (x+1, y+1, CELL-2, CELL-2))
```

**皮肤颜色计算** (skins.py:21-90):
```python
# 赛博霓虹皮肤
'cyber': {
    'color_func': lambda i, n, frame: (
        0,                                    # R
        max(0, 255 - int(i / n * 50)),     # G (渐变)
        max(0, 204 - int(i / n * 40))      # B (渐变)
    ),
    'head': (0, 255, 204)  # 蛇头固定色
}

# 彩虹皮肤 (HSL模式)
'rainbow': {
    'color_func': lambda i, n, frame: (
        int((i / n * 360 + frame * 3) % 360),  # 色相随帧变化
        100,  # 饱和度
        60    # 亮度
    ),
    'hsl': True  # 需要转换为 RGB
}
```

---

### 观察点 6: 粒子与特效系统

**代码位置**: `effects.py` + `game.py:484-499`

```python
# 触发震动 (game.py:484-485)
def _shake(self, amount=10):
    self.shake_amount = amount

# 生成粒子 (game.py:491-495)
def _spawn_particles(self, gx, gy, color, count=12):
    cx = gx * CELL + CELL // 2
    cy = gy * CELL + CELL // 2
    for _ in range(count):
        self.particles.append(Particle(cx, cy, color))
```

**粒子更新** (effects.py:41-53):
```python
def update(self):
    self.x += self.vx      # 移动
    self.y += self.vy
    self.vx *= 0.94        # 摩擦力
    self.vy *= 0.94
    self.life -= 0.03      # 衰减
    return self.life > 0.05
```

**震动效果** (game.py:740-746):
```python
def _get_shake_offset(self):
    if self.shake_amount > 0:
        return (
            int((random.random() - 0.5) * self.shake_amount),
            int((random.random() - 0.5) * self.shake_amount)
        )
    return (0, 0)
```

---

### 观察点 7: 音效与音乐系统

**代码位置**: `audio.py`

```python
# 音效生成 (audio.py:85-124)
def _generate_sounds(self):
    # 吃食物: 上升三音 (440Hz → 550Hz → 660Hz)
    eat_wave = []
    for freq in [440, 550, 660]:
        eat_wave.extend(self._generate_wave(freq, 0.08, 'sine', 0.25))
    self.sounds['eat'] = self._create_sound(eat_wave)
    
    # 死亡: 下降锯齿波
    death_wave = []
    for i in range(20):
        freq = max(100, 400 - i * 15)
        death_wave.extend(self._generate_wave(freq, 0.05, 'sawtooth', 0.2 - i*0.008))
```

**背景音乐** (audio.py:217-260):
```python
def generate_music_loop(self, style_name):
    # 生成和声层 (低八度)
    harmony_wave = []
    for note_freq in notes:
        harmony_note = note_freq / 2  # 低八度
        harmony_wave.extend(self._generate_note(...))
    
    # 生成旋律层
    melody_wave = []
    for note_freq in notes:
        melody_wave.extend(self._generate_note(...))
    
    # 混合和声 + 旋律
    combined = [h + m for h, m in zip(harmony_wave, melody_wave)]
```

---

### 观察点 8: UI组件系统

**代码位置**: `game.py:22-147`

```python
class Button:
    def handle_event(self, event, sound_gen):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
            if self.hovered and not was_hovered:
                sound_gen.play('hover')  # 悬停音效
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                sound_gen.play('click')  # 点击音效
                if self.callback:
                    self.callback()  # 执行回调
    
    def draw(self, surface):
        # 绘制按钮背景 + 边框 + 文字
        color = hover_color if self.hovered else base_color
        pygame.draw.rect(surface, bg_color, self.rect, border_radius=5)
        pygame.draw.rect(surface, color, self.rect, 2, border_radius=5)
```

---

## 调试操作建议

### 1. 观察菜单状态切换
- 在 `game.py:311` (_start_game)、`game.py:317` (_goto_settings) 等处添加 print
- 观察 `self.menu_state` 的变化

### 2. 观察蛇移动
- 在 `game.py:536` (self.snake.insert(0, ...)) 添加:
  ```python
  print(f"蛇移动: 新头=({new_hx}, {new_hy}), 长度={len(self.snake)}")
  ```

### 3. 观察帧率
- 在 `game.py:1093` (self.clock.tick) 后添加:
  ```python
  print(f"FPS: {self.clock.get_fps():.1f}")
  ```

### 4. 观察粒子系统
- 在 `effects.py:53` (return self.life > 0.05) 添加:
  ```python
  if self.life <= 0.05:
      print(f"粒子消亡, 剩余: {len([p for p in game.particles if p.life > 0.05])}")
  ```

---

## 文件对应关系速查

| 功能 | 文件 | 关键类/函数 |
|-----|------|-----------|
| 程序入口 | snake_ultimate.py | main() |
| 游戏主类 | game.py | SnakeGame |
| 菜单按钮 | game.py | Button |
| 音量滑块 | game.py | Slider |
| 配置常量 | config.py | DIFFICULTIES, CELL, FPS... |
| 皮肤定义 | skins.py | SKINS, hsl_to_rgb() |
| 音效音乐 | audio.py | SoundGenerator, BackgroundMusic |
| 粒子特效 | effects.py | Particle, Trail |
| 字体管理 | font_manager.py | load_font(), init_game_fonts() |
