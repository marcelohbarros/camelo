import os
import pygame as pg
from window import GRID_SIZE
from elements import Block, Platform, Player
from game import *

class Level:
    def __init__(self, file_name):
        self.layout = []
        self.blocks = pg.sprite.Group()
        self.platforms = pg.sprite.Group()
        self.all_sprites = pg.sprite.Group()
        self.player = None
        
        script_dir = os.path.dirname(os.path.abspath(__file__))
        level_path = os.path.join(script_dir, 'level', file_name)
        
        with open(level_path, 'r') as f:
            self.layout = [line.rstrip('\n\r') for line in f]
        
        self.width = max(map(len, self.layout)) * GRID_SIZE
        self.height = len(self.layout) * GRID_SIZE

    def load(self):
        player_pos_x, player_pos_y = 0, 0
        for row_index, row in enumerate(self.layout):
            for col_index, tile in enumerate(row):
                if tile == 'B':
                    b = Block(col_index * GRID_SIZE, row_index * GRID_SIZE, GRID_SIZE, GRID_SIZE)
                    self.all_sprites.add(b)
                    self.blocks.add(b)
                elif tile == 'P':
                    p = Platform(col_index * GRID_SIZE, row_index * GRID_SIZE, GRID_SIZE, GRID_SIZE/4)
                    self.all_sprites.add(p)
                    self.platforms.add(p)
                elif tile == '@':
                    player_pos_x = col_index * GRID_SIZE + (GRID_SIZE / 2)
                    player_pos_y = row_index * GRID_SIZE + GRID_SIZE
        
        self.player = Player(player_pos_x, player_pos_y)
        self.all_sprites.add(self.player)