from typing import Tuple, Dict

import pygame as pg

from .animated_png_frames import DrawImgsFrames
from .bottons import StartGame, Heighscores, Instractions, Exit
from .game_menu import GameMenu
from backend import GameEngine


class Tools:
    def __init__(self, screen: pg.Surface, engine,):
        self._screen = screen
        self._engine = engine
        self.imgs_tools = self._get_imgs_tools(self._screen.get_size())
        self.actions = self._get_buttons_action()

    def _get_imgs_tools(self,
                        screen_size: Tuple[int, int]
                        ) -> Dict[str, DrawImgsFrames]:
        screen_w, screen_h = screen_size
        return {
            'menu_background': DrawImgsFrames('assets/backgrounds/main_menu',
                                              self._screen, 120,
                                              (screen_w, screen_h)),
            'start_game': DrawImgsFrames('assets/buttons/start_game',
                                         self._screen,  150, (220, 150),
                                         False, (0, 0), (400, 220), 10),
            'instructions': DrawImgsFrames('assets/buttons/instructions',
                                           self._screen, 150, (220, 150),
                                           False, (screen_w - 300, 0),
                                           (680, 220), 10),
            'high_scores': DrawImgsFrames('assets/buttons/high_scores',
                                          self._screen, 150, (220, 150),
                                          False, (0, screen_h - 200),
                                          (400, 380), 10),
            'exit': DrawImgsFrames('assets/buttons/exit', self._screen,
                                   150, (220, 150), False,
                                   (screen_w - 300, screen_h - 200),
                                   (680, 380), 10),
        }

    def _get_buttons_action(self):
        return {
            'start_game': StartGame(self._screen, self._engine),
            'instructions': Instractions(self._screen),
            'high_scores': Heighscores(self._screen, self._engine),
            'exit': Exit(self._screen),
        }


class PacmanGui:
    def __init__(self, engine: GameEngine,
                 screen_size: Tuple[int, int]) -> None:
        self._engine: GameEngine = engine
        self._screen_w, self._screen_h = screen_size
        pg.init()
        self._font1 = pg.font.SysFont(None, 200)
        self._screen = self._creat_window()
        self.now = pg.time.get_ticks()

        self.welc_msg = self._font1.render("welcome back", True, "white")
        self.welc_msg_center_pos = self.welc_msg.\
            get_rect(center=self._screen.get_rect().center)

    def _creat_window(self) -> pg.Surface:
        screen: pg.Surface = pg.display.\
            set_mode((self._screen_w, self._screen_h))
        pg.display.set_caption("Pac-Man yousenna && aessabri")
        icon_img = pg.image.load('assets/pacman_icon.png')
        pg.display.set_icon(icon_img)
        return screen

    def _welcome_message(self, screen: pg.Surface):
        screen.fill((2, 1, 36))
        screen.blit(self.welc_msg, self.welc_msg_center_pos)
        pg.display.update()

    def run(self):
        screen = self._screen
        self._welcome_message(screen)
        tools = Tools(self._screen, self._engine)
        clock = pg.Clock()
        menu = GameMenu(screen, tools.imgs_tools, tools.actions)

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

            pg.display.update()
        pg.quit()
