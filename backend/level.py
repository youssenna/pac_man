from .characters import Player, Ghost, Blinky, Pinky, Inky, Clyde
from .maze import Maze
from .parsing import Config
from .pacgums import Pacgums
from .timer import Timer
from typing import Tuple, List


class Level:
    """Manage the maze, ghosts, pacgums, and timer for a level."""

    def __init__(
            self,
            config: Config,
            level_index: int,
            player: Player) -> None:
        """Initialize a level and its game objects."""
        self.config = config
        self.level_config = config.levels[level_index]
        self.player = player
        self.maze = Maze(self.level_config.width,
                         self.level_config.height,
                         self.level_config.seed)
        self.player.x, self.player.y = self.find_player_start()
        width = self.level_config.width
        height = self.level_config.height
        self.ghosts: List[Ghost] = [
            Blinky(0, 0, direction="W"),
            Pinky(width - 1, 0, direction="E"),
            Inky(0, height - 1, direction="N"),
            Clyde(width - 1, height - 1, direction="S")
        ]
        self.pacgums_manager = Pacgums()
        self.super_pacgums = self.pacgums_manager.place_super_pacgums(
            width, height)
        reserved = self.pacgums_manager.get_reserved_cells(
            self.player, self.ghosts, width, height)
        self.pacgums = self.pacgums_manager.place_pacgums(
            reserved, config, self.maze, self.player)
        self.timer = Timer(self.level_config.level_max_time)
        self.scared_timer = 7.0
        self.ghosts_scared = False

    def handle_pacgums(self) -> None:
        """Handle pacgums collected by the player."""
        position = (self.player.x, self.player.y)
        pacgum_type = self.pacgums_manager.check_pacgum(
            position, self.pacgums, self.super_pacgums)
        if pacgum_type == 0:
            return
        self.pacgums_manager.eat_pacgum(self.player, position, pacgum_type,
                                        self.pacgums, self.super_pacgums,
                                        self.config)
        if pacgum_type == 2:
            self.pacgums_manager.scare_ghosts(self.ghosts)
            self.ghosts_scared = True
            self.scared_timer = 7.0

    def update_scared_timer(self, dt: float) -> None:
        """Update the timer for the ghosts' scared state."""
        if not self.ghosts_scared:
            return
        self.scared_timer -= dt
        if self.scared_timer <= 0:
            self.scared_timer = 0.0
            self.ghosts_scared = False
            for ghost in self.ghosts:
                if ghost.state == "scared":
                    ghost.state = "chasing"

    def update(self, dt: float) -> None:
        """Update the level timers."""
        self.timer.update(dt)
        self.update_scared_timer(dt)

    def find_player_start(self) -> Tuple[int, int]:
        """Find a reachable starting position for the player."""
        width = self.level_config.width
        height = self.level_config.height
        center = (width // 2, height // 2)
        reachable = self.maze.get_reachable_cells((0, 0))
        if center in reachable:
            return center

        best = None
        best_distance = float("inf")
        for y in range(height):
            for x in range(width):
                if (x, y) in reachable:
                    distance = abs(x - center[0]) + abs(y - center[1])
                    if distance < best_distance:
                        best = (x, y)
                        best_distance = distance
        if best is None:
            raise ValueError("No reachable cell found in the maze")
        return best

    def reset_ghosts(self) -> None:
        """Reset all ghosts to their starting positions."""
        for ghost in self.ghosts:
            ghost.reset()
        self.ghosts_scared = False
        self.scared_timer = 7.0

    @property
    def completed(self) -> bool:
        """Check whether all pacgums have been collected."""
        return not self.pacgums and not self.super_pacgums

    @property
    def time_expired(self) -> bool:
        """Check whether the level timer has expired."""
        return self.timer.finished
