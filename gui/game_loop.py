from typing import Dict, Tuple

import pygame as pg

from .animated_png_frames import DrawImgsFrames
from .bottons import ButtonAction, StartGame, Heighscores, Instractions, Exit
from .game_menu import GameMenu
from backend import GameEngine
from .absolute_path import PathFinder


class Tools:
    """Create the menu's animated images and action objects."""

    def __init__(self, screen: pg.Surface, engine: GameEngine) -> None:
        """Store the game context and build menu resources."""
        self._screen = screen
        self._engine = engine
        self.imgs_tools = self._get_imgs_tools(self._screen.get_size())
        self.actions = self._get_buttons_action()

    def _get_imgs_tools(self,
                        screen_size: Tuple[int, int]
                        ) -> Dict[str, DrawImgsFrames]:
        """Load the background and animated menu buttons."""
        screen_w, screen_h = screen_size
        menu_back_path = PathFinder('assets/backgrounds/main_menu').absolute()
        start_button_path = PathFinder('assets/buttons/start_game').absolute()
        instr_button_path = PathFinder(
            'assets/buttons/instructions').absolute()

        highsc_button_path = PathFinder(
            'assets/buttons/high_scores').absolute()

        exit_button_path = PathFinder('assets/buttons/exit').absolute()
        return {
            'menu_background': DrawImgsFrames(menu_back_path,
                                              self._screen, 120,
                                              (screen_w, screen_h)),
            'start_game': DrawImgsFrames(start_button_path,
                                         self._screen,  150, (220, 150),
                                         False, (0, 0), (400, 220), 10),
            'instructions': DrawImgsFrames(instr_button_path,
                                           self._screen, 150, (220, 150),
                                           False, (screen_w - 300, 0),
                                           (680, 220), 10),
            'high_scores': DrawImgsFrames(highsc_button_path,
                                          self._screen, 150, (220, 150),
                                          False, (0, screen_h - 200),
                                          (400, 380), 10),
            'exit': DrawImgsFrames(exit_button_path, self._screen,
                                   150, (220, 150), False,
                                   (screen_w - 300, screen_h - 200),
                                   (680, 380), 10),
        }

    def _get_buttons_action(self) -> Dict[str, ButtonAction]:
        """Create the actions associated with each menu button."""
        return {
            'start_game': StartGame(self._screen, self._engine),
            'instructions': Instractions(self._screen),
            'high_scores': Heighscores(self._screen, self._engine),
            'exit': Exit(self._screen),
        }


class PacmanGui:
    """Initialize Pygame and run the Pac-Man graphical interface."""

    def __init__(self, engine: GameEngine,
                 screen_size: Tuple[int, int]) -> None:
        """Initialize Pygame, the window, and the welcome message."""
        self._engine: GameEngine = engine
        self._screen_w, self._screen_h = screen_size
        pg.init()
        self._font1 = pg.font.SysFont(None, 200)
        self._font2 = pg.font.SysFont(None, 60)
        self._screen = self._creat_window()

        self.welc_msg = self._font1.render("welcome back", True, "white")
        self.welc_msg_center_pos = self.welc_msg.\
            get_rect(center=self._screen.get_rect().center)

    def _creat_window(self) -> pg.Surface:
        """Create and configure the game window."""
        screen: pg.Surface = pg.display.\
            set_mode((self._screen_w, self._screen_h))
        pg.display.set_caption("Pac-Man yousenna && aessabri")
        icon_path = PathFinder('assets/pacman_icon.png').absolute()
        icon_img = pg.image.load(icon_path)
        pg.display.set_icon(icon_img)
        return screen

    def _welcome_message(self, screen: pg.Surface) -> None:
        """Draw the welcome message and update the display."""
        screen.fill((2, 1, 36))
        screen.blit(self.welc_msg, self.welc_msg_center_pos)
        pg.display.update()

    def run(self) -> None:
        """Run the event, menu, and display-update loop."""
        screen = self._screen
        self._welcome_message(screen)
        tools = Tools(self._screen, self._engine)
        clock = pg.Clock()
        menu = GameMenu(tools.imgs_tools, tools.actions)

        exit_message = self._font2.render(
            "Press esc to Exit or close the game", True, "gray")
        screen_rect = exit_message.get_rect(
            center=self._screen.get_rect().center)

        run_game = True
        while run_game:
            dt = clock.tick(60) / 1000
            events = pg.event.get()
            for event in events:
                if event.type == pg.QUIT:
                    run_game = False
                if event.type == pg.KEYDOWN:
                    if event.key == pg.K_ESCAPE:
                        run_game = False
            menu.create_menu_screen(events, dt)
            self._screen.blit(exit_message, (screen_rect[0],
                                             self._screen_h - 50))

            pg.display.update()
        pg.quit()
