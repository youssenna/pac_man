from .characters import Player, Ghost
from .ghost_ai import GhostAI
from .parsing import Config
from .level import Level
from .collisions import Collision


class GameEngine:
    """Manage the main game logic and state."""

    def __init__(self, config: Config, level_index: int = 0) -> None:
        """Initialize the game engine and first level."""
        self.config = config
        self.level_index = level_index
        self.level_config = config.levels[level_index]
        self.player = Player(0, 0, lives=config.lives)
        self.level = Level(config, level_index, self.player)
        self.ghost_ai = GhostAI(self.level.maze,
                                self.level.level_config.width,
                                self.level.level_config.height)
        self.reset_player_position()
        self.collision = Collision(self.player, config)
        self.state = "playing"
        self.move_interval = 0.2
        self.move_elapsed = 0.0
        self.ghost_move_interval = 0.5
        self.ghost_move_elapsed = 0.0
        self.previous_position = (self.player.x, self.player.y)

    def handle_input(self, direction: str) -> None:
        """Store the player's next movement direction."""
        if self.state != "playing":
            return
        if direction not in ("N", "E", "S", "W"):
            return
        self.player.next_direction = direction

    def get_visual_position(self) -> tuple[float, float]:
        """Calculate the player's interpolated position for rendering."""
        progress = min(self.move_elapsed / self.move_interval, 1.0)
        previous_x, previous_y = self.previous_position
        current_x, current_y = self.player.x, self.player.y
        visual_x = previous_x + (current_x - previous_x) * progress
        visual_y = previous_y + (current_y - previous_y) * progress
        return visual_x, visual_y

    def ghost_interval(self, ghost: Ghost) -> float:
        """Return the movement interval based on the ghost's state."""
        if ghost.state == "eaten":
            return 0.08
        elif ghost.state == "scared":
            return 0.6
        return 0.5

    def get_ghost_visual_position(self, ghost: Ghost) -> tuple[float, float]:
        """Calculate a ghost's interpolated position for rendering."""
        progress = min(ghost.move_elapsed / self.ghost_interval(ghost), 1.0)
        visual_x = ghost.previous_x + (ghost.x - ghost.previous_x) * progress
        visual_y = ghost.previous_y + (ghost.y - ghost.previous_y) * progress
        return visual_x, visual_y

    def check_collisions(self) -> None:
        """Check collisions and update the game state if necessary."""
        lives_before = self.player.lives
        self.collision.check_ghosts_collision(self.level)
        if self.player.lives < lives_before:
            self.previous_position = (self.player.x, self.player.y)
            self.level.reset_ghosts()
        if self.player.lives <= 0:
            self.state = "game_over"

    def update(self, dt: float) -> None:
        """Update the game logic using the elapsed time."""
        if self.state != "playing":
            return
        dt = min(dt, 0.05)
        self.level.update(dt)
        if self.level.time_expired:
            self.state = "game_over"
            return
        self.move_elapsed += dt
        self.ghost_move_elapsed += dt
        while self.move_elapsed >= self.move_interval:
            if self.state != "playing":
                break
            self.move_elapsed -= self.move_interval
            self.previous_position = (self.player.x, self.player.y)
            direction = self.player.decide_next_move(self.level.maze)
            self.player.move(self.level.maze, direction)
            self.level.handle_pacgums()
            if self.level.completed:
                if self.level_index + 1 < len(self.config.levels):
                    self.state = "level_complete"
                else:
                    self.state = "victory"
                break
            self.check_collisions()
            if self.state != "playing":
                break
        self.move_ghosts(dt)
        if self.state != "playing":
            return

    def reset_player_position(self) -> None:
        """Place the player at the level's starting position."""
        x, y = self.level.find_player_start()
        self.player.respawn(x, y)

    def step_ghosts(self, ghost: Ghost) -> None:
        """Move a ghost one step and update its state."""
        ghost.previous_x = ghost.x
        ghost.previous_y = ghost.y
        direction = self.ghost_ai.decide_ghost_move(ghost, self.player)
        if direction:
            ghost.move(self.level.maze, direction)
        if (
            ghost.state == "eaten"
            and ghost.x == ghost.start_x
            and ghost.y == ghost.start_y
        ):
            ghost.state = "chasing"

    def move_ghosts(self, dt: float) -> None:
        """Update the movement of all ghosts."""
        for ghost in self.level.ghosts:
            ghost.move_elapsed += dt
            while ghost.move_elapsed >= self.ghost_interval(ghost):
                ghost.move_elapsed -= self.ghost_interval(ghost)
                self.step_ghosts(ghost)
                self.check_collisions()

    def next_level(self) -> None:
        """Load the next level."""
        if self.state not in ("level_complete", "playing"):
            return
        next_index = self.level_index + 1
        if next_index >= len(self.config.levels):
            self.state = "victory"
            return
        self.level_index = next_index
        self.level_config = self.config.levels[self.level_index]
        self.level = Level(self.config, self.level_index, self.player)
        self.ghost_ai = GhostAI(self.level.maze,
                                self.level.level_config.width,
                                self.level.level_config.height)
        self.reset_player_position()
        self.move_elapsed = 0.0
        self.ghost_move_elapsed = 0.0
        self.previous_position = (self.player.x, self.player.y)
        self.state = "playing"

    def toggle_pause(self) -> None:
        """Pause or resume the game."""
        if self.state == "playing":
            self.state = "paused"
        elif self.state == "paused":
            self.state = "playing"

    def cheat_next_level(self) -> None:
        """Skip to the next level."""
        if self.state != "playing":
            return
        next_index = self.level_index + 1
        if next_index >= len(self.config.levels):
            self.state = "victory"
            return
        self.level_index = next_index
        self.level_config = self.config.levels[self.level_index]
        self.level = Level(self.config, self.level_index, self.player)
        print("Level:", self.level_index)
        print("Maze size:", self.level.level_config.width,
              self.level.level_config.height)
        self.ghost_ai = GhostAI(self.level.maze,
                                self.level.level_config.width,
                                self.level.level_config.height)
        self.reset_player_position()
        self.move_elapsed = 0.0
        self.ghost_move_elapsed = 0.0
        self.previous_position = (self.player.x, self.player.y)
        self.state = "playing"

    def cheat_get_life(self) -> None:
        """Give the player an extra life."""
        self.player.lives += 1

    def cheat_time(self) -> None:
        """Add 30 seconds to the level timer."""
        self.level.timer.passed -= 30
