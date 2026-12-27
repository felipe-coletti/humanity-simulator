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


# Pure white in a sprite is reserved for the territory's color: the cloth
# of a flag, on its own or on a building.
CLOTH = (255, 255, 255)


def in_color(surface, color):
    '''
    A copy of the sprite with its CLOTH pixels in the given color.
    '''
    painted = surface.copy()
    pixels = pygame.PixelArray(painted)
    pixels.replace(CLOTH, color)
    del pixels

    return painted


# The outline of a human's sprite, painted in its territory's color.
HUMAN_OUTLINE = (40, 40, 40)


def outlined(surface, color):
    '''
    A copy of a human's sprite with its outline in the given color.
    '''
    painted = surface.copy()
    pixels = pygame.PixelArray(painted)
    pixels.replace(HUMAN_OUTLINE, color)
    del pixels

    return painted


def load_sheet(*parts, columns, rows):
    '''
    Splits a spritesheet into rows of frames of equal size.
    '''
    sheet = load_image(*parts)
    width, height = sheet.get_width() // columns, sheet.get_height() // rows

    return [
        [sheet.subsurface((column * width, row * height, width, height)) for column in range(columns)]
        for row in range(rows)
    ]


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

        # A grown man: rows facing down, right and up; standing, then two
        # steps. Facing left is facing right mirrored.
        down, right, up = load_sheet('characters', 'male.png', columns=3, rows=3)
        self.male = {
            'down': down,
            'right': right,
            'left': [pygame.transform.flip(frame, True, False) for frame in right],
            'up': up
        }
        self._outlined = {}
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
        self._stores = {}
        # The institution's building: the market that sets prices by
        # scarcity and, once it takes over credit, the bank.
        self.market = self._institution('market.png')
        self.bank = self._institution('bank.png', self.market)
        self.wood_pile = self._wood_pile()

    def human(self, sex, facing, frame, color):
        '''
        The sprite of a grown human, outlined in the color; None while
        its sex has no sprite yet.
        '''
        if sex != 'male':
            return None

        key = (sex, facing, frame, color)

        if key not in self._outlined:
            self._outlined[key] = outlined(self.male[facing][frame], color)

        return self._outlined[key]

    def upright_spear(self, zoom):
        '''
        The spear standing straight: enlarged first and then turned, so
        the rotation works on screen pixels and keeps the art's shape.
        '''
        if zoom not in self._upright_spears:
            size = (self.spear.get_width() * zoom, self.spear.get_height() * zoom)
            self._upright_spears[zoom] = pygame.transform.rotate(pygame.transform.scale(self.spear, size), 45)

        return self._upright_spears[zoom]

    def store_in(self, color):
        '''
        The store's building with its flag in the territory's color.
        '''
        if color not in self._stores:
            self._stores[color] = in_color(self.store, color)

        return self._stores[color]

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
    def _wood_pile():
        '''
        Logs piled for the institution's work.
        '''
        surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)

        for x, y in ((1, 10), (8, 10), (4, 5)):
            pygame.draw.rect(surface, (128, 84, 48), (x, y, 7, 5))
            pygame.draw.rect(surface, (52, 34, 22), (x, y, 7, 5), 1)
            pygame.draw.rect(surface, (196, 160, 110), (x + 1, y + 1, 2, 3))

        return surface

    @staticmethod
    def _institution(name, fallback=None):
        '''
        The institution's building, 3x3 tiles, from its sprite; without
        one, the fallback given or a building drawn here.
        '''
        if (SPRITES_DIR / 'objects' / name).exists():
            return load_image('objects', name)

        if fallback is not None:
            return fallback

        size = 3 * TILE_SIZE
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        outline = (40, 36, 40)

        # Stone walls, a pediment above, columns, a door in the middle.
        pygame.draw.rect(surface, (176, 170, 160), (3, 18, size - 6, size - 18))
        pygame.draw.polygon(surface, (150, 140, 130), ((0, 18), (size // 2, 3), (size - 1, 18)))
        pygame.draw.polygon(surface, outline, ((0, 18), (size // 2, 3), (size - 1, 18)), 1)

        for x in (7, 15, 31, 39):
            pygame.draw.rect(surface, (206, 200, 190), (x, 20, 3, size - 22))

        pygame.draw.rect(surface, outline, (3, 18, size - 6, size - 18), 1)
        pygame.draw.rect(surface, (70, 60, 56), (size // 2 - 5, size - 13, 10, 13))
        pygame.draw.rect(surface, outline, (size // 2 - 5, size - 13, 10, 13), 1)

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
