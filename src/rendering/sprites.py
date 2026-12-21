from functools import lru_cache
from pathlib import Path

import pygame

from settings import TILE_SIZE, WATER_FRAMES
from simulation.world import GROWTH, ResourceKind, Terrain


SPRITES_DIR = Path(__file__).resolve().parents[2] / 'assets' / 'sprites'


@lru_cache(maxsize=None)
def load_image(*parts):
    '''
    Loads an image from assets/sprites/ only once.

    The returned surface is shared: do not modify it in place, use
    pygame.transform (which returns a copy).
    '''
    return pygame.image.load(SPRITES_DIR.joinpath(*parts)).convert_alpha()


def load_strip(*parts, frames):
    '''
    Splits a horizontal spritesheet into frames of equal width.
    '''
    sheet = load_image(*parts)
    width = sheet.get_width() // frames

    return [
        sheet.subsurface((i * width, 0, width, sheet.get_height()))
        for i in range(frames)
    ]


class Sprites:
    '''
    Every sprite the renderer uses. Create it after the display is set.
    '''

    def __init__(self):
        self.terrain = {
            Terrain.GRASS: load_image('terrain', 'grass.png'),
            Terrain.DIRT: load_image('terrain', 'dirt.png')
        }
        self.water = load_strip('terrain', 'water.png', frames=WATER_FRAMES)

        # One frame per growth stage.
        self.resources = {
            kind: load_strip('resources', f'{kind.value}.png', frames=self._stages(kind))
            for kind in ResourceKind
        }

        self.player = load_image('characters', 'player.png')

        # Facing down, left, right and up.
        self.human = load_strip('characters', 'human.png', frames=4)
        self.rain = load_strip('effects', 'rain.png', frames=4)
        self.spear = load_image('items', 'spear.png')

    @staticmethod
    def _stages(kind):
        growth = GROWTH.get(kind)

        return growth.stages if growth else 1

    def resource(self, node):
        return self.resources[node.kind][node.stage]


def tile_anchor(sprite, tile_x, tile_y):
    '''
    Position to blit a sprite standing on a tile: sprites taller than a
    tile (such as trees) grow upwards from the bottom of the tile.
    '''
    return (
        tile_x * TILE_SIZE + (TILE_SIZE - sprite.get_width()) // 2,
        (tile_y + 1) * TILE_SIZE - sprite.get_height()
    )
