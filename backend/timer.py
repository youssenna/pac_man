class Timer:
    """Track the time elapsed in a level."""

    def __init__(self, level_max_time: float):
        """Initialize the timer with the maximum level time."""
        self.level_max_time = level_max_time
        self.passed = 0.0

    def update(self, dt: float) -> None:
        """Update the elapsed time."""
        self.passed += dt

    @property
    def finished(self) -> bool:
        """Check whether the maximum time has been reached."""
        return self.passed >= self.level_max_time

    def reset(self) -> None:
        """Reset the elapsed time to zero."""
        self.passed = 0.0
