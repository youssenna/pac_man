import os
import sys


class PathFinder:
    def __init__(self, relative_path: str) -> None:
        self._relative_path = relative_path

    def absolute(self) -> str:
        base_path = getattr(sys, "__MEIPASS", None)
        if not base_path:
            base_path = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__)))
            # print(self._relative_path)
        return os.path.join(base_path, self._relative_path)
