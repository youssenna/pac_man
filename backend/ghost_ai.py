from .maze import Maze
from .pathfinding import PathFinder
from .characters import Player, Ghost, Blinky, Pinky, Inky, Clyde
import random


class GhostAI:
    def __init__(self, maze: Maze, width: int, height: int):
        self.maze = maze
        self.width = width
        self.height = height
        self.path_finder = PathFinder(maze)

    def decide_blinky_move(self, blinky: Blinky, player: Player) -> str:
        start = (blinky.x, blinky.y)
        target = (player.x, player.y)
        path = self.path_finder.find_path(start, target)
        if not path:
            return ""
        return path[0]

    def decide_pinky_move(self,
                          pinky: Pinky, player: Player) -> str:
        directions = {
            "N": (0, -1),
            "E": (1, 0),
            "S": (0, 1),
            "W": (-1, 0)
        }
        start = (pinky.x, pinky.y)
        dx, dy = directions[player.direction]
        tx = player.x + (dx * 4)
        ty = player.y + (dy * 4)

        tx = max(0, min(tx, self.width - 1))
        ty = max(0, min(ty, self.height - 1))
        target = (tx, ty)
        if start == target:
            return self.decide_blinky_move(pinky, player)

        path = self.path_finder.find_path(start, target)
        if not path:
            target = (player.x, player.y)
            path = self.path_finder.find_path(start, target)

        if not path:
            return ""
        return path[0]

    def decide_random_move(self, ghost: Ghost) -> str:
        directions = ["N", "E", "S", "W"]
        opposites = {
            "N": "S",
            "S": "N",
            "E": "W",
            "W": "E",
        }
        available_moves = [
            direction for direction in directions
            if self.maze.can_move(ghost.x, ghost.y, direction)]

        if not available_moves:
            return ""
        opposite_direction = opposites[ghost.direction]
        valid_moves = [
            direction for direction in available_moves
            if direction != opposite_direction]

        if not valid_moves:
            valid_moves = available_moves
        return random.choice(valid_moves)

    def decide_inky_move(self, inky: Inky) -> str:
        return self.decide_random_move(inky)

    def decide_clyde_move(self,
                          clyde: Clyde,
                          player: Player) -> str:
        start = (clyde.x, clyde.y)
        target = (player.x, player.y)
        corner = (self.width - 1, self.height - 1)
        path = self.path_finder.find_path(start, target)
        if len(path) < 5:
            path = self.path_finder.find_path(start, corner)

        if path:
            return path[0]
        return self.decide_blinky_move(clyde, player)

    def decide_ghost_move(self,
                          ghost: Ghost,
                          player: Player) -> str:
        if ghost.state == "chasing":
            if isinstance(ghost, Blinky):
                return self.decide_blinky_move(ghost, player)
            elif isinstance(ghost, Pinky):
                return self.decide_pinky_move(ghost, player)
            elif isinstance(ghost, Inky):
                return self.decide_inky_move(ghost)
            elif isinstance(ghost, Clyde):
                return self.decide_clyde_move(ghost, player)
        elif ghost.state == "scared":
            return self.decide_random_move(ghost)
        elif ghost.state == "eaten":
            start = (ghost.x, ghost.y)
            target = (ghost.start_x, ghost.start_y)
            path = self.path_finder.find_path(start, target)
            if not path:
                return ""
            return path[0]

        return ""
