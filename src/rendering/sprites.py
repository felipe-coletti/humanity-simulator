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


# Colors of a human's sprite that are painted for each human: the shirt
# in its territory's color (CLOTH, white for the free), the outline white
# in focus, and the skin and hair in their tones.
HUMAN_OUTLINE = (40, 40, 40)
HUMAN_SKIN = (235, 217, 118)
HUMAN_HAIR = (119, 95, 74)

# The tones, from the lightest (see simulation.agents.appearance).
SKIN_TONES = ((240, 214, 190), (224, 186, 152), (198, 150, 110), (164, 116, 80), (124, 86, 58), (86, 60, 44))
HAIR_TONES = ((222, 196, 134), (178, 140, 90), (119, 95, 74), (84, 64, 50), (54, 44, 38), (32, 28, 28))


def painted_human(surface, shirt, outline, skin, hair):
    '''
    A copy of a human's sprite in its own colors.
    '''
    painted = surface.copy()
    pixels = pygame.PixelArray(painted)

    # The hair first: no other color turns into its placeholder.
    for placeholder, color in ((HUMAN_HAIR, hair), (HUMAN_SKIN, skin), (CLOTH, shirt), (HUMAN_OUTLINE, outline)):
        if placeholder != color:
            pixels.replace(placeholder, color)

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


# Where each look of a human is, under characters/human/.
HUMAN_SHEETS = {
    ('adult', 'male'): ('adult', 'male.png'),
    ('adult', 'female'): ('adult', 'female', 'female.png'),
    ('adult', 'pregnant'): ('adult', 'female', 'pregnant.png'),
    ('child', 'male'): ('child', 'male.png'),
}


def _lowered(frame, drop):
    lowered = pygame.Surface(frame.get_size(), pygame.SRCALPHA)
    lowered.blit(frame, (0, drop))

    return lowered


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

        # Humans, a sheet for each age and sex and one for a pregnant
        # woman: rows facing down, right and up; standing, then two
        # steps. Facing left is facing right mirrored. A girl has none
        # yet.
        self.looks = {
            look: self._human_sheet('characters', 'human', *path)
            for look, path in HUMAN_SHEETS.items()
        }
        self._painted = {}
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

    def human(self, human, frame, shirt=None, focus=False):
        '''
        The sprite of a human, its shirt in the color, white for the
        free; None while its age and sex have no sprite yet.
        '''
        if human.child:
            look = ('child', human.sex.value)
        else:
            look = ('adult', 'pregnant' if human.pregnant else human.sex.value)

        sheet = self.looks.get(look)

        if sheet is None:
            return None

        skin = SKIN_TONES[human.skin if human.skin is not None else 2]
        hair = HAIR_TONES[human.hair if human.hair is not None else 2]
        key = (look, human.facing.name, frame, shirt, focus, skin, hair)

        if key not in self._painted:
            sprite = sheet[human.facing.name.lower()][frame]
            self._painted[key] = painted_human(sprite, shirt or CLOTH, CLOTH if focus else HUMAN_OUTLINE, skin, hair)

        return self._painted[key]

    @staticmethod
    def _human_sheet(*parts):
        rows = load_sheet(*parts, columns=3, rows=3)

        # Its feet on the bottom row, where a grown human's stand.
        lowest = max(
            y for row in rows for frame in row
            for y in range(frame.get_height()) for x in range(frame.get_width())
            if frame.get_at((x, y)).a
        )
        drop = rows[0][0].get_height() - 1 - lowest

        if drop:
            rows = [[_lowered(frame, drop) for frame in row] for row in rows]

        down, right, up = rows

        return {
            'down': down,
            'right': right,
            'left': [pygame.transform.flip(frame, True, False) for frame in right],
            'up': up
        }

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
