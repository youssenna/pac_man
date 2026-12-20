# PAC-MAN | Linux player guide

This project was created as part of the 42 curriculum by **Youssef Ennajar** [yousenna] (GUI) and **Ayoub Essabri** [aessabri] (game logic).

## Quick start

1. Extract the entire ZIP into a writable folder in your home directory.
2. Keep `pacman` and `_internal/` together. If you move the game, move the whole folder.
3. Open a terminal in the folder containing the executable and run the following command.

```bash
./pacman
```

If you see **Permission denied**, run `chmod +x pacman` and try again. A **missing file name** warning means the game is using its default settings.

## How to play

Click **Start Game** and collect every dot before time runs out. Eat a large dot to frighten the ghosts. While they're frightened, you can eat them for extra points.

### Controls

- **Arrow keys or W, A, S, D** — Move.
- **P** — Pause or resume. You can also click **Pause** or **Resume**.
- **M** — Return to the main menu. You can also click **Menu**.
- **Esc** — Quit the game.

In **Instructions**, press **N** for the next page or **M** to return. After clicking **Exit**, press **Y** to quit or **N** to cancel.

### Practice shortcuts (cheats)

During play, use **G** for an extra life, **T** for 30 extra seconds or **N** to skip to the next level.

### High scores

When prompted, enter a name with 3 to 10 characters using letters, numbers or spaces. Press **Backspace** to correct a typo and **Enter** to submit. Select **High Scores** on the main menu to see the leaderboard.

By default, scores are saved in `_internal/highscores.json`. Keep the folder writable and back up the score file before replacing the game folder during an update.

## Custom settings (optional)

The default game has 10 levels and 3 starting lives. To start with 5 lives, create `config.json` beside `pacman` and save this example in it.

```json
{"lives": 5}
```

Use this command each time you want to play with your settings.

```bash
./pacman config.json
```

Run `./pacman` to use the defaults again.

### Ten-level example

Replace the contents of `config.json` with the example below to customize scoring and mazes. Each entry in `levels` defines one maze.

- `width` and `height` set the maze dimensions.
- `seed` controls the maze layout.
- `level_max_time` sets the time limit in seconds.

For a single level, keep only the first entry in `levels` and remove the comma after it.

```json
{
    "highscore_filename": "highscores.json",
    "lives": 3,
    "pacgum": 200000,
    "points_per_pacgum": 10,
    "points_per_super_pacgum": 50,
    "points_per_ghost": 200,
    "seed": 42,
    "levels": [
        { "width": 15, "height": 15, "seed": 33, "level_max_time": 90},
        { "width": 17, "height": 15, "seed": 12, "level_max_time": 100},
        { "width": 19, "height": 15, "seed": 330, "level_max_time": 100},
        { "width": 20, "height": 16, "seed": 12, "level_max_time": 120},
        { "width": 22, "height": 15, "seed": 330, "level_max_time": 130},
        { "width": 23, "height": 17, "seed": 12, "level_max_time": 150},
        { "width": 25, "height": 15, "seed": 330, "level_max_time": 180},
        { "width": 25, "height": 17, "seed": 12, "level_max_time": 200},
        { "width": 27, "height": 15, "seed": 330, "level_max_time": 220},
        { "width": 35, "height": 20, "seed": 0, "level_max_time": 250}
    ]
}
```