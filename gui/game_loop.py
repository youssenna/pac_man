from typing import List, Tuple, Self, Dict

import pygame as pg
import gif_pygame as gif_pg

from .game_info import GameInfo
from .animated_png_frames import DrawImgsFrames
from .bottons import ButtonAction, StartGame, Heighscores, Instractions, Exit
from .game_menu import GameMenu
from backend import GameEngine

class Tools:
    def __init__(self, screen: pg.Surface, engine,):
        self._screen = screen
        self._engine = engine
        self.imgs_tools = self._get_imgs_tools(self._screen.get_size())
        self.actions = self._get_buttons_action()

    def _get_imgs_tools(self, screen_size: Tuple[int, int]) -> Dict[str, DrawImgsFrames]:
        screen_w, screen_h = screen_size
        return {
            # 'menu_background': DrawImgsFrames('assets/backgrounds/tst', screen, 10, (self.game_info._screen_w, self.game_info._screen_h)),
            'maze_background': DrawImgsFrames('assets/backgrounds/maze_background', self._screen, 200, (screen_w, screen_h)),
            'start_game': DrawImgsFrames('assets/buttons/start_game', self._screen,  150, (300, 200), False, (0, 0), (300, 140), 10),
            'instructions': DrawImgsFrames('assets/buttons/instructions', self._screen, 150, (300, 200), False, (screen_w - 300, 0), (650, 140), 10),
            'high_scores': DrawImgsFrames('assets/buttons/high_scores', self._screen, 150, (300, 200), False, (0, screen_h - 200),(300, 370), 10),
            'exit': DrawImgsFrames('assets/buttons/exit', self._screen, 150, (300, 200), False, (screen_w - 300, screen_h - 200), (650, 370), 10),
            'gif_background': gif_pg.load("assets/background2.gif")
        }
        
    def _get_buttons_action(self):
        return {
            'start_game': StartGame(self._screen, self.imgs_tools['maze_background'], self._engine),
            'instructions': Instractions(self._screen, self.imgs_tools['maze_background']),
            'high_scores': Heighscores(self._screen, self.imgs_tools['maze_background'], self._engine),
            'exit': Exit(self._screen, self.imgs_tools['maze_background']),
        }

class PacmanGui:
    def __init__(self, engine: GameEngine, screen_size: Tuple[int, int]) -> None:
        self._engine: GameEngine  = engine
        self._screen_w, self._screen_h = screen_size
        pg.init()
        self._font1 = pg.font.SysFont(None, 100)
        self._screen = self._creat_window()
        
    def _creat_window(self) -> pg.Surface:
        screen: pg.Surface = pg.display.set_mode((self._screen_w, self._screen_h))
        pg.display.set_caption("Pac-Man yousenna && aessabri")
        icon_img = pg.image.load('assets/pacman_icon.png')
        pg.display.set_icon(icon_img)
        return screen
    
    
    def _get_buttons_action(self, tools: Dict[str, DrawImgsFrames]):
        return {
            'start_game': StartGame(self._screen, tools['maze_background'], self._engine),
            'instructions': Instractions(self._screen, tools['maze_background']),
            'high_scores': Heighscores(self._screen, tools['maze_background']),
            'exit': Exit(self._screen, tools['maze_background']),
        }
 
    
    def _welcome_message(self, screen):
        screen.fill('yellow')
        text = self._font1.render("welcome back", True, "white", 'red')
        screen.blit(text, (400, 300))
        pg.display.update()

    def run(self):
        screen = self._screen
        self._welcome_message(screen)
        tools = Tools(self._screen, self._engine)
        clock = pg.Clock()
        # frames_tool = tools.get_imgs_tools(self._screen_w, self._screen_h)
        # actions: Dict[str, ButtonAction] = self._get_buttons_action(frames_tool)
        menu = GameMenu(screen, tools.imgs_tools, tools.actions)

        run_game = True
        while run_game:
            dt = clock.tick(60) / 1000
            events = pg.event.get()
            

            for event in events:
                if event.type == pg.QUIT:
                    run_game = False
            menu.create_menu_screen(events, dt)

            pg.display.update()
        pg.quit()
    
