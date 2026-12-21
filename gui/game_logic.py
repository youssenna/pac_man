from typing import List, Dict

from .animated_png_frames import DrawCharachter, DrawObject
from .customed_maze import OptimazedMaze, Cell
from .absolute_path import PathFinder

from backend import GameEngine
import pygame as pg
import json
from pathlib import Path
import os

from pydantic import BaseModel, ValidationError, NonNegativeInt


class GameData(BaseModel):
    """Validate the saved high-score mapping."""

    highschores: Dict[str, NonNegativeInt]


class Game:
    """Manage game rendering, input, overlays, and high-score entry."""

    def __init__(self, screen: pg.Surface, engine: GameEngine,
                 player: DrawCharachter, ghosts: List[DrawCharachter],
                 pacgums: DrawObject,
                 super_pacgums: DrawObject) -> None:
        """Initialize game surfaces, render state, and saved scores."""
        self._screen = screen
        self._engine = engine
        self.maze_screen_x = 64
        self.maze_screen_y = 65
        self.maze_screen_w = 840
        self.maze_screen_h = 520
        self.maze_screen_pos = self.maze_screen_x, self.maze_screen_y
        self.maze_screen = pg.Surface((self.maze_screen_w, self.maze_screen_h))

        self.menu_screen_x = 955
        self.menu_screen_y = 65
        self.menu_screen_w = 280
        self.menu_screen_h = 520
        self.menu_screen_pos = self.menu_screen_x, self.menu_screen_y
        self.menu_screen = pg.Surface((self.menu_screen_w, self.menu_screen_h))

        self.maze_background_w: float = 0
        self.maze_background_h: float = 0
        self.menu_background_w: float = 0
        self.menu_background_h: float = 0

        self.maze_background_color = (0, 0, 70)
        self.menu_background_color = (110, 0, 70)

        self.maze_rect = self._get_rect(0, 0, 0, 0)
        self.menu_rect = self._get_rect(0, 0, 0, 0)

        self.create_new_maze = True
        self.palyer = player
        self.ghosts = ghosts
        self.pacgums = pacgums
        self.super_pacgums = super_pacgums

        self._font0 = pg.font.SysFont(None, 50)
        self._font1 = pg.font.SysFont(None, 30)
        self._font2 = pg.font.SysFont(None, 100)
        self._font3 = pg.font.SysFont(None, 150)
        self.pause_message = 'PAUSE'
        self.back_to_menu: bool = False

        self.transparansy_maze_screen = pg.Surface(
            (self.maze_screen.get_size()), pg.SRCALPHA)
        self.transparansy_maze_screen.fill((0, 0, 0, 50))
        self.display_maze_transparansy_screen = False

        self.transparansy_main_screen = pg.Surface((self._screen.get_size()),
                                                   pg.SRCALPHA)
        self.transparansy_main_screen.fill((0, 0, 0, 150))

        self.player_name = ''
        self.hightscoor_file = PathFinder(
            self._engine.config.highscore_filename).absolute()

        self.game_data: Dict[str, int]
        try:
            with open(self.hightscoor_file, 'r', encoding='utf-8') as res:
                try:
                    highschores_obj: Dict[str, int] = json.load(res)
                    self.game_data = GameData(
                        highschores=highschores_obj).highschores
                except (json.decoder.JSONDecodeError, ValidationError):
                    self.game_data = {}

        except FileNotFoundError:
            hightscores_file = Path(self.hightscoor_file)
            hightscores_file.touch()
            self.game_data = {}
        except PermissionError:
            os.chmod(self.hightscoor_file, 0o711)
            self.game_data = {}

    def _get_rect(self, x: float, y: float, w: float,
                  h: float) -> pg.Rect:
        """Create a rectangle for a background panel."""
        return pg.Rect(x, y, w, h)

    def update_maze_background(self, dt: float) -> None:
        """Grow the maze background panel over time."""
        self.maze_background_w = min(
            self.maze_background_w + 2000 * dt,
            self.maze_screen_w - 40
        )

        self.maze_background_h = min(
            self.maze_background_h + 1000 * dt,
            self.maze_screen_h - 20
        )

        self.maze_rect = self._get_rect(20, 10, self.maze_background_w,
                                        self.maze_background_h)

    def update_menu_background(self, dt: float) -> None:
        """Grow the menu background panel over time."""
        self.menu_background_w = min(
            self.menu_background_w + 500 * dt,
            self.menu_screen_w - 20
        )
        self.menu_background_h = min(
            self.menu_background_h + 1000 * dt,
            self.menu_screen_h - 20
        )

        self.menu_rect = self._get_rect(10, 10, self.menu_background_w,
                                        self.menu_background_h)

    def draw_maze_background(self) -> None:
        """Draw the current maze background panel."""
        pg.draw.rect(self.maze_screen, self.maze_background_color,
                     self.maze_rect, 0, 20)

    def draw_menu_background(self) -> None:
        """Draw the current menu background panel."""
        pg.draw.rect(self.menu_screen, self.menu_background_color,
                     self.menu_rect, 0, 20)

    def get_optomized_maze(self, cell_volume_w: float, cell_volume_h: float,
                           x_dep: int, y_dep: int) -> List[List[Cell]]:
        """Convert the current raw maze into positioned cell objects."""
        maze = self._engine.level.maze.maze
        maze_obj: OptimazedMaze = OptimazedMaze(maze, cell_volume_w,
                                                cell_volume_h, x_dep, y_dep)
        return maze_obj.maze

    def draw_super_pacgums(self) -> None:
        """Draw every remaining super pellet."""
        for (x, y) in self._engine.level.super_pacgums:
            image_size = self.cell_volume_w, self.cell_volume_h
            x_pos = x * self.cell_volume_w + 40
            y_pos = y * self.cell_volume_h + 30
            x_padding = self.cell_volume_w // 8
            y_padding = self.cell_volume_h // 8
            self.super_pacgums.update_and_draw_frame(self.maze_screen,
                                                     image_size,
                                                     (x_pos, y_pos),
                                                     (x_padding, y_padding))

    def draw_pacgums(self) -> None:
        """Draw every remaining regular pellet."""
        for (x, y) in self._engine.level.pacgums:
            image_size = self.cell_volume_w, self.cell_volume_h
            x_pos = x * self.cell_volume_w + 40
            y_pos = y * self.cell_volume_h + 30
            x_padding = self.cell_volume_w // 8
            y_padding = self.cell_volume_h // 8
            self.pacgums.update_and_draw_frame(self.maze_screen,
                                               image_size,
                                               (x_pos, y_pos),
                                               (x_padding, y_padding))

    def render_maze(self) -> None:
        """Render maze walls and closed cells on the maze surface."""
        width = self._engine.level_config.width
        height = self._engine.level_config.height
        self.cell_volume_w = (self.maze_screen_w - 80) / width
        self.cell_volume_h = (self.maze_screen_h - 60) / height
        if self.create_new_maze:
            self.maze: List[List[Cell]] = self.get_optomized_maze(
                self.cell_volume_w, self.cell_volume_h, x_dep=40, y_dep=30)

            self.create_new_maze = False
        walls_out_color = (0, 200, 255, 60)
        closed_cell_color = (20, 40, 160)
        for raw in self.maze:
            for cell in raw:
                if (cell.top_wall() and cell.buttom_wall()
                   and cell.right_wall() and cell.left_wall()):

                    pg.draw.rect(self.maze_screen, closed_cell_color,
                                 pg.Rect(cell.x_pos, cell.y_pos,
                                         cell.cell_volume_w,
                                         cell.cell_volume_h))
                if cell.top_wall():
                    s, e = cell.top_wall_pos
                    s_x, s_y = s
                    e_x, e_y = e
                    pg.draw.line(self.maze_screen, walls_out_color,
                                 (s_x, s_y), (e_x, e_y), 5)
                if cell.buttom_wall():

                    s, e = cell.buttom_wall_pos
                    s_x, s_y = s
                    e_x, e_y = e

                    pg.draw.line(self.maze_screen, walls_out_color,
                                 (s_x, s_y), (e_x, e_y), 5)
                if cell.right_wall():
                    s, e = cell.right_wall_pos
                    s_x, s_y = s
                    e_x, e_y = e
                    pg.draw.line(self.maze_screen, walls_out_color,
                                 (s_x, s_y), (e_x, e_y), 5)
                if cell.left_wall():
                    s, e = cell.left_wall_pos
                    s_x, s_y = s
                    e_x, e_y = e
                    pg.draw.line(self.maze_screen, walls_out_color,
                                 (s_x, s_y), (e_x, e_y), 5)

    def draw_charachters(self) -> None:
        """Draw Pac-Man and each ghost at its current visual position."""
        player_x = self._engine.\
            get_visual_position()[0] * self.cell_volume_w + 40
        player_y = self._engine.\
            get_visual_position()[1] * self.cell_volume_h + 30
        direction = self._engine.level.player.direction
        x_padding = self.cell_volume_w // 8
        y_padding = self.cell_volume_h // 8
        self.palyer.update_and_draw_frame(self.maze_screen,
                                          (self.cell_volume_w,
                                           self.cell_volume_h),
                                          (player_x, player_y), direction,
                                          (x_padding, y_padding))
        for ghost, draw_obj in zip(self._engine.level.ghosts, self.ghosts):
            ghost_x = self._engine.\
                get_ghost_visual_position(ghost)[0] * self.cell_volume_w + 40
            ghost_y = self._engine.\
                get_ghost_visual_position(ghost)[1] * self.cell_volume_h + 30
            draw_obj.update_and_draw_frame(self.maze_screen,
                                           (self.cell_volume_w,
                                            self.cell_volume_h),
                                           (ghost_x, ghost_y), ghost.direction,
                                           (x_padding, y_padding), ghost.state)

    def input(self, events: List[pg.Event]) -> str:
        """Translate key events into a direction and pause actions."""
        direction = 'non'
        for event in events:
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_DOWN or event.key == pg.K_s:
                    direction = 'S'
                if event.key == pg.K_UP or event.key == pg.K_w:
                    direction = 'N'
                if event.key == pg.K_RIGHT or event.key == pg.K_d:
                    direction = 'E'
                if event.key == pg.K_LEFT or event.key == pg.K_a:
                    direction = 'W'
                if event.key == pg.K_n and self._engine.state == 'playing':
                    self._engine.next_level()
                    self.create_new_maze = True
                if event.key == pg.K_g and self._engine.state == 'playing':
                    self._engine.cheat_get_life()
                if event.key == pg.K_t and self._engine.state == 'playing':
                    self._engine.cheat_time()
                if event.key == pg.K_p:
                    if self._engine.state == 'playing':
                        self.display_maze_transparansy_screen = True
                        self.pause_message = 'RESUME'
                    else:
                        self.display_maze_transparansy_screen = False
                        self.pause_message = 'PAUSE'
                    self._engine.toggle_pause()
        return direction

    def pause_and_cheat_mode_menu(self, events: List[pg.Event]) -> None:
        """Draw pause and menu controls and process their input."""
        botton_color = (201, 0, 154)
        botton_border_color = (170, 83, 0)
        pause_rect = pg.Rect(20, 230, self.menu_screen_w * 40 / 100, 50)
        menu_rect = pg.Rect(self.menu_screen_w * 53 / 100, 230,
                            (self.menu_screen_w * 40) / 100, 50)
        botton_background_rect = pg.Rect(15, 210,
                                         self.menu_screen_w * 90 / 100,
                                         290)
        pg.draw.rect(self.menu_screen, self.maze_background_color,
                     botton_background_rect, 0, 20)
        pg.draw.rect(self.menu_screen, botton_color, pause_rect, 0, 10)
        pg.draw.rect(self.menu_screen, botton_border_color, pause_rect, 5, 10)
        pg.draw.rect(self.menu_screen, botton_color, menu_rect, 0, 10)
        pg.draw.rect(self.menu_screen, botton_border_color, menu_rect, 5, 10)
        if self._engine.state == 'playing' or self._engine.state == 'paused':
            for event in events:
                if event.type == pg.MOUSEBUTTONDOWN:
                    mouse_x, mouse_y = event.pos
                    relative_mouse_pos = (
                        mouse_x - self.menu_screen_x,
                        mouse_y - self.menu_screen_y
                    )
                    if pause_rect.collidepoint(relative_mouse_pos):
                        if self._engine.state == 'playing':
                            self.display_maze_transparansy_screen = True
                            self.pause_message = 'RESUME'
                        else:
                            self.display_maze_transparansy_screen = False
                            self.pause_message = 'PAUSE'
                        self._engine.toggle_pause()
                    if menu_rect.collidepoint(relative_mouse_pos):
                        self.back_to_menu = True
                        self.create_new_maze = True
                if event.type == pg.KEYDOWN:
                    if event.key == pg.K_m:
                        self.back_to_menu = True
                        self.create_new_maze = True

        pause_text = self._font1.render(self.pause_message, True, "red")
        menu_text = self._font1.render('MENU', True, 'red')
        pause_text_rect = pause_text.get_rect(center=pause_rect.center)
        menu_text_rect = menu_text.get_rect(center=menu_rect.center)
        cheat = self._font0.render("Cheat mode", True, botton_color)
        next_levle = self._font1.render("N: Skip Level", True, "white")
        extra_time = self._font1.render("T: Extra Time", True, "white")
        extra_life = self._font1.render("G: Extra Life", True, "white")
        pause = self._font1.render("P: Pause / Resume", True, "white")
        back = self._font1.render("M: Back to MENU", True, "white")

        self.menu_screen.blit(pause_text, pause_text_rect)
        self.menu_screen.blit(menu_text, menu_text_rect)
        self.menu_screen.blit(pause, (40, 300))
        self.menu_screen.blit(back, (40, 330))
        self.menu_screen.blit(cheat, (20, 360))
        self.menu_screen.blit(next_levle, (40, 410))
        self.menu_screen.blit(extra_time, (40, 440))
        self.menu_screen.blit(extra_life, (40, 470))

    def game_HUD(self, events: List[pg.Event]) -> None:
        """Draw the score, lives, level, timer, and pause controls."""
        score = self._engine.player.score
        lives = self._engine.player.lives
        level = self._engine.level_index + 1

        time = self._engine.level.timer.\
            level_max_time - self._engine.level.timer.passed
        score_text = self._font1.render(
            f'Current Score: +{score}', True, 'white')
        lives_text = self._font1.render(
            f'Remaining lives: {lives}', True, 'white')
        level_text = self._font1.render(
            f'Current level: {level}', True, 'white')
        time_text = self._font1.render(
            f'Remaining time: {int(time)}', True, 'white')
        self.menu_screen.blit(score_text, (40, 50))
        self.menu_screen.blit(lives_text, (40, 90))
        self.menu_screen.blit(level_text, (40, 130))
        self.menu_screen.blit(time_text, (40, 170))

        self.pause_and_cheat_mode_menu(events)

    def show_vectory_screen(self, events: List[pg.Event],
                            vectory: bool = False) -> None:
        """Display the end-of-game message and save the player's score."""
        self._screen.blit(self.transparansy_main_screen)
        message = 'YOU WON' if vectory else 'YOU LOSE'
        message_color = 'green' if vectory else 'red'

        lose_mess = self._font2.render(message, True, message_color)
        final_score = self._font2.render(
            f'Final score: {self._engine.player.score}', True, 'white')
        name_mess = self._font2.render('ENTER YOUR NAME: ', True, 'yellow')
        player_name = self._font2.render(self.player_name, True, 'green')
        game_overt_message = self._font3.render(
            'Game Over', True, message_color)

        score_rect = final_score.get_rect(
            center=self._screen.get_rect().center)
        lose_rect = lose_mess.get_rect(center=self._screen.get_rect().center)
        mess_name_rect = name_mess.get_rect(
            center=self._screen.get_rect().center)
        name_rect = player_name.get_rect(center=self._screen.get_rect().center)
        game_over_rect = game_overt_message.get_rect(
            center=self._screen.get_rect().center)

        self._screen.blit(lose_mess, (lose_rect[0], 100))
        self._screen.blit(final_score, (score_rect[0], 200))
        self._screen.blit(name_mess, (mess_name_rect[0], 300))
        self._screen.blit(game_overt_message, (game_over_rect[0], 500))
        for event in events:
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_BACKSPACE:
                    if self.player_name:
                        self.player_name = self.player_name[:-1]
                elif ((event.key == pg.K_RETURN or event.key == pg.K_KP_ENTER)
                      and len(self.player_name) >= 3):
                    self.game_data[self.player_name] = self.\
                        _engine.player.score
                    try:
                        with open(self.hightscoor_file, 'w',
                                  encoding='utf-8') as res:
                            json.dump(self.game_data, res, indent=4)
                    except PermissionError:
                        os.chmod(self.hightscoor_file, 0o711)
                        with open(self.hightscoor_file, 'w',
                                  encoding='utf-8') as res:
                            json.dump(self.game_data, res, indent=4)
                    self.back_to_menu = True
                else:
                    input_: str = event.unicode
                    if ((input_.isalnum() or input_ == ' ')
                       and len(self.player_name) < 10):

                        self.player_name += event.unicode

        self._screen.blit(player_name, (name_rect[0], 400))

    def blit_screens(self, screen: pg.Surface, dt: float,
                     events: List[pg.Event]) -> None:
        """Update and draw the game, HUD, and end-of-game overlays."""
        if self._engine.state == 'level_complete':
            self._engine.next_level()
            self.create_new_maze = True
        self.maze_screen.fill('red')
        self.menu_screen.fill('red')
        self.update_maze_background(dt)
        self.update_menu_background(dt)
        self.draw_maze_background()
        self.draw_menu_background()
        self.render_maze()
        self.draw_pacgums()
        self.draw_super_pacgums()
        self.draw_charachters()
        if self.display_maze_transparansy_screen:
            self.maze_screen.blit(self.transparansy_maze_screen, (0, 0))

        self.game_HUD(events)
        self._engine.handle_input(self.input(events))
        self._engine.update(dt)

        screen.blit(self.maze_screen, self.maze_screen_pos)
        screen.blit(self.menu_screen, self.menu_screen_pos)

        if self._engine.state == 'victory':
            self.show_vectory_screen(events, vectory=True)

        if self._engine.state == 'game_over':
            self.show_vectory_screen(events)
