
from gui import PacmanGui, GameInfo
from backend import GameEngine, LoadConfig
from sys import argv
from typing import List


def main():
    config = LoadConfig().load_config()
    engine = GameEngine(config)
    gui = PacmanGui(engine, (1280, 650))
    gui.run()


if __name__ == "__main__":
    main()
