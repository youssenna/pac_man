from dataclasses import dataclass, field
from pathlib import Path
import random
import json
import sys


@dataclass
class LevelConfig:
    """Store the configuration of a single level."""

    width: int = 21
    height: int = 21
    level_max_time: float = 90
    seed: int | None = None


class ConfigLoader:
    """Load and validate the game configuration."""

    @staticmethod
    def default_levels() -> list[LevelConfig]:
        """Create the default list of levels."""
        levels = []
        for index in range(10):
            seed = 42 if index == 0 else random.randint(1, 9999)
            levels.append(LevelConfig(seed=seed))
        return levels

    @staticmethod
    def read_config_file(path: str) -> str:
        """Read the configuration file."""
        with open(path, "r") as f:
            return f.read()

    @staticmethod
    def remove_comments(text: str) -> str:
        """Remove comments from the configuration text."""
        lines = text.splitlines()
        clean_lines = []
        for line in lines:
            index1 = line.find("#")
            index2 = line.find("//")
            if index1 != -1:
                line = line[:index1]
            if index2 != -1:
                line = line[:index2]
            clean_lines.append(line)
        return "\n".join(clean_lines)

    @staticmethod
    def resolve_seed(index: int, level_seed: int | None,
                     default_seed: int) -> int:
        """Choose the seed for a level."""
        if level_seed is not None:
            return level_seed
        if index == 0:
            return default_seed
        return random.randint(1, 9999)

    @staticmethod
    def get_valid_int(
            data: dict, key: str, default: int,
            min_value: int | None = None) -> int:
        """Get an integer value if it is valid."""
        value = data.get(key)
        if isinstance(value, int) and not isinstance(value, bool):
            if min_value is not None and value < min_value:
                return default
            return value
        return default

    @staticmethod
    def get_seed_int(data: dict, key: str) -> int | None:
        """Get an integer seed if it is valid."""
        value = data.get(key)
        if isinstance(value, int) and not isinstance(value, bool):
            return value
        return None

    @staticmethod
    def parse_level(data: dict, index: int, default_seed: int) -> LevelConfig:
        """Convert level data into a LevelConfig object."""
        if not isinstance(data, dict):
            data = {}

        width_value = ConfigLoader.get_valid_int(data, "width", 21, 1)
        height_value = ConfigLoader.get_valid_int(data, "height", 21, 1)
        level_max_time_value = ConfigLoader.get_valid_int(
            data, "level_max_time", 90, 1)

        level_seed = ConfigLoader.get_seed_int(data, "seed")
        seed_value = ConfigLoader.resolve_seed(index, level_seed, default_seed)

        return LevelConfig(
            width=width_value,
            height=height_value,
            level_max_time=level_max_time_value,
            seed=seed_value,
        )

    @staticmethod
    def build_levels(
            raw_levels: list[dict], default_seed: int) -> list[LevelConfig]:
        """Build the list of level configurations."""
        levels: list[LevelConfig] = []
        index = 0
        total = max(10, len(raw_levels))
        while index < total:
            if index < len(raw_levels):
                levels.append(ConfigLoader.parse_level(
                    raw_levels[index], index, default_seed))
            else:
                levels.append(
                    ConfigLoader.parse_level({}, index, default_seed))
            index += 1
        return levels

    @staticmethod
    def get_valid_str(data: dict, key: str, default: str) -> str:
        """Get a non-empty string if it is valid."""
        value = data.get(key)
        if isinstance(value, str) and value != "":
            return value
        return default

    @staticmethod
    def create_highscore_directory(filename: str) -> str:
        """Create the highscore directory or use the default path."""
        directory = Path(filename).parent
        try:
            directory.mkdir(parents=True, exist_ok=True)
            return filename
        except OSError:
            print("Warning: Cannot use highscore path. Using default.")
            return "highscores.json"

    @staticmethod
    def build_config(data: dict) -> "Config":
        """Build the game configuration from the provided data."""
        highscore_file = ConfigLoader.get_valid_str(
            data, "highscore_filename", "highscores.json")
        highscore_file = ConfigLoader.create_highscore_directory(
            highscore_file)
        lives_value = ConfigLoader.get_valid_int(data, "lives", 3, 1)
        pacgum_value = ConfigLoader.get_valid_int(data, "pacgum", 42, 1)
        points_per_pacgum = ConfigLoader.get_valid_int(
            data, "points_per_pacgum", 10, 1)
        points_per_super_pacgum = ConfigLoader.get_valid_int(
            data, "points_per_super_pacgum", 50, 1)
        points_per_ghost = ConfigLoader.get_valid_int(
            data, "points_per_ghost", 200, 1)
        seed = ConfigLoader.get_valid_int(data, "seed", 42)
        raw_levels = data.get("levels", [])
        if not isinstance(raw_levels, list):
            raw_levels = []
        levels = ConfigLoader.build_levels(raw_levels, seed)

        return Config(
            highscore_filename=highscore_file,
            lives=lives_value,
            pacgum=pacgum_value,
            points_per_pacgum=points_per_pacgum,
            points_per_super_pacgum=points_per_super_pacgum,
            points_per_ghost=points_per_ghost,
            seed=seed,
            levels=levels
        )


@dataclass
class Config:
    """Store the main game configuration."""
    highscore_filename: str = "highscores.json"
    lives: int = 3
    pacgum: int = 42000000
    points_per_pacgum: int = 10
    points_per_super_pacgum: int = 50
    points_per_ghost: int = 200
    seed: int = 42
    levels: list[LevelConfig] = field(
        default_factory=ConfigLoader.default_levels)


class LoadConfig:
    def load_config(self) -> Config:
        """Load and validate the configuration file."""
        try:
            path = sys.argv[1]
            text = ConfigLoader.read_config_file(path)
        except FileNotFoundError:
            print("File not found.")
            return Config()
        except OSError:
            print("File access error.")
            return Config()
        except IndexError:
            print("Warning: missing file name.")
            return Config()

        clean_text = ConfigLoader.remove_comments(text)

        try:
            data = json.loads(clean_text)
        except json.JSONDecodeError:
            print("Invalid JSon.")
            return Config()

        if not isinstance(data, dict):
            print("Invalid configuration format.")
            return Config()

        return ConfigLoader.build_config(data)
