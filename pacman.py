
from gui import PacmanGui
from backend import GameEngine, LoadConfig
import sys
from pathlib import Path


def main() -> None:
    config = LoadConfig().load_config()
    engine = GameEngine(config)
    gui = PacmanGui(engine, (1280, 650))
    gui.run()


if __name__ == "__main__":
    try:
        if len(sys.argv) == 1:
            print("Warning: missing file name.", file=sys.stderr)
        elif len(sys.argv) > 2:
            print(f'Warning: unknowing argument {sys.argv[2:]}',
                  file=sys.stderr)
        else:
            path = Path(sys.argv[1])
            if not path.exists():
                print(f'Warning: {sys.argv[1]} file not found it. '
                      'the program will use the default one', file=sys.stderr)
        main()
    except KeyboardInterrupt:
        print('KeyboardInterrupt: you close the program with ctr + c.')
    # except BaseException as e:
    #     print(e.__class__.__name__ + f': {e}')
