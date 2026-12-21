from .maze import Maze
from collections import deque


class PathFinder:
    """Find paths through the maze."""

    def __init__(self, maze: Maze):
        """Initialize the pathfinder with a maze."""
        self.maze = maze

    def find_path(
            self,
            start: tuple[int, int],
            target: tuple[int, int]) -> list[str]:
        """Find the shortest path from the start to the target."""
        dq = deque([start])
        visited = {start}
        parent: dict[tuple[int, int], tuple[int, int] | None] = {start: None}
        directions = {
            "N": (0, -1),
            "E": (1, 0),
            "S": (0, 1),
            "W": (-1, 0)
        }
        moves: dict[tuple[int, int], str] = {}
        while dq:
            x, y = dq.popleft()
            if (x, y) == target:
                path = []
                while (x, y) != start:
                    path.append(moves[(x, y)])
                    previous = parent[(x, y)]
                    if previous is None:
                        return []
                    x, y = previous
                return path[::-1]
            for direction, (dx, dy) in directions.items():
                if self.maze.can_move(x, y, direction):
                    next_pos = (x + dx, y + dy)
                    if next_pos not in visited:
                        visited.add(next_pos)
                        parent[next_pos] = (x, y)
                        moves[next_pos] = direction
                        dq.append(next_pos)

        return []
