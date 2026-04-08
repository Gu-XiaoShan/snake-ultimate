# 🐍 Snake Game Collection

A collection of classic Snake games implemented in different versions - from simple HTML to ultimate features.

## 📁 Project Structure

```
/workspace
├── snake1.1.html              # Basic version with cyberpunk style
├── snake2.0-ultimate.html     # Ultimate version with advanced features
├── snake_game_clean.html      # Clean, minimal implementation
└── snake_python/              # Python implementation
    ├── snake_ultimate.py      # Python snake game
    ├── requirements.txt       # Python dependencies
    └── README.md              # Python version documentation
```

## 🎮 Versions

### 1. Snake 1.1 (`snake1.1.html`)
- **Style**: Cyberpunk theme
- **Features**:
  - Classic snake gameplay
  - Score tracking (current & best)
  - Length counter
  - Level system
  - Responsive controls
  - Mobile-friendly with D-pad support

### 2. Snake 2.0 Ultimate (`snake2.0-ultimate.html`)
- **Style**: Enhanced cyberpunk with neon effects
- **Advanced Features**:
  - Multiple visual themes
  - Power-ups and special items
  - Advanced scoring system
  - Particle effects
  - Sound effects
  - Customizable settings
  - Enhanced UI with toolbar controls

### 3. Snake Game Clean (`snake_game_clean.html`)
- **Style**: Minimalist design
- **Features**:
  - Simple, clean code structure
  - Easy to understand and modify
  - Perfect for learning
  - No external dependencies

### 4. Python Version (`snake_python/`)
- Implementation using Python
- See `snake_python/README.md` for details

## 🚀 Quick Start

### HTML Versions
Simply open any `.html` file in your web browser:

```bash
# Using a local server (recommended)
python -m http.server 8000

# Then visit: http://localhost:8000/snake1.1.html
```

Or just double-click the HTML file to open it directly in your browser.

### Python Version
```bash
cd snake_python
pip install -r requirements.txt
python snake_ultimate.py
```

## 🎯 Controls

### Keyboard
- **Arrow Keys** or **WASD**: Move the snake
- **Space**: Pause/Resume
- **Enter**: Start game

### Mobile
- Use the on-screen D-pad for directional control

## 🏆 Features Comparison

| Feature | 1.1 | 2.0 Ultimate | Clean | Python |
|---------|-----|--------------|-------|--------|
| Classic Gameplay | ✅ | ✅ | ✅ | ✅ |
| Score Tracking | ✅ | ✅ | ✅ | ✅ |
| Themes | 1 | Multiple | None | 1 |
| Power-ups | ❌ | ✅ | ❌ | ❌ |
| Sound Effects | ❌ | ✅ | ❌ | ❌ |
| Mobile Support | ✅ | ✅ | ✅ | ❌ |
| Particle Effects | ❌ | ✅ | ❌ | ❌ |
| Settings Panel | ❌ | ✅ | ❌ | ❌ |

## 💡 Tips

1. **Start Slow**: Begin at lower levels to get familiar with controls
2. **Plan Ahead**: Think about your next moves to avoid trapping yourself
3. **Use Edges**: The edges can be your friend for quick turns
4. **Power-ups**: In Ultimate version, collect power-ups for bonus points

## 🛠️ Customization

Each HTML version is self-contained with embedded CSS and JavaScript. You can easily customize:
- Colors and themes
- Game speed
- Grid size
- Snake appearance

## 📄 License

Free to use and modify for personal and educational purposes.

## 🙏 Acknowledgments

Classic Snake game reimagined with modern web technologies.

---

**Enjoy the game! 🎮🐍**
