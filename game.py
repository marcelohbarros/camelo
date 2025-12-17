# -*- coding: utf-8 -*-

import abc
import pygame as pg
from window import *
from elements import Player
from level import Level


class GameObject(abc.ABC):
    @abc.abstractmethod
    def handle_inputs(self, events):
        pass

    @abc.abstractmethod
    def logic(self):
        pass

    @abc.abstractmethod
    def draw(self):
        pass


class Game(GameObject):
    def __init__(self):
        self.screen = None
        self.clock = None
        self.font_name = None
        self.state = None
        self.initialized = False
        self.closed = False

    def init(self):
        pg.init()
        pg.mixer.init()
        self.screen = pg.display.set_mode((WIDTH, HEIGHT))
        pg.display.set_caption(TITLE)
        self.clock = pg.time.Clock()
        self.initialized = True
        self.font_name = pg.font.match_font(FONT_NAME)
        self.state = Menu(self)

    def change_state(self, new_state):
        self.state = new_state

    def tick(self):
        self.clock.tick(FPS)

    def handle_inputs(self):
        events = pg.event.get()
        self.state.handle_inputs(events)

    def logic(self):
        self.state.logic()

    def draw(self):
        self.state.draw()
        pg.display.flip()

    def close(self):
        pg.quit()


class State(abc.ABC):
    @abc.abstractmethod
    def __init__(self, game):
        self.game = game

    @abc.abstractmethod
    def handle_inputs(self, events):
        pass

    @abc.abstractmethod
    def logic(self):
        pass

    @abc.abstractmethod
    def draw(self):
        pass

    def _draw_text(self, text, size, color, x, y):
        font = pg.font.Font(game.font_name, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.midtop = (x, y)
        game.screen.blit(text_surface, text_rect)


class Menu(State):
    def __init__(self, game):
        super().__init__(game)

    def handle_inputs(self, events):
        for event in events:
            if event.type == pg.QUIT:
                self.game.closed = True
            if event.type == pg.KEYUP:
                self.game.change_state(LevelState(self.game))

    def logic(self):
        pass

    def draw(self):
        self.game.screen.fill(BLACK)
        self._draw_text(TITLE, 48, WHITE, WIDTH / 2, HEIGHT / 4)
        self._draw_text("Press any key to start", 22, WHITE, WIDTH / 2, HEIGHT * 3 / 4)
        self._draw_text("Arrow keys to move, Space to jump", 22, WHITE, WIDTH / 2, HEIGHT / 2)


class LevelState(State):
    def __init__(self, game):
        super().__init__(game)
        level = Level(self.game, '1.txt')
        level.load()

        self.all_sprites = level.all_sprites
        self.platforms = level.platforms
        self.player = level.player
        self.level_width = level.width
        self.level_height = level.height
        self.camera_x = 0

        # Center camera on player at the start
        initial_offset = self.player.pos.x - (WIDTH / 2)
        initial_offset = max(0, min(initial_offset, self.level_width - WIDTH))
        
        self.player.pos.x -= initial_offset
        for platform in self.platforms:
            platform.rect.x -= initial_offset
        self.camera_x = initial_offset

    def handle_inputs(self, events):
        for event in events:
            if event.type == pg.QUIT:
                self.game.closed = True
        self.all_sprites.update(events, self.platforms)

    def logic(self):
        # Camera logic: scroll the world
        if self.player.rect.right >= WIDTH * 0.6:  # if player is past 60% of the screen
            if self.camera_x + WIDTH < self.level_width:
                scroll_speed = max(abs(self.player.vel.x), 2)
                self.player.pos.x -= scroll_speed
                self.camera_x += scroll_speed
                for sprite in self.all_sprites:
                    if sprite != self.player:
                        sprite.rect.x -= scroll_speed

        if self.player.rect.left <= WIDTH * 0.4:  # if player is before 40% of the screen
            if self.camera_x > 0:
                scroll_speed = max(abs(self.player.vel.x), 2)
                self.player.pos.x += scroll_speed
                self.camera_x -= scroll_speed
                for sprite in self.all_sprites:
                    if sprite != self.player:
                        sprite.rect.x += scroll_speed

        # Player death
        if self.player.rect.top > HEIGHT:
            self.game.change_state(GameOver(self.game))

    def draw(self):
        self.game.screen.fill(LIGHT_BLUE)
        self.all_sprites.draw(self.game.screen)


class GameOver(State):
    def __init__(self, game):
        super().__init__(game)

    def handle_inputs(self, events):
        for event in events:
            if event.type == pg.QUIT:
                self.game.closed = True
            if event.type == pg.KEYUP:
                self.game.change_state(LevelState(self.game))

    def logic(self):
        pass

    def draw(self):
        self.game.screen.fill(BLACK)
        self._draw_text("GAME OVER", 48, RED, WIDTH / 2, HEIGHT / 4)
        self._draw_text("Press any key to play again", 22, WHITE, WIDTH / 2, HEIGHT * 3 / 4)


game = Game()
