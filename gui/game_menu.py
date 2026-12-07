from typing import Dict, List

import pygame as pg

from .animated_png_frames import DrawImgsFrames
from .bottons import ButtonAction, StartGame, Heighscores
from backend import GameEngine, LoadConfig


class GameMenu:
    def __init__(self, screen: pg.Surface, tools: Dict[str, DrawImgsFrames], actions: Dict[str, ButtonAction]):
        self._screen = screen
        self._tools = tools
        self.actions = actions
        self.button_clicked: bool = False
        self._create_new_engine = False
        
        
    
    def _render_background(self):
        self._tools['menu_background'].update_and_draw_frame()
        
    def _handel_mouse_event(self, events: List[pg.Event], img: DrawImgsFrames, action: ButtonAction):
        mouse_pos = pg.mouse.get_pos()
        img.scale = 1.3 if img.frame_rect.collidepoint(mouse_pos) else 1.0
                
        for event in events:
            if event.type == pg.MOUSEBUTTONDOWN:
                if event.button == 1:
                    if img.frame_rect.collidepoint(event.pos):
                        self.action: ButtonAction = action
                        self.button_clicked = True
    
    def _create_buttons(self, events: List[pg.Event]):
        self._tools['start_game'].update_and_draw_frame()
        self._tools['instructions'].update_and_draw_frame()
        self._tools['high_scores'].update_and_draw_frame()
        self._tools['exit'].update_and_draw_frame()
        self._handel_mouse_event(events, self._tools['start_game'], self.actions['start_game'])
        self._handel_mouse_event(events, self._tools['instructions'], self.actions['instructions'])
        self._handel_mouse_event(events, self._tools['high_scores'], self.actions['high_scores'])
        self._handel_mouse_event(events, self._tools['exit'], self.actions['exit'])
    
    def create_menu_screen(self, events: List[pg.Event], dt: float):
        if not self.button_clicked:
            self._render_background()
            # self._screen.blit(gif.blit_ready(), (0, 0))
            # self._screen.blit(pg.transform.scale(self._tools['gif_background'].blit_ready(), (1280, 800)))
            # self._tools['gif_background'].render(self._screen, (0, 0))
            self._create_buttons(events)
        elif isinstance(self.action, StartGame):
            config = LoadConfig().load_config()
            if self._create_new_engine:
                self.action.engine = GameEngine(config)
                self._create_new_engine = False
            # self.action.game_screens.player_name = ''
            # self.action.game_screens.final_score = 0
            self.action.run(events, dt, self._tools, self.action)
            if self.action.back_to_menu == True:
                self.button_clicked = False
                self.action.back_to_menu = False
                self.action.game_screens.back_to_menu = False
                self._create_new_engine = True
            if self.action.engine.state == 'vectory' or self.action.engine.state == 'game_over':
                self._create_new_engine = True
        else:
            self.action.run(events)
            if self.action.back_to_menu == True:
                self.button_clicked = False
                self.action.back_to_menu = False
                if isinstance(self.action, Heighscores):
                    self.action.read_file = True


