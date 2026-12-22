*This project has been created as part of the 42 curriculum by yousenna, aessabri.*
 
# 🕹️ Pac-Man
<img src="assets/menu_Screenshoot.png"></img>
A single-player maze game built with **Python** and **pygame-ce**. Race the clock, dodge four ghosts and compete for a spot in the local top ten.
 
## 📋 Table of Contents
 
- [Description](#section-description)
- [Instructions](#section-instructions)
- [Controls](#section-controls)
- [Linux Distribution](#section-linux-distribution)
- [Configuration](#section-configuration)
- [Highscore](#section-highscore)
- [Maze Generation](#section-maze-generation)
- [Implementation](#section-implementation)
- [Graphical Interface and Assets](#section-gui-assets)
- [General Software Architecture](#section-general-software-architecture)
- [Project Management](#section-project-management)
- [Resources](#section-resources)
- [Authors](#section-authors)
 
<a id="section-description"></a>
 
## 📖 Description
 
Collect every dot before time runs out. Each ghost follows a different strategy. When you get cornered, grab a **Super Pac-Gum** to chase the ghosts for seven seconds.
 
We built Pac-Man at 1337 as part of the 42 curriculum. We wrote the game engine in Python, built the interface with pygame-ce and used another team's **A-Maze-ing** package to generate the mazes. The Linux release runs without a separate Python installation.
 
| Contributor                | Responsibility                                                                |
| -------------------------- | ----------------------------------------------------------------------------- |
| Youssef Ennajar (yousenna) | Graphical interface, menus, animations, input, score entry and Linux packaging |
| Ayoub Essabri (aessabri)   | Game engine, configuration, maze integration, ghost behavior and collision rules |
 
<a id="section-instructions"></a>
 
## 📦 Instructions
 
### Run from source
 
You need **Python 3.13 or later**, [uv](https://docs.astral.sh/uv/) and a graphical desktop.
 
Before you run `uv sync`, make sure the assigned wheel, `mazegenerator-2.1.0-py3-none-any.whl`, is in the project root. If its name differs, update the path under `[tool.uv.sources]` in [pyproject.toml](./pyproject.toml).
 
```bash
git clone https://github.com/youssenna/pac_man.git
cd pac_man
uv sync
uv run python pacman.py config.json
```
 
The last command starts the game with the settings in `config.json`. You can run the source directly without compiling it.
 
To play with the built-in settings, run:
 
```bash
uv run python pacman.py
```
 
You can ignore the warning about the missing filename in this case.
 
To start the debugger with the sample settings, run:
 
```bash
uv run python -m pdb pacman.py config.json
```
 
### Play the Linux release
 
Extract the ZIP from [this link](https://youssenna.itch.io/pac-man) into a folder you can write to. Keep `pacman` and `_internal/` together. you can simply double click to the `pacman` file or you can open a terminal beside the executable and run:
 
```bash
./pacman
```
 
If you see "Permission denied", run `chmod +x pacman` and try again. To use your own settings, run:
 
```bash
./pacman path/to/config.json
``` 
<a id="section-controls"></a>
 
## 🎮 Controls
 
Click **Start Game** to begin. Collect both ordinary and Super Pac-Gums to clear each level. Running out of time or lives ends the game.
 
| Input                          | Action                                                              |
| ------------------------------ | ------------------------------------------------------------------- |
| Arrow keys or `W`, `A`, `S`, `D` | Move through the maze                                             |
| `P`                            | Pause or resume                                                     |
| `M`                            | Return to the main menu                                             |
| `Esc`                          | Quit                                                                |
| `N` in Instructions            | Show the next page                                                  |
| `G` / `T` / `N` during play    | `G` adds a life, `T` adds 30 seconds and `N` skips to the next level |
| `Backspace` / `Enter`          | Edit or submit a player name                                        |
 
<a id="section-linux-distribution"></a>
 
## 🐧 Linux Distribution
 
Run this command from the project root on Linux. Keep the spelling of `instractions.txt` exactly as shown so the game can find it.
 
```bash
uv run pyinstaller --name pacman \
  --add-data "assets:assets" \
  --add-data "instractions.txt:." \
  pacman.py
```
 
Test the build with:
 
```bash
./dist/pacman/pacman
```
 
PyInstaller also creates `pacman.spec` in the project root. To rebuild from that file, run:
 
```bash
uv run pyinstaller pacman.spec
```

 
<a id="section-configuration"></a>
 
## ⚙️ Configuration
 
The sample [config.json](./config.json) overrides several defaults in the table below. Use a JSON object for your settings. The loader treats everything after `#` on a line as a comment, even inside a string. If the file is unreadable, contains invalid JSON or has a different top-level type, the game uses its built-in settings.
 
| Key                       | Built-in default     | Meaning                                                      |
| ------------------------- | -------------------- | ------------------------------------------------------------ |
| `highscore_filename`      | `"highscores.json"`  | Local score file                                             |
| `lives`                   | `3`                  | Starting lives                                               |
| `pacgum`                  | `42`                 | Maximum ordinary dots per level, limited by available cells  |
| `points_per_pacgum`       | `10`                 | Points for an ordinary dot                                   |
| `points_per_super_pacgum` | `50`                 | Points for a corner power-up                                 |
| `points_per_ghost`        | `200`                | Points for eating a frightened ghost                         |
| `seed`                    | `42`                 | First maze seed when the first level omits its own seed      |
| `levels`                  | 10 entries           | Ordered list of level objects                                |
 
By default, a maze is **21 cells wide and 21 cells high**, with a **90-second** time limit. Set `width`, `height` and `level_max_time` to change these values. A level's own seed takes priority. Without one, the first level uses the global seed and later levels get random seeds from 1 to 9999. Use positive integers for dimensions, time limits, lives, dot counts and points.
 
For example, save this as `practice.json`:
 
```json
{
  "lives": 5,
  "levels": [
    {"width": 15, "height": 15, "seed": 33, "level_max_time": 120}
  ]
}
```
 
Then run:
 
```bash
uv run python pacman.py practice.json
```
 
You start with five lives and have two minutes to clear the first maze. The loader adds nine levels with default settings because it always creates at least ten levels. It keeps any extra levels you define. In the sample `config.json`, the first maze uses seed 33 and the dot limit of 200,000 fills every available cell.
 
<a id="section-highscore"></a>
 
## 🏆 Highscore
 
Enter a name of 3 to 10 characters using letters, numbers or spaces, then press `Enter`. The game saves one score per name in a local JSON file, for example:
 
```json
{"Youssef": 1250, "Ayoub": 980}
```
 
Reusing a name replaces the previous score, even if the new score is lower. The leaderboard shows the ten highest saved scores in descending order.
 
We chose JSON because players can read and back up their scores offline without a database. The GUI checks saved scores with **Pydantic** and starts with an empty leaderboard if the data is missing or invalid. By default, the game saves scores in the project root when running from source and in `_internal/` in the Linux release. Keep the folder writable and back up your scores before updating.
 
<a id="section-maze-generation"></a>
 
## 🔧 Maze Generation
 
[backend/maze.py](./backend/maze.py) adapts the assigned A-Maze-ing package. For each level, `Maze` creates `MazeGenerator(size=(width, height), seed=seed)` and reads its maze grid. The wrapper passes `size` and `seed` only, leaving other generator options to the installed wheel.
 
Each cell stores wall flags. North, east, south and west use bits 1, 2, 4 and 8:
 
```python
NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8
 
# Example: the east passage is open when bit 2 is not set
if cell & EAST == 0:
    ...  # the player or a ghost can move east
```
 
Both movement and pathfinding use this rule.
 
The game uses **breadth-first search** to find cells the player can reach. It reserves the starting positions and four corners, then randomly selects distinct cells for ordinary dots. The seed determines the maze walls. Dot placement can still vary between games.
 
<a id="section-implementation"></a>
 
## 🛠️ Implementation
 
The pygame-ce loop aims for **60 frames per second**. It sends the time between frames to the engine, which processes up to 0.05 seconds per update while the game is running. The engine tracks characters by cell and calculates positions between cells so the GUI can draw smooth movement.
 
### Ghost behavior
 
| Ghost  | Strategy                                                        |
| ------ | --------------------------------------------------------------- |
| Blinky | Heads straight for the player                                   |
| Pinky  | Targets a cell ahead of the player                              |
| Inky   | Picks a random open direction                                   |
| Clyde  | Alternates between chasing the player and retreating to his corner |
 
The pathfinder uses breadth-first search to find shortest routes. Frightened ghosts flee, and eaten ghosts return to their starting positions.
 
### Game states
 
The engine distinguishes `playing`, `paused`, `level_complete`, `victory` and `game_over`. After a level is cleared, the next level gets a new maze, timer and ghost controller.
 
<a id="section-gui-assets"></a>
 
## 🎨 Graphical Interface and Assets
 
The window title is `Pac-Man yousenna && aessabri`.
 
### Visual design
 
- **Menus:** a custom background with one animated button per action: START GAME, HIGH SCORES, INSTRUCTIONS, EXIT, PAUSE, RESUME and BACK.
- **Gameplay:** a red background behind the maze.
- **Maze rendering:** we kept the maze simple. The walls are cyan lines drawn directly with pygame on a dark navy background, and the closed (enclosed) cells are filled in blue over the red background.
- **Characters:** glossy 3D / cartoon-style sprites (not pixel art), generated by claude, with transparent backgrounds, all at **65 × 65 px**.
 
### Sprite pack layout
 
```text
assets/
├── pacman/
│   └── <direction>/frame_01 ... frame_04
├── ghosts/
│   └── <color>/<direction>/frame_01 ... frame_03
├── frightened_ghost/
│   └── <direction>/
└── pellets/
    ├── normal_pellet.png
    └── power_pellet.png
```
 
| Sprite             | Description                                              |
| ------------------ | -------------------------------------------------------- |
| Pac-Man            | Yellow, 4 animation frames per direction                 |
| Ghosts             | Green, pink, red and orange, 3 frames per direction      |
| Frightened ghost   | Blue, one folder per direction                           |
| Normal pellet      | Ordinary dot                                             |
| Power pellet       | Super Pac-Gum, drawn as an 8-point star (red, pink or yellow) |
| Bonus items        | Animated food and fruit pictures with transparent frames |
 
### Animated UI pack
 
The interface assets are exported as numbered frames (`frame_000.png`, `frame_001.png`, ...) with **identical frame sizes** so they load cleanly in pygame:
 

<a id="section-general-software-architecture"></a>
 
## 🧩 General Software Architecture
 
[pacman.py](./pacman.py) loads the configuration, creates a `GameEngine`, and passes it to `PacmanGui`. During play, the GUI sends input and elapsed time to the engine, then reads the resulting positions, score and state to draw the next frame.
 
```text
pacman.py
├── backend/
│   ├── parsing.py     # LoadConfig, ConfigLoader, Config, LevelConfig
│   ├── engine.py      # GameEngine
│   ├── level.py       # Level
│   ├── ghost_ai.py    # GhostAI, PathFinder
│   └── maze.py        # Maze (A-Maze-ing wrapper)
└── gui/
    ├── game_loop.py   # PacmanGui, Tools
    ├── game_menu.py   # GameMenu
    ├── bottons.py     # StartGame
    └── game_logic.py  # Game, GameData
```
 
| Module                                                                   | Classes and relationships                                                          |
| ------------------------------------------------------------------------ | ---------------------------------------------------------------------------------- |
| [backend/parsing.py](./backend/parsing.py)                               | `LoadConfig` reads the file. `ConfigLoader` builds `Config` and its `LevelConfig` entries. |
| [backend/engine.py](./backend/engine.py)                                 | `GameEngine` coordinates the player, current level, ghost decisions and collisions. |
| [backend/level.py](./backend/level.py)                                   | `Level` groups the maze, ghosts, collectibles and timer for one round.             |
| [backend/ghost_ai.py](./backend/ghost_ai.py)                             | `GhostAI` uses the maze and the backend `PathFinder` to choose moves.              |
| [gui/game_loop.py](./gui/game_loop.py)                                   | `PacmanGui` owns the window and event loop. `Tools` prepares menu animations and actions. |
| [gui/game_menu.py](./gui/game_menu.py) and [gui/bottons.py](./gui/bottons.py) | `GameMenu` dispatches button actions. `StartGame` connects the engine to the gameplay screen. |
| [gui/game_logic.py](./gui/game_logic.py)                                 | `Game` draws the maze, sprites and overlays, handles input and saves scores. `GameData` validates score records. |
 
<a id="section-project-management"></a>


# Pac-Man Project Management

We split Pac-Man into two parts: the game engine and the interface. That let each of us work on a separate part of the game, then bring them together through the engine's input methods and game state.

## Who worked on what

| Contributor | Responsibilities |
| --- | --- |
| Youssef Ennajar (`yousenna`) | Interface, menus, animations, keyboard input, score entry and Linux packaging |
| Ayoub Essabri (`aessabri`) | Game engine, configuration, maze integration, ghost behavior and collision rules |

## How the work came together

- **Game engine:** Load the settings, generate levels with the assigned A-Maze-ing package, and handle movement, scoring and collisions.
- **Interface:** Build the menus and game screens, draw the maze and characters, and handle player input and score entry.
- **Integration:** The interface passes input and elapsed time to the engine. It then uses the engine's state to update the screen. For example, pausing should freeze the countdown, and a hit should update the number of lives shown on screen.
- **Linux release:** Bundle the game and its assets with PyInstaller, include a player guide, and keep the executable and its supporting files in the same archive.


 
<a id="section-resources"></a>
 
## 📚 Resources
 
- [Python JSON documentation](https://docs.python.org/3/library/json.html) covers configuration and score serialization.
- [pygame-ce documentation](https://pyga.me/docs/) covers surfaces, events, timing and display updates.
- [uv project guide](https://docs.astral.sh/uv/guides/projects/) explains dependency management and execution.
- [PyInstaller runtime information](https://pyinstaller.org/en/stable/runtime-information.html) explains how bundled applications locate resources.
 
### AI assistance
 
Ai used in this project for learning and explain unknowing concept, and it help in the generation of readme file and doc strings, also used to generate the visual assets, and we check and correct what it did.
 

<a id="section-authors"></a>
 
## 👨‍💻 Authors
 
<table align="center">
  <tr>
    <td align="center">
      <a href="https://github.com/youssenna">
        <img src="https://github.com/youssenna.png" width="100" alt="yousenna"/>
        <br />
        <sub><b>Youssef Ennajar</b> · yousenna</sub>
      </a>
      <br />
      <a href="https://github.com/youssenna" title="GitHub">
        <img src="https://img.shields.io/badge/GitHub-100000?style=flat&logo=github&logoColor=white" alt="GitHub" />
      </a>
      <a href="https://www.linkedin.com/in/youssef-ennajar-yousenna/" title="LinkedIn">
        <img src="https://img.shields.io/badge/LinkedIn-0077B5?style=flat&logo=linkedin&logoColor=white" alt="LinkedIn" />
      </a>
    </td>
    <td align="center">
      <!-- Game engine &amp; maze integration<br /><br /> -->
      <a href="https://github.com/AyoubEs0">
        <img src="https://avatars.githubusercontent.com/u/251774294?v=4" width="100" alt="Ayoub's commit" />
        <br />
        <sub><b>Ayoub Essabri</b> . aessabri</sub><br />
      </a>
    </td>
  </tr>
</table>
 