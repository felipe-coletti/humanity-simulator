import pygame

from rendering.sprites import tile_anchor
from settings import TILE_SIZE
from simulation.agents.common import Facing


# A sprite's outline in focus.
FOCUS_RING = (255, 255, 255)

# Seconds each step of the walk shows, while a human walks.
STEP_SECONDS = 0.2

# How far the spear held to the side is moved toward the body: on a
# sprite it passes through the hand, at the arm.
HAND_SHIFT = 5

# How far a sprite's hand is from its center, facing or turned away from
# the viewer: the spear held straight up stands there, on the side of
# the hand that holds it.
UPRIGHT_HAND = 2

# Placeholder for a human whose sprite is missing: a
# rectangle with a darker band on the side the human is facing.
OUTLINE_COLOR = (40, 40, 40)
BODY_COLOR = (196, 160, 124)
FRONT_COLOR = (150, 112, 82)

WIDTH = 6
HEIGHT = 10

# A child is drawn smaller.
CHILD_WIDTH = 4
CHILD_HEIGHT = 7


def draw_human(
    canvas, human, camera, sprites, outline=None, upright=None, time=0.0, color=None, focus=False, spear=True, ring=None
):
    '''
    outline: of the rectangle, for a ruler or a worker that of the
    territory, white in focus.
    color: the territory's, for a sprite's shirt; focus: whether the
    sprite is outlined in white; spear: whether to draw the one held;
    ring: the color of a sprite's outline, in place of focus's.
    upright: list that receives where a spear held straight up stands,
    ((x, y) of its foot on the canvas, the human), to be drawn after
    scaling.
    time: the world's, for the steps of the walk.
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

    # Standing, or one step and the other while walking.
    frame = 1 + int(time / STEP_SECONDS) % 2 if human.path else 0
    sprite = sprites.human(human, frame, color, ring or (FOCUS_RING if focus else None))

    if sprite is not None:
        # The sprite stands on the bottom of the tile; its body is as
        # wide as the rectangle, which places the spear.
        left = center_x - sprite.get_width() // 2
        rect = pygame.Rect(0, 0, WIDTH, sprite.get_height())
        rect.midbottom = (center_x, base_y + 2)
        held = spear and human.armed

        # In the hand on the far side, the body covers part of it.
        if held and _behind(human):
            _spear(canvas, human, sprites, rect, base_y, None, upright, HAND_SHIFT)

        canvas.blit(sprite, (left, base_y + 2 - sprite.get_height()))

        if held and not _behind(human):
            foot = (center_x + _hand_side(human) * UPRIGHT_HAND, base_y + 1)
            _spear(canvas, human, sprites, rect, base_y, foot, upright, HAND_SHIFT)

        return

    rect = pygame.Rect(0, 0, *((CHILD_WIDTH, CHILD_HEIGHT) if human.child else (WIDTH, HEIGHT)))
    rect.midbottom = (center_x, base_y)
    pygame.draw.rect(canvas, BODY_COLOR, rect)

    inner = rect.inflate(-2, -2)
    front = {
        Facing.DOWN: pygame.Rect(inner.left, inner.top + 2, inner.width, 2),
        Facing.LEFT: pygame.Rect(inner.left, inner.top + 1, 1, 3),
        Facing.RIGHT: pygame.Rect(inner.right - 1, inner.top + 1, 1, 3),
        Facing.UP: None,
    }[human.facing]

    if front is not None:
        pygame.draw.rect(canvas, FRONT_COLOR, front)

    pygame.draw.rect(canvas, outline, rect, 1)

    if spear:
        _spear(
            canvas, human, sprites, rect, base_y, (rect.right if _hand_side(human) > 0 else rect.left, base_y), upright
        )


def _hand_side(human):
    '''
    The side of the screen its spear hand is on, facing or turned away
    from the viewer: 1 for the right, -1 for the left. Facing the
    viewer, its right hand is on the screen's left.
    '''
    side = 1 if human.facing is Facing.UP else -1

    return -side if human.left_handed else side


def _behind(human):
    '''
    Seen in profile, whether its spear hand is on the far side of the
    body: a right-handed human's when facing left.
    '''
    far = Facing.RIGHT if human.left_handed else Facing.LEFT

    return human.facing is far


def _spear(canvas, human, sprites, rect, base_y, foot, upright, shift=0):
    # Drawn apart from the body, held on the side away from the viewer
    # when facing up.
    if human.armed:
        if human.facing in (Facing.UP, Facing.DOWN):
            # Upright, beside the body, facing or turned away from the
            # viewer.
            if upright is not None:
                upright.append((foot, human))

            return

        spear = sprites.spears[human.facing.name.lower()]

        if human.facing is Facing.LEFT:
            spear_x = rect.left - spear.get_width() + 4 + shift
        else:
            spear_x = rect.right - 4 - shift

        canvas.blit(spear, (spear_x, base_y - spear.get_height()))
