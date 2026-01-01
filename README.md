
<div align="center">

# 🏓 PONG: REMASTERED

**The classic arcade experience, evolved.**  
*Dynamic Physics • Particle Effects • Adaptive AI • Skin System*

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Pygame](https://img.shields.io/badge/Made%20With-Pygame-green?style=for-the-badge&logo=pygame&logoColor=white)](https://www.pygame.org/)
[![License](https://img.shields.io/badge/License-MIT-purple?style=for-the-badge)](LICENSE)

[View Demo](#gameplay-demo) • [Installation](#installation-%EF%B8%8F) • [Features](#features-) • [Architecture](#architecture-%EF%B8%8F)

</div>

## Gameplay Demo 📸

<div align="center">
  <img src="screenshots/menu.png" width="45%" alt="Main Menu">
  <img src="screenshots/gameplay_1.png" width="45%" alt="Gameplay">
</div>
<div align="center">
  <img src="screenshots/customize.png" width="45%" alt="Customization">
  <img src="screenshots/gameover.png" width="45%" alt="Game Over">
</div>

---

## Overview 🚀

Welcome to **Pong: Remastered**. This isn't just a clone; it's a modern re-imagining of the game that started it all. Built from the ground up to showcase clean software architecture and game design principles, this project features a robust **MatchState** system, **Adaptive AI** that scales with your skill, and a polished **UI/UX** with custom skins and visual effects.

Perfect for checking out how to structure a Pygame project or just burning a few minutes in a high-octane rally.

## Features ✨

### 🧠 Intelligent Adaptive AI
Forget boring, static CPU opponents. The **AI Opponent** uses a custom rubber-banding algorithm:
- **Mercy Logic**: Slows down if you're losing bad.
- **Predator Mode**: Ramps up prediction speed and reaction time if you start winning.
- **Humanized Error**: Simulates hesitation and calculation errors for a realistic feel.

### 🎨 Visual & Audio Polish
- **Particle System**: Explosive feedback on impact.
- **Dynamic Glow**: Paddles and balls emit light.
- **Skins**: Unlock "Classic", "Inferno", and "Glitch" aesthetics.
- **Sound Engine**: Spatial-aware audio cues (well, almost).

### ⚙️ Advanced Physics
- **Angle-Based Reflection**: Hitting the edge of the paddle creates sharp, dangerous angles.
- **Anti-Loop Logic**: Fuzzing algorithms prevent those infinite, boring horizontal rallies.
- **Speed Scaling**: The longer the rally, the faster the ball. Adrenaline guaranteed.

---

## Installation 🛠️

Get up and running in seconds. And yes, it works on Windows, Mac, and Linux.

```bash
# 1. Clone the repository
git clone https://github.com/Mbausam/Pong-Remastered
cd pong-pygame

# 2. Create a virtual environment (Optional but Recommended)
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch 🚀
python main.py
```

## Controls 🎮

| Action | Player 1 (W/S) | Player 2 (Arrows) |
|:-------|:---------------:|:-----------------:|
| **Up** | `W` | `⬆️` |
| **Down** | `S` | `⬇️` |
| **Pause** | `P` | `P` |
| **Mute** | `M` | `M` |

---

## Architecture 🏛️

For the code enthusiasts, this project demonstrates several patterns:

- **State Management**: Uses a centralized `MatchState` object to decouple logic from global variables.
- **ECS-Lite**: Separation of concerns between `GameRenderer` (Presentation), `AudioManager` (Sound), and Entity logic (`Paddle`, `Ball`).
- **Event-Driven UI**: Custom button handlers and menu loops.
- **Code Quality**: Type-hinting friendly, modular `helpers.py`, and clean main loop.

## Roadmap 🗺️

- [x] Match State Refactor
- [x] Adaptive AI
- [ ] Online Multiplayer (WebSockets)
- [ ] Power-ups (Shrink/Grow/Slow Motion)
- [ ] Replay System

---

<div align="center">

**Made with ❤️ by Samuel Mbau 01**

</div>
