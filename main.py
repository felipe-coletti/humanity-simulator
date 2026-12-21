import sys
from pathlib import Path

# Modules import each other from src/ (e.g. `from simulation.world import World`).
sys.path.insert(0, str(Path(__file__).resolve().parent / 'src'))

import pygame

from game import Game


def main():
    pygame.init()

    game = Game()
    game.run()

    pygame.quit()


if __name__ == '__main__':
    main()
