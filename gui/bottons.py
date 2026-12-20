from abc import ABC, abstractmethod
from typing import List, Tuple, Dict

from .animated_png_frames import DrawCharachter, DrawObject
from .absolute_path import PathFinder

from backend import GameEngine
import pygame as pg
import json
import os
from pathlib import Path
import sys


class ButtonAction(ABC):
    """Define shared state and the interface for menu actions."""

    def __init__(self, screen: pg.Surface) -> None:
        """Store the screen and initialize shared menu-action state."""
        self.screen: pg.Surface = screen
        self.back_to_menu: bool = False
        self._font0 = pg.font.SysFont(None, 80)
        self._font1 = pg.font.SysFont(None, 50)
        self._font2 = pg.font.SysFont(None, 30)
        self._screen_color = (2, 1, 36)

    @abstractmethod
    def run(self, events: List[pg.Event], dt: float = 0.0) -> None:
        """Process input and render the action's current screen."""
        pass


class StartGame(ButtonAction):
    """Run a game session and render it through the game screen."""

    def __init__(self, screen: pg.Surface, engine: GameEngine) -> None:
        """Set up character animations and the game screen."""
        super().__init__(screen)
        player_file_path = PathFinder(
            'assets/pacman_sprites/pacman').absolute()
        pacgums_path = PathFinder(
            'assets/pacman_sprites/pellets/normal_pallet').absolute()
        self.player = DrawCharachter(player_file_path, 100)
        self.pacgums = DrawObject(
            pacgums_path, 250)

        super_pacgums_path = PathFinder(
            'assets/pacman_sprites/pellets/super_pallet').absolute()
        self.super_pacgums = DrawObject(
            super_pacgums_path, 250)
        self.engine = engine

        self.ghosts = self._load_ghosts()
        from .game_logic import Game
        self.game_screens = Game(self.screen,
                                 self.engine,
                                 self.player,
                                 self.ghosts,
                                 self.pacgums,
                                 self.super_pacgums)
        self.back_to_menu = False

    def set_engine(self, engine: GameEngine) -> None:
        """Start a fresh game screen with the supplied engine."""
        self.engine = engine
        from .game_logic import Game
        self.game_screens = Game(self.screen,
                                 self.engine,
                                 self.player,
                                 self.ghosts,
                                 self.pacgums,
                                 self.super_pacgums)

    def _load_ghosts(self) -> List[DrawCharachter]:
        """Load the four ghost character animations."""
        # ghosts assets path
        red = PathFinder('assets/pacman_sprites/ghosts/red').absolute()
        green = PathFinder('assets/pacman_sprites/ghosts/green').absolute()
        orange = PathFinder('assets/pacman_sprites/ghosts/orange').absolute()
        pink = PathFinder('assets/pacman_sprites/ghosts/pink').absolute()
        frightened = PathFinder(
            'assets/pacman_sprites/frightened_ghost').absolute()
        ghost_eyes = PathFinder('assets/ghost_eyes').absolute()

        return [
            DrawCharachter(
                red, 100, ghost=True,
                frightended_folder=frightened,
                eays_folder=ghost_eyes),
            DrawCharachter(
                pink, 100, ghost=True,
                frightended_folder=frightened,
                eays_folder=ghost_eyes),
            DrawCharachter(
                green, 100, ghost=True,
                frightended_folder=frightened,
                eays_folder=ghost_eyes),
            DrawCharachter(
                orange, 100, ghost=True,
                frightended_folder=frightened,
                eays_folder=ghost_eyes),
        ]

    def run(self, events: List[pg.Event], dt: float = 0.0) -> None:
        """Update and draw the active game session."""
        self.screen.fill(self._screen_color)
        self.game_screens.blit_screens(self.screen, dt, events)
        if self.game_screens.back_to_menu:
            self.back_to_menu = True


class Heighscores(ButtonAction):
    """Read, sort, and display saved player scores."""

    def __init__(self, screen: pg.Surface, engine: GameEngine) -> None:
        """Initialize score display and its cached text surfaces."""
        super().__init__(screen)
        self._engine = engine
        self.hightscoor_file = PathFinder(
            self._engine.config.highscore_filename).absolute()

        self.read_file = True
        self.top_players: List[
            Tuple[pg.Surface, Tuple[int, int]]] = []
        title = 'back to main menu by clicking on [m] key'
        self.title_text = self._font0.render(title, True, 'white')

        self.title_rect = self.title_text.get_rect(
            center=self.screen.get_rect().center)

        empty_file_message = "no plyers for this current time."
        self.empty_text = self._font0.render(
            empty_file_message, True, 'yellow')

        self.empty_text_rect = self.empty_text.get_rect(
            center=self.screen.get_rect().center)

        self.start_y = 20
        self.players_start_y = 60
        self.padding = 50

    def show_heighscores(self, events: List[pg.Event]) -> None:
        """Load scores when needed and draw the high-score screen."""
        if self.read_file:
            try:
                parsing_error = False
                with open(self.hightscoor_file, 'r',
                          encoding='utf-8') as data_file:
                    from pydantic import ValidationError
                    try:
                        from .game_logic import GameData
                        hightscores_obj = json.load(data_file)

                        self.hightscores: Dict[str, int] = GameData(
                            highschores=hightscores_obj).highschores

                    except (json.decoder.JSONDecodeError, ValidationError):
                        print("Warning: hightscore file syntax not "
                              "valid, we will treat it as empty",
                              file=sys.stderr)
                        parsing_error = True
            except FileNotFoundError:
                print("Warning: hightscore file not found, "
                      "we will create empty one.", file=sys.stderr)
                parsing_error = True
                hightscores_file = Path(self.hightscoor_file)
                hightscores_file.touch()
            except PermissionError:
                print("Warning: Premission denied for hightscore file,"
                      " you can lose your current data", file=sys.stderr)
                parsing_error = True
                os.chmod(self.hightscoor_file, 0o711)
            if parsing_error:
                self.hightscores = {}
            sorted_data = sorted(self.hightscores,
                                 key=lambda x: self.hightscores[x],
                                 reverse=True)
            self.read_file = False
            self.top_players = []
            y_pos = self.players_start_y
            for index, player in enumerate(sorted_data):
                if index >= 10:
                    break
                text = f'{index+1}. {player} - {self.hightscores[player]} pts'
                player_text = self._font1.render(text, True, 'yellow')
                y_pos += self.padding
                text_pos = player_text.get_rect(
                    center=self.screen.get_rect().center)[0], y_pos

                self.top_players.append((player_text, text_pos))
        self.screen.fill(self._screen_color)
        self.screen.blit(self.title_text, (self.title_rect[0], self.start_y))
        if not self.top_players:
            self.screen.blit(self.empty_text, self.empty_text_rect)
        for player_surface, pos in self.top_players:
            self.screen.blit(player_surface, pos)
        for event in events:
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_m:
                    self.back_to_menu = True

    def run(self, events: List[pg.Event], dt: float = 0.0) -> None:
        """Render the high-score screen and process its input."""
        self.show_heighscores(events)


class Instractions(ButtonAction):
    """Display the game's instructions one line at a time."""

    def __init__(self, screen: pg.Surface) -> None:
        """Load instruction text and initialize its display state."""
        super().__init__(screen)
        title1 = 'Welcome in yousenna&aessabry pacman game, press [n] to show'
        title2 = ' instractions and [m] if you want back to main menu'
        self.text1 = self._font1.render(title1, True, 'green')
        self.text2 = self._font1.render(title2, True, 'green')
        self.text1_rect = self.text1.get_rect(
            center=self.screen.get_rect().center)
        self.text2_rect = self.text2.get_rect(
            center=self.screen.get_rect().center)
        self._y_pos = 175
        self.padding = 30
        self._instractions = self._get_instractions()
        self._instractions_surface = self._get_instractions_surface()
        self._instraction_index = 0
        self.blit_instractions_index: List[int] = []

    def _get_instractions(self) -> List[str]:
        """Read instruction lines from the text file."""
        instr_file_path = PathFinder('instractions.txt').absolute()
        with open(instr_file_path, 'r', encoding='utf-8') as ins:
            return ins.readlines()

    def _get_instractions_surface(
            self) -> List[Tuple[pg.Surface, Tuple[int, int]]]:
        """Render each instruction line and calculate its screen position."""
        surface: List[Tuple[pg.Surface, Tuple[int, int]]] = []
        for ins_text in self._instractions:
            ins = self._font2.render(ins_text, True, 'white')
            ins_pos = ins.\
                get_rect(center=self.screen.get_rect().center)[0], self._y_pos
            self._y_pos += self.padding
            surface.append((ins, ins_pos))
        return surface

    def show_instractions(self, events: List[pg.Event]) -> None:
        """Draw instructions revealed so far and respond to key presses."""
        self.screen.fill(self._screen_color)
        self.screen.blit(self.text1, (self.text1_rect[0], 50))
        self.screen.blit(self.text2, (self.text2_rect[0], 100))
        for event in events:
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_n:
                    if self._instraction_index < len(self._instractions):
                        self.blit_instractions_index.\
                            append(self._instraction_index)
                        self._instraction_index += 1
                if event.key == pg.K_m:
                    self.back_to_menu = True

        if self.blit_instractions_index:
            for i in self.blit_instractions_index:
                instruction_surface, pos = self._instractions_surface[i]
                self.screen.blit(instruction_surface, pos)

    def run(self, events: List[pg.Event], dt: float = 0.0) -> None:
        """Render the instruction screen and process its input."""
        self.show_instractions(events)


class Exit(ButtonAction):
    """Ask the player to confirm or cancel exiting the game."""

    def __init__(self, screen: pg.Surface) -> None:
        """Prepare the confirmation prompt."""
        super().__init__(screen)
        self.text = self._font0.render('ARE YOU SURE YOU WANT TO EXIT (Y/N)',
                                       True, 'white')
        self.text_rect = self.text.\
            get_rect(center=self.screen.get_rect().center)

    def exit_game(self, events: List[pg.Event]) -> None:
        """Draw the prompt and process the player's confirmation."""
        self.screen.fill(self._screen_color)
        self.screen.blit(self.text, self.text_rect)
        for event in events:
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_y:
                    sys.exit(0)
                if event.key == pg.K_n:
                    self.back_to_menu = True

    def run(self, events: List[pg.Event], dt: float = 0.0) -> None:
        """Render the exit confirmation screen."""
        self.exit_game(events)
