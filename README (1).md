# 🧩 Maze Runner 3D

A first-person 3D maze game built with **Python** and **Panda3D**.

Navigate through a procedurally-lit labyrinth and reach the glowing exit before the timer runs out!

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)
![Panda3D](https://img.shields.io/badge/Panda3D-1.10%2B-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 🎮 Gameplay

- **Objective:** Find and reach the glowing green exit marker in the maze
- **Time Limit:** 2 minutes (120 seconds)
- **Challenge:** The maze has multiple dead ends and branching paths — find the correct route!

---

## 🕹️ Controls

| Key | Action |
|-----|--------|
| `W` | Move Forward |
| `S` | Move Backward |
| `A` | Strafe Left |
| `D` | Strafe Right |
| `Mouse` | Look Around |
| `R` | Restart Game |
| `ENTER` | Start Game |
| `ESC` | Quit |

---

## ✨ Features

- **First-person 3D perspective** with smooth mouse-look camera
- **15×15 handcrafted maze** with walls, paths, and a hidden exit
- **Collision detection** using Panda3D's `CollisionTraverser` + `CollisionHandlerPusher`
- **Dynamic HUD** — live countdown timer + distance-to-goal indicator
- **Atmospheric fog** for depth and immersion
- **Ambient + directional lighting** for visual polish
- **Win/Lose conditions** with on-screen messages
- **Instant restart** without relaunching

---

## 🚀 Installation & Running

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/maze-runner-3d.git
cd maze-runner-3d
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the game
```bash
python main.py
```

> **Note:** Panda3D requires a display. On headless servers use a virtual display (Xvfb).

---

## 🗂️ Project Structure

```
maze-runner-3d/
├── main.py           # Core game logic
├── requirements.txt  # Python dependencies
└── README.md         # This file
```

---

## 🧠 Technical Details

### Maze Representation
The maze is stored as a 2D Python list where `1` = wall and `0` = open path. The maze layout is defined at the top of `main.py` and can be easily customized.

### Collision System
Uses Panda3D's built-in collision framework:
- Player has a `CollisionSphere` attached
- Each wall cell has a `CollisionBox` in the scene graph
- `CollisionHandlerPusher` prevents the player from walking through walls

### Camera & Movement
- Camera is parented to the player node
- Mouse delta (from window center) drives yaw/pitch
- Movement direction is computed from current yaw angle using `math.sin/cos`

---

## 🛠️ Built With

- [Python 3.8+](https://www.python.org/)
- [Panda3D 1.10](https://www.panda3d.org/) — open-source 3D game engine

---

## 📄 License

MIT License — feel free to use, modify, and distribute.

---

## 👤 Author

**Usman Sandhu**  
Computer Science Student | Python & AI/ML Developer  
📍 Pakistan
