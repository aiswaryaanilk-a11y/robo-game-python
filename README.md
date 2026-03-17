# STEEL HEARTS: Last Child Standing
### A Post-Apocalyptic Puzzle Adventure Game

---

## 📖 Story

Year 2087. The machines rose. Humanity fell.

You play as a child survivor guided by ARIA — a robot who chose conscience over conquest. Together you must cross four devastated zones, solve puzzles, fight robot enemies, and uncover the shocking truth behind the robot uprising: it was orchestrated by **an alien cow**.

---

## 🎮 Controls

| Key | Action |
|-----|--------|
| ← → / A D | Move left / right |
| SPACE / W / ↑ | Jump |
| Z / J | Attack |
| E / X | Interact with terminals |
| ESC | Quit (during play) |
| R | Restart puzzle (Tic Tac Toe / Connect Four) |

---

## 🗺️ Levels

### Level 1 — The Slum
- Broken city ruins, flickering neon
- **Puzzle 1:** Math Equation Lock (number keys to type answer)
- **Puzzle 2:** Tic Tac Toe vs AI (minimax algorithm)
- Enemies: Patrol and Charger robots

### Level 2 — The Desert
- Scorching wasteland of rusted metal
- **Puzzle 1:** Pattern Recognition (what comes next?)
- **Puzzle 2:** Missing Component Detection (spot the missing item)
- Enemies: Charger and Tank robots

### Level 3 — The Beach
- Coastal ruins with shipwrecks
- **Puzzle 1:** Power Grid Connection (drag wires between nodes)
- **Puzzle 2:** Connect Four vs AI (minimax algorithm)
- Enemies: Shooter and Patrol robots
- Event: Radio tower activation and survivor signal

### Level 4 — The Battlefield
- War-torn original battleground
- **Boss: BOVINUS-9000** — 3-phase robot boss fight
  - Phase 1: Ground slams and shockwaves
  - Phase 2: Eye lasers and triple projectiles
  - Phase 3: Rage mode + COW REVEALED as controller
  - Puzzle Phase: Override the firewall mid-fight
- Final cutscene: alien cow abduction + survivor reunion

---

## 🧩 All 6 Puzzle Types

1. **Math Equation** — Solve arithmetic, type the answer
2. **Tic Tac Toe** — Beat a minimax AI (perfect play, try to draw!)
3. **Connect Four** — Beat a minimax AI (depth-4 lookahead)
4. **Pattern Recognition** — Identify the next item in a visual sequence
5. **Missing Object** — Find what component is absent from a schematic
6. **Power Connection** — Wire nodes together to restore the power grid

---

## 🚀 How to Run

### 1. Install Python 3.8+
Download from https://python.org if needed.

### 2. Install dependencies
```bash
pip install pygame numpy
```

### 3. Run the game
```bash
cd robot_apocalypse
python main.py
```

---

## 📁 Project Structure

```
robot_apocalypse/
├── main.py                    # Entry point + game loop
├── requirements.txt
├── engine/
│   ├── renderer.py            # Camera, drawing utilities
│   ├── physics.py             # Gravity, collision resolution
│   └── input_handler.py       # Keyboard/mouse handling
├── game/
│   ├── player.py              # Player movement, combat, animation
│   ├── robot_companion.py     # ARIA — follow AI, hint bubbles
│   ├── enemy.py               # 4 enemy types with rule-based AI
│   └── boss.py                # BOVINUS-9000 multi-phase boss
├── systems/
│   ├── puzzle_engine.py       # All 6 puzzle implementations
│   ├── story_engine.py        # Narrative flags and story state
│   ├── dialogue_system.py     # Typewriter text, dialogue boxes
│   ├── cutscene_manager.py    # Cutscenes with fades + title cards
│   ├── level_manager.py       # Level orchestration + HUD
│   └── ai_system.py           # Rule-based AI + minimax helpers
└── levels/
    ├── base_level.py          # Shared level functionality
    ├── slum.py                # Level 1: The Slum
    ├── desert.py              # Level 2: The Desert
    ├── beach.py               # Level 3: The Beach
    └── battlefield.py         # Level 4: The Battlefield (Boss)
```

---

## 🤖 AI Design

### Enemy AI (Rule-Based)
- **Patrol**: Walks set range, chases on player detection
- **Charger**: Builds up and sprints at player
- **Shooter**: Maintains distance, fires aimed projectiles
- **Tank**: Slow, heavy, high damage, long detection range

### Boss AI (Multi-Phase State Machine)
- Phase 1 → 2 at 67% HP, Phase 2 → 3 at 33% HP
- Each phase introduces new attack patterns
- Puzzle phase locks the boss briefly at 17% HP
- Full reveal of cow controller at Phase 3

### Puzzle AI (Minimax)
- Tic Tac Toe: Perfect minimax with alpha-beta pruning
- Connect Four: Depth-4 minimax with heuristic scoring

### Companion AI (ARIA)
- Context-sensitive hint system
- Auto-comments on player health, nearby enemies, puzzle state
- Idle dialogue triggers at timed intervals

---

## 🎨 Visual Style

All graphics are rendered with primitive shapes (rectangles, circles, lines, polygons) — no external image assets required. The game runs fully offline.

Visual elements include:
- Parallax scrolling backgrounds
- Animated characters with limb movement
- Particle systems (jump dust, attack sparks, fire, smoke)
- Screen shake on boss hits
- Heat shimmer in desert
- Ocean wave animation at beach
- Fire and smoke on battlefield
- Typing dialogue with cursor effect
- Fade in/out cutscene transitions

---

## 📝 Notes

- Press **ESC** during a puzzle to close it
- Press **R** during Tic Tac Toe or Connect Four to restart the game
- Health packs (green + boxes) are scattered throughout each level
- ARIA's speech bubbles appear automatically — no action needed
- The game autosaves nothing; complete it in one run (≈20-30 min)

---

*"I calculate a 73% chance of survival. Improving."* — ARIA
