import random

from settings import TILE_SIZE


# Drops started per second for each visible tile.
DROPS_PER_TILE_SECOND = 0.04
FRAME_SECONDS = 0.08


# While it rains the world darkens, by this much at most, over these
# seconds of the world's time, and lightens as long when it stops.
GLOOM = 0.2
GLOOM_SECONDS = 3.0


class Rain:
    '''
    Visual only: each drop plays its splash animation once, at its own
    position and starting time. Its effect on the economy is still an
    open decision.
    '''

    def __init__(self, frame_count):
        self.frame_count = frame_count
        self.active = False
        self.drops = []
        self._pending = 0.0
        # From 0, clear, to 1, the full gloom of the rain.
        self.gloom = 0.0

    def toggle(self):
        self.active = not self.active

    @property
    def shade(self):
        '''
        How much darker the world is, from 0 to GLOOM.
        '''
        return GLOOM * self.gloom

    def update(self, dt, camera):
        step = dt / GLOOM_SECONDS
        self.gloom = min(1.0, self.gloom + step) if self.active else max(0.0, self.gloom - step)

        for drop in self.drops:
            drop[2] += dt

        self.drops = [d for d in self.drops if d[2] < self.frame_count * FRAME_SECONDS]

        if not self.active:
            return

        view_width, view_height = camera.view_size
        tiles = view_width * view_height / TILE_SIZE**2
        self._pending += dt * tiles * DROPS_PER_TILE_SECOND

        while self._pending >= 1:
            self._pending -= 1
            self.drops.append([
                camera.x + random.uniform(0, view_width),
                camera.y + random.uniform(0, view_height),
                0.0
            ])

    def draw(self, surface, frames, camera):
        for x, y, age in self.drops:
            frame = frames[min(self.frame_count - 1, int(age / FRAME_SECONDS))]
            surface.blit(frame, (int(x - camera.x) - TILE_SIZE // 2, int(y - camera.y) - TILE_SIZE // 2))
