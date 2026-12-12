# Cozy Snake

## 1. Project Overview

### Game Title
**Cozy Snake**

### Team Members
* **[Iga]** - Lobby UI, Procedural Music Player & Main Entry Point (`main.py`)
* **[Iga]** - Core Gameplay Loop, Obstacle Generation & Leaderboard Persistence (`game.py`)
* **[Fariba]** - Visual Design, Pastel Color Palette & Custom Graphics (`design.py`)
* **[Agnieszka]** - Snake Movement Mechanics & Collision Logic (`snake.py`)
* **[Agnieszka]** - Toggleable Moving Ghost Obstacle (`ghost.py`), Lobby Integration & Project Documentation
* **[Agnieszka]** – Project Documentation (`README.md`)
* **[Faraz]** - Snake Shop, Cosmetics & Strawberry Wallet (`shop.py`), Lobby Shop Integration & Wrap-Around Board Edges
### Project Goals
* Create a calming, pastel-themed reinterpretation of the classic arcade game *Snake* in Python and Pygame.
* Deliver a complete player experience featuring an interactive lobby, three difficulty levels, procedural background music, persistent high scores, and customizable gameplay modifiers.
* Practice modular software design and collaborative version control using Git and GitHub.

### Brief Game Description
**Cozy Snake** is a 2D arcade game set in a peaceful pastel garden. Players guide a growing snake to collect strawberries while avoiding garden borders, static stone obstacles, and an optional roaming Pac-Man-style ghost. The game includes three difficulty modes (**Easy**, **Medium**, and **Hard**), a real-time synthesized lo-fi piano and kalimba soundtrack, and a persistent **Top 5 Scores** leaderboard.

---

## 2. Technical Documentation

### Programming Language Used
* **Python 3** (utilizing type annotations via `typing` and enumerations via `enum`)

### Libraries and Tools Used
* **Pygame (`pygame`)** – Window management, 2D shape and sprite rendering, keyboard/mouse event handling, frame-rate timing, and audio playback (`pygame.mixer`).
* **Python Standard Library:**
  * `json` & `os` – Reading and saving the persistent Top 5 leaderboard (`high_scores.json`).
  * `math`, `wave`, `array`, `io`, & `threading` – Procedural synthesis of a stereo lo-fi WAV music loop on a background thread without external audio files.
  * `random` – Procedural placement of strawberries, garden stones, lobby fireflies, and ghost movement directions.
  * `enum` & `typing` – Directional state representation and type hints.
* **Development & Version Control Tools:** Git, GitHub, Visual Studio Code.

### Major Classes, Functions, and Modules

* **`main.py` (Lobby, Audio & Application Entry Point)**
  * `Firefly` (Class): Renders floating, softly pulsing ambient light particles in the lobby background.
  * `CosyMusicPlayer` (Class): Procedurally synthesizes an 8-bar F-major lo-fi track with stereo ping-pong echo and loops it seamlessly via `pygame.mixer`.
  * `run_lobby(screen, clock, music_player)`: Manages the interactive start screen, difficulty selection (`DIFFICULTIES`), music toggle (`M`), ghost obstacle toggle (`G`), and Top 5 leaderboard display.
  * `draw_music_button()`, `draw_ghost_button()`, `draw_leaderboard()`: Modular UI rendering functions.
* **`game.py` (Core Gameplay Loop & Score Persistence)**
  * `run_game(screen, clock, difficulty)`: Controls the main gameplay loop, keyboard input, movement updates, collision detection, HUD rendering, and Game Over overlay.
  * `generate_obstacles(difficulty, snake, cols, rows)`: Procedurally generates spaced garden stone clusters for *Medium* and *Hard* modes while keeping a safe corridor around the snake's spawn point.
  * `spawn_food(snake, obstacles, cols, rows, ghost)`: Places strawberries exclusively on empty grid cells.
  * `load_high_scores()` & `save_high_score(score, mode)`: Manages persistent JSON storage for the top 5 scores.
* **`design.py` (Visual Theme & Custom Rendering)**
  * Defines the pastel color palette (`BG_COLOR`, `SNAKE_HEAD`, `FOOD_COLOR`, `OBSTACLE_COLOR`, etc.).
  * `draw_board_background()`, `draw_rounded_rect()`, `draw_cosy_snake_art()`, `draw_snake_segment()`, `draw_food()`, `draw_obstacle()`: Custom Pygame drawing functions for UI cards, animated lobby mascot, directional snake eyes, strawberries, and moss-flecked garden stones.
* **`snake.py` (Snake Entity & Movement Logic)**
  * `Direction` (Enum): Maps cardinal directions (`UP`, `DOWN`, `LEFT`, `RIGHT`) to `(dx, dy)` grid vectors.
  * `Snake` (Class): Encapsulates snake body coordinates, input buffering (`change_direction` using `next_direction`), grid movement (`move`), growth (`grow`), and self-collision checks (`check_self_collision`).
* **`ghost.py` (Dynamic Moving Obstacle)**
  * `Ghost` (Class): Implements an optional roaming pastel-periwinkle Pac-Man-style ghost obstacle that spawns at least 6 tiles away from the snake (`_find_safe_spawn`), moves at one-third of the snake's speed (`move_delay = 3`), detects collisions (`check_collision`), and renders with directional eyes (`draw`).

  * shop.py (In-Game Shop & Customization System)
    * SKINS, HATS & GARDENS: Defines purchasable snake skins, hats, and garden themes.
    * load_shop_data() & save_shop_data(): Manage persistent JSON storage for berries, owned items, and equipped cosmetics.
    * run_shop(): Handles the shop interface, item previews, purchases, and customization.
    * connect_to_game(): Integrates equipped cosmetics into gameplay and rewards players with strawberries.

### Installation and Execution Instructions

1. **Prerequisites:** Ensure **Python 3.8+** is installed on your computer.
2. **Clone the repository:**
   ```bash
   git clone [https://github.com/](https://github.com/)[your-username]/[your-repository-name].git
   cd [your-repository-name]
