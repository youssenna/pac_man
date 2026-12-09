from typing import Tuple
import glob

import pygame as pg


class DrawImgsFrames:
    def __init__(self, folder: str, screen: pg.Surface,
                 animation_speed: int, expected_image_size: Tuple[int, int],
                 backround: bool = True, start_pos: Tuple[int, int] = (0, 0),
                 end_pos: Tuple[int, int] = (0, 0), mov_speed: int = 50,
                 button: bool = True):
        self.screen = screen
        self.animation_speed = animation_speed
        self.mov_speed = mov_speed
        self.img_w, self.img_h = expected_image_size
        self.x, self.y = start_pos
        self.target_x, self.target_y = end_pos
        self._background = backround
        self.frames = self._load_frames(folder)
        self.current_frame = 0
        self.anim_last_update = pg.time.get_ticks()
        self.pos_last_update = pg.time.get_ticks()

        self.frame_rect = self.frames[self.current_frame].\
            get_rect(topleft=(self.x, self.y))

        self.current_img: pg.Surface = self.frames[self.current_frame]
        self.img_original_size = self.current_img.get_size()
        self.button: bool = button
        self.scale: float = 1.0

    def _load_frames(self, folder_name: str):
        return [
            pg.transform.scale(pg.image.load(img).convert_alpha(),
                               (self.img_h, self.img_w))

            if not self._background else
            pg.transform.scale(pg.image.load(img).convert(),
                               (self.img_h, self.img_w))

            for img in sorted(glob.glob(folder_name + '/*.png'))
        ]

    def _update_frame(self):
        now = pg.time.get_ticks()
        if now - self.anim_last_update > self.animation_speed:
            self.current_frame = (self.current_frame + 1) % len(self.frames)
            self.anim_last_update = pg.time.get_ticks()

    def _frame_target_distance(self) -> Tuple[int, int]:
        target_x = 10 if self.x < self.target_x else -10
        target_y = 5 if self.y < self.target_y else -5
        return target_x, target_y

    def _update_position(self):
        now = pg.time.get_ticks()
        if now - self.pos_last_update > self.mov_speed:
            x_dist, y_dist = self._frame_target_distance()
            if self.x != self.target_x:
                self.x += x_dist
            if self.y != self.target_y:
                self.y += y_dist
            self.pos_last_update = pg.time.get_ticks()

    def update_and_draw_frame(self):
        self._update_frame()
        if self.button:
            self._update_position()
        img_w = self.img_w * self.scale
        img_h = self.img_h * self.scale

        self.current_img = pg.transform.\
            scale(self.frames[self.current_frame], (img_w, img_h))

        self.screen.blit(self.current_img, (self.x, self.y))
        self.frame_rect = self.current_img.get_rect(topleft=(self.x, self.y))

    def update_and_draw_frame_at_pos(self, x: int, y: int):
        self._update_frame()
        self.screen.blit(self.frames[self.current_frame], (x, y))


class DrawCharachter:
    def __init__(self, folder: str, animation_speed: int, ghost: bool = False,
                 frightended_folder: None | str = None,
                 eays_folder: None | str = None):
        self.animation_speed = animation_speed
        self.up_frames = self._load_frames(folder + '/up')
        self.down_frames = self._load_frames(folder + '/down')
        self.left_frames = self._load_frames(folder + '/left')
        self.right_frames = self._load_frames(folder + '/right')
        if ghost:

            self.frightended_up_frames = self.\
                _load_frames(frightended_folder + '/up')

            self.frightended_down_frames = self.\
                _load_frames(frightended_folder + '/down')

            self.frightended_left_frames = self.\
                _load_frames(frightended_folder + '/left')

            self.frightended_right_frames = self.\
                _load_frames(frightended_folder + '/right')

            self.scared_ghost_current_frame = 0

            self.eays_up_frames = self._load_frames(eays_folder + '/up')
            self.eays_down_frames = self._load_frames(eays_folder + '/down')
            self.eays_left_frames = self._load_frames(eays_folder + '/left')
            self.eays_right_frames = self._load_frames(eays_folder + '/right')
            self.eays_current_frame = 0

        self.frames_len = 1
        self.current_frame = 0

        self.anim_last_update = pg.time.get_ticks()

    def _load_frames(self, folder_name: str):
        return [
            pg.image.load(img).convert_alpha()
            for img in sorted(glob.glob(folder_name + '/*.png'))
        ]

    def _update_frame(self, ghost_State: None | str = None):
        now = pg.time.get_ticks()
        if now - self.anim_last_update > self.animation_speed:
            if ghost_State == 'scared':
                current = self.scared_ghost_current_frame + 1
                self.scared_ghost_current_frame = (current) % self.frames_len
            elif ghost_State == 'eaten':
                current = self.eays_current_frame + 1
                self.eays_current_frame = (current) % self.frames_len
            else:
                current = self.current_frame + 1
                self.current_frame = (current) % self.frames_len
            self.anim_last_update = pg.time.get_ticks()

    def update_and_draw_frame(self, screen: pg.Surface,
                              expected_image_size: Tuple[int, int],
                              position: Tuple[int, int],
                              direction: str, padding: Tuple[int, int],
                              ghost_State: None | str = None):
        x, y = expected_image_size
        x_padd, y_padd = padding
        image_size = (x - x_padd * 2, y - y_padd * 2)
        x_pos, y_pos = position
        if ghost_State == 'scared':
            if direction == 'W':
                curant_img = self.frightended_left_frames[
                    self.scared_ghost_current_frame]

                self.current_img = pg.transform.scale(curant_img, image_size)
                self.frames_len = len(self.frightended_left_frames)
            elif direction == 'S':
                curant_img = self.frightended_down_frames[
                    self.scared_ghost_current_frame]

                self.current_img = pg.transform.scale(curant_img, image_size)
                self.frames_len = len(self.frightended_down_frames)

            elif direction == 'N':
                curant_img = self.frightended_up_frames[
                    self.scared_ghost_current_frame]
                self.current_img = pg.transform.scale(curant_img, image_size)
                self.frames_len = len(self.frightended_up_frames)

            elif direction == 'E':
                curant_img = self.frightended_right_frames[
                    self.scared_ghost_current_frame]
                self.current_img = pg.transform.scale(curant_img, image_size)
                self.frames_len = len(self.frightended_right_frames)
        elif ghost_State == 'eaten':
            if direction == 'W':
                curant_img = self.eays_left_frames[self.eays_current_frame]
                self.current_img = pg.transform.scale(curant_img, image_size)
                self.frames_len = len(self.eays_left_frames)
            elif direction == 'S':
                curant_img = self.eays_down_frames[self.eays_current_frame]
                self.current_img = pg.transform.scale(curant_img, image_size)
                self.frames_len = len(self.frightended_down_frames)

            elif direction == 'N':
                curant_img = self.eays_up_frames[self.eays_current_frame]
                self.current_img = pg.transform.scale(curant_img, image_size)
                self.frames_len = len(self.eays_up_frames)

            elif direction == 'E':
                curant_img = self.eays_right_frames[self.eays_current_frame]
                self.current_img = pg.transform.scale(curant_img, image_size)
                self.frames_len = len(self.eays_right_frames)
        else:

            if direction == 'W':
                curant_img = self.left_frames[self.current_frame]
                self.current_img = pg.transform.scale(curant_img, image_size)
                self.frames_len = len(self.left_frames)
            elif direction == 'S':
                curant_img = self.down_frames[self.current_frame]
                self.current_img = pg.transform.scale(curant_img, image_size)
                self.frames_len = len(self.down_frames)

            elif direction == 'N':
                curant_img = self.up_frames[self.current_frame]
                self.current_img = pg.transform.scale(curant_img, image_size)
                self.frames_len = len(self.up_frames)

            elif direction == 'E':
                curant_img = self.right_frames[self.current_frame]
                self.current_img = pg.transform.scale(curant_img, image_size)
                self.frames_len = len(self.right_frames)
        self._update_frame(ghost_State)
        screen.blit(self.current_img, (x_pos + x_padd, y_pos + y_padd))


class DrawObject:
    '''this will draw object that's not have up, down,
    left and right position'''
    def __init__(self, folder: str, animation_speed: int):
        self.animation_speed = animation_speed
        self.frames = self._load_frames(folder)
        self.current_frame = 0
        self.anim_last_update = pg.time.get_ticks()

    def _load_frames(self, folder_name: str):
        return [
            pg.image.load(img).convert_alpha()
            for img in sorted(glob.glob(folder_name + '/*.png'))
        ]

    def _update_frame(self):
        now = pg.time.get_ticks()
        if now - self.anim_last_update > self.animation_speed:
            self.current_frame = (self.current_frame + 1) % len(self.frames)
            self.anim_last_update = pg.time.get_ticks()

    def update_and_draw_frame(self, screen: pg.Surface,
                              expected_image_size: Tuple[int, int],
                              position: Tuple[int, int],
                              padding: Tuple[int, int]):
        x, y = expected_image_size
        x_padd, y_padd = padding
        image_size = (x - x_padd * 2, y - y_padd * 2)
        x_pos, y_pos = position

        img = self.frames[self.current_frame]
        self.current_img = pg.transform.scale(img, image_size)
        self._update_frame()
        screen.blit(self.current_img, (x_pos + x_padd, y_pos + y_padd))
