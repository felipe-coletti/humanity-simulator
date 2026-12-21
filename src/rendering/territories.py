import pygame

from settings import TILE_SIZE


# Low saturation, like the sprites. A territory keeps its color for as
# long as it exists.
COLORS = (
    (196, 84, 84),
    (84, 120, 196),
    (212, 180, 72),
    (150, 96, 180),
    (220, 130, 60),
    (72, 170, 160),
    (200, 110, 160),
    (120, 160, 80)
)

FILL_ALPHA = 56

EDGES = (
    ((0, -1), lambda px, py: ((px, py), (px + TILE_SIZE - 1, py))),
    ((0, 1), lambda px, py: ((px, py + TILE_SIZE - 1), (px + TILE_SIZE - 1, py + TILE_SIZE - 1))),
    ((-1, 0), lambda px, py: ((px, py), (px, py + TILE_SIZE - 1))),
    ((1, 0), lambda px, py: ((px + TILE_SIZE - 1, py), (px + TILE_SIZE - 1, py + TILE_SIZE - 1)))
)


def territory_color(territory):
    return COLORS[territory.id % len(COLORS)]


class TerritoryRenderer:
    '''
    Semi-transparent fill and a border line on the territory's edges.
    '''

    def __init__(self):
        self._fills = {}

    def _fill(self, color):
        if color not in self._fills:
            surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
            surface.fill((*color, FILL_ALPHA))
            self._fills[color] = surface

        return self._fills[color]

    def draw(self, canvas, world, camera, visible):
        left, top, right, bottom = visible

        for y in range(max(0, top), min(world.height, bottom)):
            for x in range(max(0, left), min(world.width, right)):
                territory = world.territories.at(x, y)

                if territory is None:
                    continue

                color = territory_color(territory)
                px, py = x * TILE_SIZE - camera.x, y * TILE_SIZE - camera.y
                canvas.blit(self._fill(color), (px, py))

                for (dx, dy), line in EDGES:
                    if world.territories.at(x + dx, y + dy) is not territory:
                        start, end = line(px, py)
                        pygame.draw.line(canvas, color, start, end)

    def draw_flags(self, canvas, world, camera):
        '''
        A flag on each territory's center, where its store stands.
        '''
        for territory in world.territories:
            x, y = territory.center
            pole_x = x * TILE_SIZE + TILE_SIZE - 4 - camera.x
            base_y = (y + 1) * TILE_SIZE - 3 - camera.y
            top_y = base_y - 12

            pygame.draw.line(canvas, (40, 40, 40), (pole_x, base_y), (pole_x, top_y))
            pygame.draw.rect(canvas, territory_color(territory), (pole_x + 1, top_y, 5, 4))
            pygame.draw.rect(canvas, (40, 40, 40), (pole_x + 1, top_y, 5, 4), 1)
