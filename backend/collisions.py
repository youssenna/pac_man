from .characters import Player, Ghost
from .parsing import Config
from .level import Level


class Collision:
    """Handle collisions between the player and ghosts."""

    def __init__(self, player: Player, config: Config) -> None:
        """Initialize the collision handler."""
        self.player = player
        self.config = config

    def check_collision(self,
                        ghost: Ghost,
                        level: Level) -> None:
        """Check and handle a collision with a ghost."""
        if self.player.x != ghost.x or self.player.y != ghost.y:
            return
        if ghost.state == "eaten":
            return
        if ghost.state == "scared":
            self.player.score += self.config.points_per_ghost
            ghost.state = "eaten"
        else:
            self.player.lives -= 1
            x, y = level.find_player_start()
            self.player.respawn(x, y)

    def check_ghosts_collision(self,
                               level: Level) -> None:
        """Check collisions between the player and all ghosts."""
        for ghost in level.ghosts:
            self.check_collision(ghost, level)
            if self.player.lives <= 0:
                return
