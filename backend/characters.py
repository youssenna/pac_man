from .maze import Maze


class Character:
    """Base class for all characters in the game."""

    def __init__(self, x: int, y: int, direction: str):
        """Initialize the character's position and direction."""
        self.x = x
        self.y = y
        self.direction = direction

    def move(self, maze: Maze, direction: str) -> None:
        """Move the character in the given direction if possible."""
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
    """Represent the player."""

    def __init__(self, x: int, y: int, lives: int,
                 direction: str = "W"):
        """Initialize the player with lives and score."""
        super().__init__(x, y, direction)
        self.score = 0
        self.lives = lives
        self.next_direction = direction

    def respawn(self, x: int, y: int) -> None:
        """Reset the player's position and direction."""
        self.x = x
        self.y = y
        self.direction = "W"
        self.next_direction = "W"

    def decide_next_move(self, maze: Maze) -> str:
        """Choose the next valid movement direction."""
        if self.next_direction and maze.can_move(
                self.x, self.y, self.next_direction):
            self.direction = self.next_direction
            return self.direction
        if self.direction and maze.can_move(
                self.x, self.y, self.direction):
            return self.direction
        return ""


class Ghost(Character):
    """Base class for all ghosts."""

    def __init__(
            self,
            x: int,
            y: int,
            direction: str,
            state: str = "chasing"):
        """Initialize the ghost's position, state, and movement data."""
        super().__init__(x, y, direction)
        self.start_x = x
        self.start_y = y
        self.previous_x = x
        self.previous_y = y
        self.start_direction = direction
        self.state = state
        self.move_elapsed = 0.0

    def reset(self) -> None:
        """Return the ghost to its initial state and position."""
        self.x = self.start_x
        self.y = self.start_y
        self.previous_x = self.x
        self.previous_y = self.y
        self.direction = self.start_direction
        self.state = "chasing"
        self.move_elapsed = 0.0


class Blinky(Ghost):
    """Represent the red ghost."""
    def __init__(self, x: int, y: int, direction: str):
        """Initialize Blinky."""
        super().__init__(x, y, direction)
        self.name = "Blinky"


class Pinky(Ghost):
    """Represent the pink ghost."""
    def __init__(self, x: int, y: int, direction: str):
        """Initialize Pinky."""
        super().__init__(x, y, direction)
        self.name = "Pinky"


class Inky(Ghost):
    """Represent the cyan ghost."""
    def __init__(self, x: int, y: int, direction: str):
        """Initialize Inky."""
        super().__init__(x, y, direction)
        self.name = "Inky"


class Clyde(Ghost):
    """Represent the orange ghost."""
    def __init__(self, x: int, y: int, direction: str):
        """Initialize Clyde."""
        super().__init__(x, y, direction)
        self.name = "Clyde"
