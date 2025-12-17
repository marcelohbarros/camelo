# -*- coding: utf-8 -*-

import abc

import pygame as pg
from window import GRID_SIZE, GREEN, BLUE, WIDTH, HEIGHT

# --- Player Properties ---
PLAYER_ACC = 0.5
PLAYER_FRICTION = -0.12
PLAYER_GRAVITY = 0.8
PLAYER_JUMP = 20


class Player(pg.sprite.Sprite):
    def __init__(self, game, x, y):
        super().__init__()
        self.game = game
        # Sized to fit the grid cell
        self.image = pg.Surface((GRID_SIZE, GRID_SIZE))
        self.image.fill(GREEN)
        self.rect = self.image.get_rect()
        
        self.pos = pg.math.Vector2(x, y)
        self.vel = pg.math.Vector2(0, 0)
        self.acc = pg.math.Vector2(0, 0)

    def jump(self, platforms):
        # Jump only if standing on a platform
        self.rect.y += 1
        hits = pg.sprite.spritecollide(self, platforms, False)
        self.rect.y -= 1
        if hits:
            self.vel.y = -PLAYER_JUMP

    def handle_inputs(self, events, platforms):
        for event in events:
            if event.type == pg.KEYDOWN and event.key == pg.K_SPACE:
                self.jump(platforms)

        keys = pg.key.get_pressed()
        if keys[pg.K_LEFT]:
            self.acc.x = -PLAYER_ACC
        if keys[pg.K_RIGHT]:
            self.acc.x = PLAYER_ACC

    def update(self, events, platforms):
        self.acc = pg.math.Vector2(0, PLAYER_GRAVITY)
        self.handle_inputs(events, platforms)

        # Apply friction
        self.acc.x += self.vel.x * PLAYER_FRICTION

        # Equations of motion
        self.vel.x += self.acc.x
        self.pos.x += self.vel.x + 0.5 * self.acc.x        

        self.vel.y += self.acc.y
        self.pos.y += self.vel.y + 0.5 * self.acc.y

        self.handle_collisions(platforms)
        
        # Level boundaries check
        if self.pos.x - self.rect.width / 2 < 0:
            self.pos.x = self.rect.width / 2
            self.vel.x = 0
        
        # The player's position is relative to the screen, so we need to check against the camera
        if self.game.state.camera_x + self.pos.x + self.rect.width / 2 > self.game.state.level_width:
            self.pos.x = self.game.state.level_width - self.game.state.camera_x - self.rect.width / 2
            self.vel.x = 0

    def handle_collisions(self, platforms):
        # Horizontal collision
        self.rect.centerx = self.pos.x
        hits = pg.sprite.spritecollide(self, platforms, False)
        if hits:
            if self.vel.x > 0:
                self.pos.x = hits[0].rect.left - self.rect.width / 2
            if self.vel.x < 0:
                self.pos.x = hits[0].rect.right + self.rect.width / 2
            self.vel.x = 0
            self.rect.centerx = self.pos.x

        # Vertical collision
        self.rect.midbottom = self.pos
        hits = pg.sprite.spritecollide(self, platforms, False)
        if hits:
            if self.vel.y > 0: # Falling down
                self.pos.y = hits[0].rect.top
                self.vel.y = 0
            elif self.vel.y < 0: # Jumping up
                self.pos.y = hits[0].rect.bottom + self.rect.height
                self.vel.y = 0
            self.rect.midbottom = self.pos


class Platform(pg.sprite.Sprite):
    def __init__(self, x, y, w, h):
        super().__init__()
        self.image = pg.Surface((w, h))
        self.image.fill(BLUE)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
