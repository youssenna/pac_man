from .maze import Maze
from .pathfinding import PathFinder
from .characters import Player, Ghost, Blinky, Pinky, Inky, Clyde
import random


class GhostAI:
    """Control ghost movement and behavior."""

    def __init__(self, maze: Maze, width: int, height: int) -> None:
        """Initialize the ghost AI and pathfinder."""
        self.maze = maze
        self.width = width
        self.height = height
        self.path_finder = PathFinder(maze)

    def decide_blinky_move(self, ghost: Ghost, player: Player) -> str:
        """Move Blinky towards the player."""
        start = (ghost.x, ghost.y)
        target = (player.x, player.y)
        path = self.path_finder.find_path(start, target)
        if not path:
            return ""
        return path[0]

    def decide_pinky_move(self,
                          pinky: Pinky, player: Player) -> str:
        """Move Pinky towards a position ahead of the player."""
        directions = {
            "N": (0, -1),
            "E": (1, 0),
            "S": (0, 1),
            "W": (-1, 0)
        }
        opposites = {
            "N": "S",
            "S": "N",
            "E": "W",
            "W": "E"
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
        opposite = opposites[pinky.direction]
        if path[0] == opposite:
            return self.decide_blinky_move(pinky, player)
        return path[0]

    def decide_random_move(self, ghost: Ghost) -> str:
        """Choose a random valid direction for a ghost."""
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
        """Choose Inky's next movement direction."""
        return self.decide_random_move(inky)

    def decide_clyde_move(self,
                          clyde: Clyde,
                          player: Player) -> str:
        """Move Clyde towards the player or his corner."""
        start = (clyde.x, clyde.y)
        target = (player.x, player.y)
        corner = (self.width - 1, self.height - 1)
        opposites = {
            "N": "S",
            "S": "N",
            "E": "W",
            "W": "E"
        }
        path = self.path_finder.find_path(start, target)
        if len(path) < 5:
            path = self.path_finder.find_path(start, corner)

        if not path:
            return self.decide_blinky_move(clyde, player)
        opposite = opposites[clyde.direction]
        if path[0] == opposite:
            return self.decide_blinky_move(clyde, player)
        return path[0]

    def decide_scare_move(self, ghost: Ghost, player: Player) -> str:
        """Move a scared ghost away from the player."""
        directions = ["N", "E", "S", "W"]
        available_moves = [
            direction for direction in directions
            if self.maze.can_move(ghost.x, ghost.y, direction)
        ]
        opposites = {
            "N": "S",
            "S": "N",
            "E": "W",
            "W": "E",
        }
        movements = {"N": (0, -1),
                     "E": (1, 0),
                     "S": (0, 1),
                     "W": (-1, 0)}
        opposite_direction = opposites[ghost.direction]
        valid_moves = [
            direction for direction in available_moves
            if direction != opposite_direction]

        if not valid_moves:
            valid_moves = available_moves
        best = -1
        move = ""
        for m, coor in movements.items():
            dx, dy = coor
            x = ghost.x + dx
            y = ghost.y + dy
            d = abs(player.x - x) + abs(player.y - y)
            if d > best and m in valid_moves:
                best = d
                move = m
        return move

    def decide_ghost_move(self,
                          ghost: Ghost,
                          player: Player) -> str:
        """Choose a ghost's movement based on its current state."""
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
            return self.decide_scare_move(ghost, player)
        elif ghost.state == "eaten":
            start = (ghost.x, ghost.y)
            target = (ghost.start_x, ghost.start_y)
            path = self.path_finder.find_path(start, target)
            if not path:
                return ""
            return path[0]

        return ""
