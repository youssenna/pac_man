from abc import ABC, abstractmethod
from typing import List, Tuple, Self, Dict

from .animated_png_frames import DrawImgsFrames, DrawCharachter, DrawObject
from .customed_maze import OptimazedMaze, Cell
from .characters import Player, Ghost, Pallet
from .game_info import GameInfo

from backend import GameEngine, LevelConfig
import pygame as pg
import gif_pygame as gif_pg
import json


from mazegenerator import MazeGenerator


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
      
      

       
class Game:
    def __init__(self, screen: pg.Surface, engine: GameEngine,
                 player: DrawCharachter, ghosts: List[DrawCharachter],
                 pacgums: DrawObject, super_pacgums: DrawObject):
        self._screen = screen
        self._engine = engine
        self.maze_screen_x = 64
        self.maze_screen_y = 65
        self.maze_screen_w = 840
        self.maze_screen_h = 520
        self.maze_screen_pos = self.maze_screen_x, self.maze_screen_y
        self.maze_screen_size = self.maze_screen_w, self.maze_screen_h
        self.maze_screen = pg.Surface((self.maze_screen_w, self.maze_screen_h))
        
        self.menu_screen_x = 955
        self.menu_screen_y = 65
        self.menu_screen_w = 280
        self.menu_screen_h = 520
        self.menu_screen_pos = self.menu_screen_x, self.menu_screen_y
        self.menu_screen_size = self.menu_screen_w, self.menu_screen_h
        self.menu_screen = pg.Surface((self.menu_screen_w, self.menu_screen_h))
        
        self.maze_background_w, self.maze_background_h = 0, 0
        self.menu_background_w, self.menu_background_h = 0, 0
        
        self.maze_background_color = (0, 0, 70)
        self.menu_background_color = (110, 0, 70)

        self.maze_rect = self._get_rect(0, 0, 0, 0)
        self.menu_rect = self._get_rect(0, 0, 0, 0)
        
        self.create_new_maze = True
        self.palyer = player
        self.ghosts = ghosts
        self.pacgums = pacgums
        self.super_pacgums = super_pacgums
        
        self._font1 = pg.font.SysFont(None, 30)
        self._font2 = pg.font.SysFont(None, 100)
        self._font3 = pg.font.SysFont(None, 150)
        self.pause_message = 'PAUSE'
        self.back_to_menu: bool = False
        
        self.transparansy_maze_screen = pg.Surface((self.maze_screen.get_size()), pg.SRCALPHA)
        self.transparansy_maze_screen.fill((0, 0, 0, 50))
        self.display_maze_transparansy_screen = False
        
        self.transparansy_main_screen = pg.Surface((self._screen.get_size()), pg.SRCALPHA)
        self.transparansy_main_screen.fill((0, 0, 0, 150))
        self.display_main_transparansy_screen = False
        
        self.player_name = ''
        self.final_score = 0
        self.hightscoor_file = self._engine.config.highscore_filename
        try:
            with open(self.hightscoor_file, 'r', encoding='utf-8') as res:
            # print('fuck you', res.read())
                try:
                    self.game_data: Dict[str, str] = json.load(res)
                except json.decoder.JSONDecodeError:
                    self.game_data = {}
        except FileNotFoundError:
            raise FileNotFoundError(f'please make sure the existance of "{self.hightscoor_file}" file')
        except PermissionError:
            raise PermissionError(f'please make sure the "{self.hightscoor_file}" file has the right premessions')
        
        
    def _get_rect(self, x, y, w, h) -> pg.Rect:
        return pg.Rect(x, y, w, h)
    
    def update_maze_background(self, dt: float):
        self.maze_background_w = min(
            self.maze_background_w + 2000 * dt,
            self.maze_screen_w - 40
        )

        self.maze_background_h = min(
            self.maze_background_h + 1000 * dt,
            self.maze_screen_h - 20
        )

        self.maze_rect = self._get_rect(20, 10, self.maze_background_w, self.maze_background_h)

    def update_menu_background(self, dt: float):
        self.menu_background_w = min(
            self.menu_background_w + 500 * dt,
            self.menu_screen_w - 20
        )
        self.menu_background_h = min(
            self.menu_background_h + 1000 * dt,
            self.menu_screen_h - 20
        )

        self.menu_rect = self._get_rect(10, 10, self.menu_background_w, self.menu_background_h)
        
    def draw_maze_background(self):
        pg.draw.rect(self.maze_screen, self.maze_background_color, self.maze_rect, 0, 20)

    def draw_menu_background(self):
        pg.draw.rect(self.menu_screen, self.menu_background_color, self.menu_rect, 0, 20)
        
    def reset_background_animation(self):
        self.maze_background_w = 0
        self.maze_background_h = 0
        self.menu_background_w = 0
        self.menu_background_h = 0
        
    def get_optomized_maze(self, cell_volume_w: float, cell_volume_h: float,
                           x_dep: int, y_dep: int) -> List[List[Cell]]:
        maze = self._engine.level.maze.maze
        maze_obj: OptimazedMaze = OptimazedMaze(maze, cell_volume_w,
                                                cell_volume_h, x_dep, y_dep)
        return maze_obj.maze

    
    

    def draw_super_pacgums(self):
        for (x, y) in self._engine.level.super_pacgums:
            image_size = self.cell_volume_w, self.cell_volume_h
            x_pos = x * self.cell_volume_w + 40
            y_pos = y * self.cell_volume_h + 30
            x_padding = self.cell_volume_w // 8
            y_padding = self.cell_volume_h // 8
            self.super_pacgums.update_and_draw_frame(self.maze_screen, image_size,
                                            (x_pos, y_pos), (x_padding, y_padding))

    def draw_pacgums(self):
        for (x, y) in self._engine.level.pacgums:
            image_size = self.cell_volume_w, self.cell_volume_h
            x_pos = x * self.cell_volume_w + 40
            y_pos = y * self.cell_volume_h + 30
            x_padding = self.cell_volume_w // 8
            y_padding = self.cell_volume_h // 8
            self.pacgums.update_and_draw_frame(self.maze_screen, image_size,
                                            (x_pos, y_pos), (x_padding, y_padding))
        
    def render_maze(self):
        self.width = self._engine.level_config.width
        self.height = self._engine.level_config.height
        # self.width = 30
        # self.height = 20
        self.cell_volume_w = (self.maze_screen_w - 80) / self.width
        self.cell_volume_h = (self.maze_screen_h - 60) / self.height
        if self.create_new_maze:
            self.maze: List[List[Cell]] = self.get_optomized_maze(self.cell_volume_w,
                                                                  self.cell_volume_h,
                                                                  x_dep=40,
                                                                  y_dep=30)
            
            self.create_new_maze= False
        walls_out_color = (0, 200, 255, 60)
        closed_cell_color = (20, 40, 160)
        for raw in self.maze:
            for cell in raw:
                # self.draw_pacgums(y_index, x_index)
                # print(x_index, y_index)
                # cell.cell_volume_w = cell_volume_w
                # cell.cell_volume_h = cell_volume_h
                if (cell.top_wall() and cell.buttom_wall() and cell.right_wall() and cell.left_wall()):
                    pg.draw.rect(self.maze_screen, closed_cell_color, pg.Rect(cell.x_pos, cell.y_pos, cell.cell_volume_w, cell.cell_volume_h))
                if cell.top_wall():
                    s, e = cell.top_wall_pos
                    s_x, s_y  = s
                    e_x, e_y = e
                    pg.draw.line(self.maze_screen, walls_out_color, (s_x, s_y), (e_x, e_y), 5)
                if cell.buttom_wall():
                    
                    s, e = cell.buttom_wall_pos
                    s_x, s_y  = s
                    e_x, e_y = e
                    
                    pg.draw.line(self.maze_screen, walls_out_color, (s_x, s_y), (e_x, e_y), 5)
                if cell.right_wall():
                    s, e = cell.right_wall_pos
                    s_x, s_y  = s
                    e_x, e_y = e
                    pg.draw.line(self.maze_screen, walls_out_color, (s_x, s_y), (e_x, e_y), 5)
                if cell.left_wall():
                    s, e = cell.left_wall_pos
                    s_x, s_y  = s
                    e_x, e_y = e
                    pg.draw.line(self.maze_screen, walls_out_color, (s_x, s_y), (e_x, e_y), 5)
        
        
        
    def draw_charachters(self):
        player_x = self._engine.get_visual_position()[0] * self.cell_volume_w + 40
        player_y = self._engine.get_visual_position()[1] * self.cell_volume_h + 30
        direction = self._engine.level.player.direction
        x_padding = self.cell_volume_w // 8
        y_padding = self.cell_volume_h // 8
        self.palyer.update_and_draw_frame(self.maze_screen,
                                          (self.cell_volume_w, self.cell_volume_h),
                                          (player_x, player_y), direction,
                                          (x_padding, y_padding))
        for ghost, draw_obj in zip(self._engine.level.ghosts, self.ghosts):
            print(ghost.state)
            ghost_x = self._engine.get_ghost_visual_position(ghost)[0] * self.cell_volume_w + 40
            ghost_y = self._engine.get_ghost_visual_position(ghost)[1] * self.cell_volume_h + 30
            draw_obj.update_and_draw_frame(self.maze_screen,
                                          (self.cell_volume_w, self.cell_volume_h),
                                          (ghost_x, ghost_y), ghost.direction,
                                          (x_padding, y_padding), ghost.state)
        # player = Player(self.maze_screen,)
        
    def input(self, events: List[pg.Event]):
        direction = 'non'
        for event in events:
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_DOWN or event.type == pg.K_s:
                    direction = 'S'
                elif event.key == pg.K_UP or event.type == pg.K_w:
                    direction = 'N'
                elif event.key == pg.K_RIGHT or event.type == pg.K_d:
                    direction = 'E'
                elif event.key == pg.K_LEFT or event.type == pg.K_a:
                    direction = 'W'
                if event.key == pg.K_p:
                    if self._engine.state == 'paused':
                        self.display_maze_transparansy_screen = True
                        self.pause_message = 'RESUME'
                    else:
                        self.display_maze_transparansy_screen = False
                        self.pause_message = 'PAUSE'
                    self._engine.toggle_pause()
                else:
                    print(event.unicode)
                    
        
        return direction

    def pause_menu(self, events: pg.Event, dt: float, tools: Dict[str, DrawImgsFrames], actions: Dict[str, ButtonAction]):
        botton_color = (201, 0, 154)
        botton_border_color = (170, 83, 0)
        pause_rect = pg.Rect(40, 230, self.menu_screen_w * 70 / 100 , 100)
        menu_rect = pg.Rect(40, 370, (self.menu_screen_w * 70) / 100 , 100)
        pg.draw.rect(self.menu_screen, botton_color, pause_rect, 0, 40)
        pg.draw.rect(self.menu_screen, botton_border_color, pause_rect, 5, 40)
        pg.draw.rect(self.menu_screen, botton_color, menu_rect, 0, 40)
        pg.draw.rect(self.menu_screen, botton_border_color, menu_rect, 5, 40)
        if self._engine.state == 'playing' or self._engine.state == 'paused':
            for event in events:
                if event.type == pg.MOUSEBUTTONDOWN:
                    mouse_x, mouse_y = event.pos
                    # i need to find mouse position because the bottons is
                    # not inside main surface.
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
                if event.type == pg.KEYDOWN:
                    if event.key == pg.K_m:
                        self.back_to_menu = True
        
        pause_text = self._font1.render(self.pause_message, True, "red")
        menu_text = self._font1.render('MENU', True, 'red')
        pause_text_rect = pause_text.get_rect(center=pause_rect.center)
        menu_text_rect = menu_text.get_rect(center=menu_rect.center)
        
        self.menu_screen.blit(pause_text, pause_text_rect)
        self.menu_screen.blit(menu_text, menu_text_rect)
        
        
    def game_HUD(self, events: pg.Event,dt: float, tools: Dict[str, DrawImgsFrames], actions: Dict[str, ButtonAction]):
        score = self._engine.player.score
        lives = self._engine.player.lives
        level = self._engine.level_index + 1
        
        time = int(self._engine.level.timer.level_max_time - self._engine.level.timer.passed)
        score_text = self._font1.render(f'Current Score: +{score}', True, 'white')
        lives_text = self._font1.render(f'Remaining lives: {lives}', True, 'white')
        level_text = self._font1.render(f'Current level: {level}', True, 'white')
        time_text = self._font1.render(f'Remaining time: {time}', False, 'white')
        
        self.menu_screen.blit(score_text, (40, 50))
        self.menu_screen.blit(lives_text, (40, 90))
        self.menu_screen.blit(level_text, (40, 130))
        self.menu_screen.blit(time_text, (40, 170))
        
        self.pause_menu(events, dt, tools, actions)
    # def pause_boutton(self):
    #     if pg
    
    def show_vectory_screen(self, events: List[pg.Event], vectory: bool = False):
        self.display_main_transparansy_screen = True
        self._screen.blit(self.transparansy_main_screen)
        message = 'YOU WON' if vectory else 'YOU LOSE'
        message_color = 'green' if vectory else 'red'
        
        lose_mess = self._font2.render(message, True, message_color)
        final_score = self._font2.render(f'Final score: {self._engine.player.score}', True, 'white')
        name_mess = self._font2.render('ENTER YOUR NAME: ', True, 'yellow')
        player_name = self._font2.render(self.player_name, True, 'green')
        game_overt_message = self._font3.render('Game Over', True, message_color)
        
        score_rect = final_score.get_rect(center=self._screen.get_rect().center)
        lose_rect = lose_mess.get_rect(center=self._screen.get_rect().center)
        mess_name_rect = name_mess.get_rect(center=self._screen.get_rect().center)
        name_rect = player_name.get_rect(center=self._screen.get_rect().center)
        game_over_rect = game_overt_message.get_rect(center=self._screen.get_rect().center)
        
        self._screen.blit(lose_mess, (lose_rect[0], 100))
        self._screen.blit(final_score, (score_rect[0], 200))
        self._screen.blit(name_mess, (mess_name_rect[0], 300))
        self._screen.blit(game_overt_message, (game_over_rect[0], 550))
        for event in events:
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_BACKSPACE:
                    if self.player_name:
                        self.player_name = self.player_name[:-1]
                elif (event.key == pg.K_RETURN or event.key == pg.K_KP_ENTER) and len(self.player_name) >= 3:
                    # i need to save informations in the file
                    
                    self.game_data[self.player_name] = self._engine.player.score
                    with open(self.hightscoor_file, 'w', encoding='utf-8') as res:
                        json.dump(self.game_data, res, indent=4)
                    self.back_to_menu = True
                else:
                    input_ : str = event.unicode
                    if (input_.isalnum() or input_ == ' ') and len(self.player_name) < 10:

                        self.player_name += event.unicode
                    
        self._screen.blit(player_name, (name_rect[0], 400))

    def blit_screens(self, screen: pg.Surface, dt: float, events: pg.Event, tools: Dict[str, DrawImgsFrames], actions: Dict[str, ButtonAction]):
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
            self.maze_screen.blit(self.transparansy_maze_screen, (0,0))
            # player lose
            
        self.game_HUD(events, dt, tools, actions)
        # self.pause_boutton()
        self._engine.handle_input(self.input(events))
        self._engine.update(dt)
        
        # print(self._engine.level.pacgums)
        screen.blit(self.maze_screen, self.maze_screen_pos)
        screen.blit(self.menu_screen, self.menu_screen_pos)

        if self._engine.state == 'victory':
            self.show_vectory_screen(events, vectory=True)

        if self._engine.state == 'game_over':
            self.show_vectory_screen(events)
        
        
 
class StartGame(ButtonAction):
    
    def __init__(self, screen, engine: GameEngine):
        super().__init__(screen)
        self.player = DrawCharachter('assets/pacman_sprites/pacman', 100)
        self.pacgums = DrawObject('assets/pacman_sprites/pellets/normal_pallet', 250)
        self.super_pacgums = DrawObject('assets/pacman_sprites/pellets/super_pallet', 250)
        self.engine = engine
        
        self.ghosts = self._load_ghosts()
        self.game_screens = Game(self.screen, self.engine, self.player, self.ghosts, self.pacgums, self.super_pacgums)
        self.generate_new_maze = False
        self.back_to_menu = False

    def _load_ghosts(self):
        return [
            DrawCharachter('assets/pacman_sprites/ghosts/red', 100, ghost=True,
                           frightended_folder='assets/pacman_sprites/frightened_ghost',
                           eays_folder='assets/ghost_eyes'),
            DrawCharachter('assets/pacman_sprites/ghosts/green', 100, ghost=True,
                           frightended_folder='assets/pacman_sprites/frightened_ghost',
                           eays_folder='assets/ghost_eyes'),
            DrawCharachter('assets/pacman_sprites/ghosts/orange', 100, ghost=True,
                           frightended_folder='assets/pacman_sprites/frightened_ghost',
                           eays_folder='assets/ghost_eyes'),
            DrawCharachter('assets/pacman_sprites/ghosts/pink', 100, ghost=True,
                           frightended_folder='assets/pacman_sprites/frightened_ghost',
                           eays_folder='assets/ghost_eyes')
        ]
    
    def run(self, events: List[pg.Event], dt: float, tools: Dict[str, DrawImgsFrames], actions: Dict[str, ButtonAction]):
        self.screen.fill(self._screen_color)
        self.game_screens.blit_screens(self.screen, dt, events, tools, actions)
        if self.game_screens.back_to_menu == True:
            self.back_to_menu = True
            self.game_screens._engine = self.engine
        # if self.back_to_menu == False:
        #     self.game_screens.back_to_menu = False
    
class Heighscores(ButtonAction):
    def __init__(self, screen, engine: GameEngine):
        super().__init__(screen)
        self._engine = engine
        self.hightscoor_file = self._engine.config.highscore_filename
        self.read_file = True
        self.top_players: List[pg.Surface] = []
        self.title = 'back to main menu by clicking on [m] key'
        self.title_text = self._font0.render(self.title, True, 'white')
        self.title_rect = self.title_text.get_rect(center=self.screen.get_rect().center)
        self.start_y = 20
        self.players_start_y = 60
        self.padding = 50
            
            
    def show_heighscores(self, events: List[pg.Event]):
        # print(self.sorted_data)
        if self.read_file:
            print('fuck you')
            with open(self.hightscoor_file, 'r', encoding='utf-8') as data_file:
                
                self.data: Dict[str, str] = json.load(data_file)
            self.sorted_data = sorted(self.data, key=lambda x: self.data[x], reverse=True)
            self.read_file = False
            self.top_players = []
            y_pos = self.players_start_y
            for index, player in enumerate(self.sorted_data):
                if index >= 10:
                    break
                text = f'{index+1}. {player} - {self.data[player]} pts'
                player_text = self._font1.render(text, True, 'yellow')
                y_pos += self.padding
                text_pos = player_text.get_rect(center=self.screen.get_rect().center)[0], y_pos
                self.top_players.append((player_text, text_pos))
        self.screen.fill(self._screen_color)
        self.screen.blit(self.title_text, (self.title_rect[0], self.start_y))
        for player, pos in self.top_players:
            self.screen.blit(player, pos)
        for event in events:
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_m:
                    self.back_to_menu = True
        
        # exit(0)
        
        
    def run(self, events: List[pg.Event]):
        self.show_heighscores(events)
    
class Instractions(ButtonAction):
    def __init__(self, screen):
        super().__init__(screen)
        title1 = 'Welcome in yousenna&aessabry pacman game, press [n] to show'
        title2 = ' instractions and [m] if you want back to main menu'
        self.text1 = self._font1.render(title1, True, 'green')
        self.text2 = self._font1.render(title2, True, 'green')
        self.text1_rect = self.text1.get_rect(center=self.screen.get_rect().center)
        self.text2_rect = self.text2.get_rect(center=self.screen.get_rect().center)
        self._y_pos = 200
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
            ins_pos = ins.get_rect(center=self.screen.get_rect().center)[0], self._y_pos
            self._y_pos += self.padding
            surface.append((ins, ins_pos))
        return surface
        
    def show_instractions(self, events: List[pg.Event]):
        self.screen.fill(self._screen_color)
        self.screen.blit(self.text1, (self.text1_rect[0], 100))
        self.screen.blit(self.text2, (self.text2_rect[0], 150))
        for event in events:
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_n:
                    if self._instraction_index < len(self._instractions):
                        self.blit_instractions_index.append(self._instraction_index)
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
        self.text = self._font0.render('ARE YOU SURE YOU WANT TO EXIT (Y/N)', True, 'white')
        self.text_rect = self.text.get_rect(center=self.screen.get_rect().center)
        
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
