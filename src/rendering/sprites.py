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

        # Facing down, left, right and up.
        self.player = load_strip('characters', 'player.png', frames=4)
        self.rain = load_strip('effects', 'rain.png', frames=4)
        # The sprite points up and to the right; held to the side the
        # holder faces, and straight up when it faces or turns away from
        # the viewer.
        spear = load_image('items', 'spear.png')
        self.spears = {
            'right': spear,
            'left': pygame.transform.rotate(spear, 90),
        }
        self.spear = spear
        self._upright_spears = {}
        self.grave = load_image('objects', 'grave.png')
        self.fertilizer = load_image('items', 'fertilizer.png')
        self.store = self._store()

    def upright_spear(self, zoom):
        '''
        The spear standing straight: enlarged first and then turned, so
        the rotation works on screen pixels and keeps the art's shape.
        '''
        if zoom not in self._upright_spears:
            size = (self.spear.get_width() * zoom, self.spear.get_height() * zoom)
            self._upright_spears[zoom] = pygame.transform.rotate(pygame.transform.scale(self.spear, size), 45)

        return self._upright_spears[zoom]

    @staticmethod
    def _store():
        '''
        The store's building, 2x2 tiles; drawn here until it has a
        sprite of its own.
        '''
        if (SPRITES_DIR / 'objects' / 'store.png').exists():
            return load_image('objects', 'store.png')

        size = 2 * TILE_SIZE
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        outline = (40, 28, 20)

        # Walls of planks, a roof above, a door on the left.
        pygame.draw.rect(surface, (150, 104, 62), (2, 13, size - 4, size - 13))

        for y in range(16, size, 4):
            pygame.draw.line(surface, (128, 86, 50), (3, y), (size - 4, y))

        pygame.draw.polygon(surface, (104, 62, 40), ((0, 15), (size // 2, 2), (size - 1, 15)))
        pygame.draw.polygon(surface, outline, ((0, 15), (size // 2, 2), (size - 1, 15)), 1)
        pygame.draw.rect(surface, outline, (2, 13, size - 4, size - 13), 1)
        pygame.draw.rect(surface, (70, 44, 28), (4, size - 11, 8, 11))
        pygame.draw.rect(surface, outline, (4, size - 11, 8, 11), 1)

        return surface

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
