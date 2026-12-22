import pygame

from settings import TILE_SIZE
from rendering.sprites import tile_anchor
from simulation.agents.common import Facing


# Placeholder until human.png exists: a rectangle with a darker band on
# the side the human is facing.
OUTLINE_COLOR = (40, 40, 40)
BODY_COLOR = (196, 160, 124)
FRONT_COLOR = (150, 112, 82)

WIDTH = 6
HEIGHT = 10

# A child is drawn smaller.
CHILD_WIDTH = 4
CHILD_HEIGHT = 7


def draw_human(canvas, human, camera, sprites, outline=None, upright=None):
    '''
    outline: color for a ruler or a worker, that of the territory.
    upright: list that receives where a spear held straight up stands,
    (x, y) of its foot on the canvas, to be drawn after scaling.
    '''
    outline = outline or OUTLINE_COLOR

    # Feet at the bottom of the tile, like the resource sprites.
    center_x = round(human.x * TILE_SIZE + TILE_SIZE / 2 - camera.x)
    base_y = round((human.y + 1) * TILE_SIZE - 2 - camera.y)

    if not human.alive:
        # The grave, where they died or on the nearest empty tile.
        if human.grave is not None:
            x, y = tile_anchor(sprites.grave, *human.grave)
            canvas.blit(sprites.grave, (x - camera.x, y - camera.y))

        return

    rect = pygame.Rect(0, 0, *((CHILD_WIDTH, CHILD_HEIGHT) if human.child else (WIDTH, HEIGHT)))
    rect.midbottom = (center_x, base_y)
    pygame.draw.rect(canvas, BODY_COLOR, rect)

    inner = rect.inflate(-2, -2)
    front = {
        Facing.DOWN: pygame.Rect(inner.left, inner.top + 2, inner.width, 2),
        Facing.LEFT: pygame.Rect(inner.left, inner.top + 1, 1, 3),
        Facing.RIGHT: pygame.Rect(inner.right - 1, inner.top + 1, 1, 3),
        Facing.UP: None
    }[human.facing]

    if front is not None:
        pygame.draw.rect(canvas, FRONT_COLOR, front)

    pygame.draw.rect(canvas, outline, rect, 1)

    # Drawn apart from the body, held on the side away from the viewer
    # when facing up.
    if human.armed:
        if human.facing in (Facing.UP, Facing.DOWN):
            # Upright, beside the body, facing or turned away from the
            # viewer.
            if upright is not None:
                upright.append((rect.right, base_y))

            return

        spear = sprites.spears[human.facing.name.lower()]

        if human.facing is Facing.LEFT:
            spear_x = rect.left - spear.get_width() + 4
        else:
            spear_x = rect.right - 4

        canvas.blit(spear, (spear_x, base_y - spear.get_height()))
