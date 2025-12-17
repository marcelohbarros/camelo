# -*- coding: utf-8 -*-

import pygame as pg
from window import *
from game import game

def main():
    game.init()
    if game.initialized:
        while not game.closed:
            game.tick()
            game.handle_inputs()
            game.logic()
            game.draw()
    else:
        print("Error: Game failed to initialize")
    game.close()

if __name__ == '__main__':
    main()