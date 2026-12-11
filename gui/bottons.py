from abc import ABC, abstractmethod
from typing import List, Tuple, Dict

from .animated_png_frames import DrawImgsFrames, DrawCharachter, DrawObject

from backend import GameEngine
import pygame as pg
import json
import os
from pathlib import Path
import sys


class ButtonAction(ABC):
    def __init__(self, screen: pg.Surface):
        self.screen: pg.Surface = screen
        self.back_to_menu: bool = False
        self._font0 = pg.font.SysFont(None, 80)
        self._font1 = pg.font.SysFont(None, 50)
        self._font2 = pg.font.SysFont(None, 30)
        self._screen_color = (2, 1, 36)

    def set_background(self):
        self.background.update_and_draw_frame()

    @abstractmethod
    def run(self, events: List[pg.Event]):
        pass


class StartGame(ButtonAction):
    def __init__(self, screen, engine: GameEngine):
        super().__init__(screen)
        self.player = DrawCharachter('assets/pacman_sprites/pacman', 100)
        self.pacgums = DrawObject(
            'assets/pacman_sprites/pellets/normal_pallet', 250)

        self.super_pacgums = DrawObject(
            'assets/pacman_sprites/pellets/super_pallet', 250)
        self.engine = engine

        self.ghosts = self._load_ghosts()
        from .game_logic import Game
        self.game_screens = Game(self.screen,
                                 self.engine,
                                 self.player,
                                 self.ghosts,
                                 self.pacgums,
                                 self.super_pacgums)
        self.generate_new_maze = False
        self.back_to_menu = False

    def _load_ghosts(self):
        return [
            DrawCharachter(
                'assets/pacman_sprites/ghosts/red', 100, ghost=True,
                frightended_folder='assets/pacman_sprites/frightened_ghost',
                eays_folder='assets/ghost_eyes'),
            DrawCharachter(
                'assets/pacman_sprites/ghosts/green', 100, ghost=True,
                frightended_folder='assets/pacman_sprites/frightened_ghost',
                eays_folder='assets/ghost_eyes'),
            DrawCharachter(
                'assets/pacman_sprites/ghosts/orange', 100, ghost=True,
                frightended_folder='assets/pacman_sprites/frightened_ghost',
                eays_folder='assets/ghost_eyes'),
            DrawCharachter(
                'assets/pacman_sprites/ghosts/pink', 100, ghost=True,
                frightended_folder='assets/pacman_sprites/frightened_ghost',
                eays_folder='assets/ghost_eyes')
        ]

    def run(self, events: List[pg.Event], dt: float,
            tools: Dict[str, DrawImgsFrames],
            actions: Dict[str, ButtonAction]):
        self.screen.fill(self._screen_color)
        self.game_screens.blit_screens(self.screen, dt, events, tools, actions)
        if self.game_screens.back_to_menu:
            self.back_to_menu = True
            self.game_screens._engine = self.engine


class Heighscores(ButtonAction):
    def __init__(self, screen, engine: GameEngine):
        super().__init__(screen)
        self._engine = engine
        self.hightscoor_file = self._engine.config.highscore_filename
        self.read_file = True
        self.top_players: List[pg.Surface] = []
        self.title = 'back to main menu by clicking on [m] key'
        self.title_text = self._font0.render(self.title, True, 'white')

        self.title_rect = self.title_text.get_rect(
            center=self.screen.get_rect().center)

        self.empty_file_message = "no plyers for this current time."

        self.empty_text = self._font0.render(self.empty_file_message,
                                             True, 'yellow')

        self.empty_text_rect = self.empty_text.get_rect(
            center=self.screen.get_rect().center)

        self.start_y = 20
        self.players_start_y = 60
        self.padding = 50

    def show_heighscores(self, events: List[pg.Event]):
        if self.read_file:
            try:
                parsing_error = False
                with open(self.hightscoor_file, 'r',
                          encoding='utf-8') as data_file:
                    from pydantic import ValidationError
                    try:
                        from .game_logic import GameData
                        hightscores_obj = json.load(data_file)

                        self.hightscores: Dict[str, str] = GameData(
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
            self.sorted_data = sorted(self.hightscores,
                                      key=lambda x: self.hightscores[x]
                                      if isinstance(self.hightscores[x], int)
                                      else 0, reverse=True)
            self.read_file = False
            self.top_players = []
            y_pos = self.players_start_y
            for index, player in enumerate(self.sorted_data):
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
        for player, pos in self.top_players:
            self.screen.blit(player, pos)
        for event in events:
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_m:
                    self.back_to_menu = True

    def run(self, events: List[pg.Event]):
        self.show_heighscores(events)


class Instractions(ButtonAction):
    def __init__(self, screen):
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
        self.blit_instractions_index = []

    def _get_instractions(self):
        with open('instractions.txt', 'r', encoding='utf-8') as ins:
            return ins.readlines()

    def _get_instractions_surface(self) -> Tuple[pg.Surface, Tuple[int, int]]:
        '''
        it return the text surace of all instraction with there position
        '''
        surface = []
        for ins_text in self._instractions:
            ins = self._font2.render(ins_text, True, 'white')
            ins_pos = ins.\
                get_rect(center=self.screen.get_rect().center)[0], self._y_pos
            self._y_pos += self.padding
            surface.append((ins, ins_pos))
        return surface

    def show_instractions(self, events: List[pg.Event]):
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
                surface, pos = self._instractions_surface[i]
                self.screen.blit(surface, pos)

    def run(self, events: List[pg.Event]):
        self.show_instractions(events)


class Exit(ButtonAction):
    def __init__(self, screen):
        super().__init__(screen)
        self.text = self._font0.render('ARE YOU SURE YOU WANT TO EXIT (Y/N)',
                                       True, 'white')
        self.text_rect = self.text.\
            get_rect(center=self.screen.get_rect().center)

    def exit_game(self, events: List[pg.Event]):
        self.screen.fill(self._screen_color)
        self.screen.blit(self.text, self.text_rect)
        for event in events:
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_y:
                    exit(0)
                if event.key == pg.K_n:
                    self.back_to_menu = True

    def run(self, events: List[pg.Event]):
        self.exit_game(events)
