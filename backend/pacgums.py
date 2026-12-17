from .parsing import Config
from .characters import Player, Ghost
from .maze import Maze
import random


class Pacgums:
    """Manage pacgums placement and collection."""

    def place_super_pacgums(self,
                            width: int, height: int) -> set[tuple[int, int]]:
        """Place super pacgums in the four corners of the maze."""
        return {
            (0, 0),
            (0, height - 1),
            (width - 1, 0),
            (width - 1, height - 1)
        }

    def get_reserved_cells(self,
                           player: Player,
                           ghosts: list[Ghost],
                           width: int,
                           height: int,
                           ) -> set[tuple[int, int]]:
        """Get cells reserved for the player, ghosts, and super pacgums."""
        reserved = {(player.x, player.y)}
        reserved.update((ghost.x, ghost.y) for ghost in ghosts)
        reserved.update(self.place_super_pacgums(width, height))
        return reserved

    def place_pacgums(self,
                      reserved: set[tuple[int, int]],
                      config: Config,
                      maze: Maze,
                      player: Player,
                      ) -> set[tuple[int, int]]:
        """Place normal pacgums in available reachable cells."""
        reachable = maze.get_reachable_cells((player.x, player.y))
        available = reachable - reserved
        count = min(config.pacgum, len(available))
        return set(random.sample(list(available), count))

    def check_pacgum(self,
                     position: tuple[int, int],
                     pacgums: set[tuple[int, int]],
                     super_pacgums: set[tuple[int, int]]) -> int:
        """Check whether a cell contains a pacgum."""
        if position in super_pacgums:
            return 2
        elif position in pacgums:
            return 1
        else:
            return 0

    def eat_pacgum(self,
                   player: Player,
                   position: tuple[int, int],
                   pacgums_type: int,
                   pacgums: set[tuple[int, int]],
                   super_pacgums: set[tuple[int, int]],
                   config: Config) -> None:
        """Collect a pacgum and update the player's score."""
        if pacgums_type == 2:
            player.score += config.points_per_super_pacgum
            super_pacgums.remove(position)
        elif pacgums_type == 1:
            player.score += config.points_per_pacgum
            pacgums.remove(position)
        else:
            return

    def scare_ghosts(self, ghosts: list[Ghost]) -> None:
        """Change all ghosts that are not eaten to the scared state."""
        for ghost in ghosts:
            if ghost.state != "eaten":
                ghost.state = "scared"
