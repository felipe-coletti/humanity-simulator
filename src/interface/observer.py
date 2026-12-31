import math

import pygame

from settings import OBSERVER_FAST_MULTIPLIER, OBSERVER_SPEED, TILE_SIZE


UP_KEYS = (pygame.K_w, pygame.K_UP)
DOWN_KEYS = (pygame.K_s, pygame.K_DOWN)
LEFT_KEYS = (pygame.K_a, pygame.K_LEFT)
RIGHT_KEYS = (pygame.K_d, pygame.K_RIGHT)

# The observer floats: it bobs slowly up and down.
BOB_PIXELS = 2
BOB_SPEED = 2.5


class Observer:
    '''
    The player: an abstract entity that floats over the map and watches.
    It is not part of the simulation, so it ignores terrain and humans
    cannot see it.
    '''

    def __init__(self, x, y):
        # Center, in native pixels.
        self.x = x
        self.y = y
        self.time = 0.0

        # Index into the observer's frames: down, left, right, up.
        self.facing = 0

    def update(self, dt, keys, world):
        '''
        Moves with the keys held, or follows the human in focus.
        '''
        dx = any(keys[k] for k in RIGHT_KEYS) - any(keys[k] for k in LEFT_KEYS)
        dy = any(keys[k] for k in DOWN_KEYS) - any(keys[k] for k in UP_KEYS)

        if dx or dy:
            speed = OBSERVER_SPEED * TILE_SIZE

            if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]:
                speed *= OBSERVER_FAST_MULTIPLIER

            self.facing = self._facing(dx, dy)

            length = math.hypot(dx, dy)
            self.x += dx / length * speed * dt
            self.y += dy / length * speed * dt

        self.x = max(0, min(world.width * TILE_SIZE, self.x))
        self.y = max(0, min(world.height * TILE_SIZE, self.y))
        self.time += dt

    @staticmethod
    def _facing(dx, dy):
        # Diagonals face sideways.
        if dx:
            return 1 if dx < 0 else 2

        return 0 if dy > 0 else 3

    def draw(self, surface, frames, camera):
        '''
        Draws the observer floating over the map.
        '''
        sprite = frames[self.facing]
        bob = math.sin(self.time * BOB_SPEED) * BOB_PIXELS
        surface.blit(
            sprite,
            (
                round(self.x - camera.x - sprite.get_width() / 2),
                round(self.y - camera.y - sprite.get_height() / 2 + bob),
            ),
        )
