from typing import Dict, List

import pygame as pg

from .animated_png_frames import DrawImgsFrames
from .bottons import ButtonAction, StartGame, Heighscores
from backend import GameEngine, LoadConfig


class GameMenu:
    """Render the main menu and dispatch selected actions."""

    def __init__(self, tools: Dict[str, DrawImgsFrames],
                 actions: Dict[str, ButtonAction]) -> None:
        """Store the screen, menu images, and available actions."""
        self._tools = tools
        self.actions = actions
        self.button_clicked: bool = False
        self._create_new_engine = False

    def _render_background(self) -> None:
        """Draw the animated main-menu background."""
        self._tools['menu_background'].update_and_draw_frame()

    def _handel_mouse_event(self, events: List[pg.Event],
                            img: DrawImgsFrames,
                            action: ButtonAction) -> None:
        """Update a button's hover scale and record a click."""
        mouse_pos = pg.mouse.get_pos()
        img.scale = 1.3 if img.frame_rect.collidepoint(mouse_pos) else 1.0

        for event in events:
            if event.type == pg.MOUSEBUTTONDOWN:
                if event.button == 1:
                    if img.frame_rect.collidepoint(event.pos):
                        self.action: ButtonAction = action
                        self.button_clicked = True

    def _create_buttons(self, events: List[pg.Event]) -> None:
        """Draw the menu buttons and handle their mouse events."""
        self._tools['start_game'].update_and_draw_frame()
        self._tools['instructions'].update_and_draw_frame()
        self._tools['high_scores'].update_and_draw_frame()
        self._tools['exit'].update_and_draw_frame()
        self._handel_mouse_event(events, self._tools['start_game'],
                                 self.actions['start_game'])
        self._handel_mouse_event(events, self._tools['instructions'],
                                 self.actions['instructions'])
        self._handel_mouse_event(events, self._tools['high_scores'],
                                 self.actions['high_scores'])
        self._handel_mouse_event(events, self._tools['exit'],
                                 self.actions['exit'])

    def create_menu_screen(self, events: List[pg.Event], dt: float) -> None:
        """Draw the menu or update the action selected by the player."""
        if not self.button_clicked:
            self._render_background()
            self._create_buttons(events)
        elif isinstance(self.action, StartGame):
            config = LoadConfig().load_config()
            if self._create_new_engine:
                self.action.set_engine(GameEngine(config))
                self._create_new_engine = False
            self.action.run(events, dt)
            if self.action.back_to_menu:
                self.button_clicked = False
                self.action.back_to_menu = False
                self.action.game_screens.back_to_menu = False
                self._create_new_engine = True
            # if (self.action.engine.state == 'victory'
            #    or self.action.engine.state == 'game_over'):
            #     # self.action.back_to_menu = True
            #     self._create_new_engine = True
        else:
            self.action.run(events)
            if self.action.back_to_menu:
                self.button_clicked = False
                self.action.back_to_menu = False
                if isinstance(self.action, Heighscores):
                    self.action.read_file = True
