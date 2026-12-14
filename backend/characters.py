from .maze import Maze


class Character:
    def __init__(self, x: int, y: int, direction: str):
        self.x = x
        self.y = y
        self.direction = direction

    def move(self, maze: Maze, direction: str) -> None:
        if direction == "":
            return
        if maze.can_move(self.x, self.y, direction):
            moves = {
                "N": (0, -1),
                "E": (1, 0),
                "S": (0, 1),
                "W": (-1, 0),
            }
            dx, dy = moves[direction]
            self.x += dx
            self.y += dy
            self.direction = direction


class Player(Character):
    def __init__(self, x: int, y: int, lives: int,
                 direction: str = "W"):
        super().__init__(x, y, direction)
        self.score = 0
        self.lives = lives
        self.next_direction = direction

    def respawn(self, x: int, y: int) -> None:
        self.x = x
        self.y = y
        self.direction = "W"
        self.next_direction = "W"

    def decide_next_move(self, maze: Maze) -> str:
        if self.next_direction and maze.can_move(
                self.x, self.y, self.next_direction):
            self.direction = self.next_direction
            return self.direction
        if self.direction and maze.can_move(
                self.x, self.y, self.direction):
            return self.direction
        return ""


class Ghost(Character):
    def __init__(
            self,
            x: int,
            y: int,
            direction: str,
            state: str = "chasing"):
        super().__init__(x, y, direction)
        self.start_x = x
        self.start_y = y
        self.previous_x = x
        self.previous_y = y
        self.start_direction = direction
        self.state = state
        self.move_elapsed = 0.0

    def reset(self) -> None:
        self.x = self.start_x
        self.y = self.start_y
        self.previous_x = self.x
        self.previous_y = self.y
        self.direction = self.start_direction
        self.state = "chasing"
        self.move_elapsed = 0.0


class Blinky(Ghost):
    def __init__(self, x: int, y: int, direction: str):
        super().__init__(x, y, direction)
        self.name = "Blinky"


class Pinky(Ghost):
    def __init__(self, x: int, y: int, direction: str):
        super().__init__(x, y, direction)
        self.name = "Pinky"


class Inky(Ghost):
    def __init__(self, x: int, y: int, direction: str):
        super().__init__(x, y, direction)
        self.name = "Inky"


class Clyde(Ghost):
    def __init__(self, x: int, y: int, direction: str):
        super().__init__(x, y, direction)
        self.name = "Clyde"
