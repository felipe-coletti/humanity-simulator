import random

from settings import TILE_SIZE


# Drops started per second for each visible tile.
DROPS_PER_TILE_SECOND = 0.04
FRAME_SECONDS = 0.08

# Snow, on Christmas, falls slower: each flake's frames last longer.
SNOW_FRAME_SECONDS = 0.25


# Rain comes by itself: after a dry spell of these seconds of the
# world's time, drawn, it rains for these, drawn too. The draws are
# their own, from the world's seed, so a seed rains at the same times
# and the story does not change.
DRY_SECONDS = (600, 1200)
RAIN_SECONDS = (120, 300)


class Weather:
    '''
    When a world's rains fall: a list of (start, end), drawn as far as
    asked.
    '''

    def __init__(self, seed):
        self._rng = random.Random(f'rain {seed}')
        self.rains = []
        self._drawn_to = 0.0

    def _draw_to(self, time):
        while self._drawn_to <= time:
            start = self._drawn_to + self._rng.uniform(*DRY_SECONDS)
            end = start + self._rng.uniform(*RAIN_SECONDS)
            self.rains.append((start, end))
            self._drawn_to = end

    def rain_at(self, time):
        '''
        The rain falling at that time, (start, end), or None.
        '''
        self._draw_to(time)

        return next((rain for rain in self.rains if rain[0] <= time < rain[1]), None)

    def next_rain(self, time):
        self._draw_to(time)

        return next(rain for rain in self.rains if rain[0] > time)


# While it rains the world darkens, by this much at most, over these
# seconds of the world's time, and lightens as long when it stops.
GLOOM = 0.2
GLOOM_SECONDS = 3.0


class Rain:
    '''
    Visual only: each drop plays its splash animation once, at its own
    position and starting time. Its effect on the economy is still an
    open decision.

    It falls when the world's weather says, unless toggled: turned on,
    it falls as long as a drawn rain would; turned off, it holds off
    until the rain falling ends.
    '''

    def __init__(self, frame_count):
        self.frame_count = frame_count
        self.active = False
        self._world = None
        self._weather = None
        # (until when, falling or not) set by toggling, over the weather.
        self._override = None
        self.drops = []
        self._pending = 0.0
        # From 0, clear, to 1, the full gloom of the rain.
        self.gloom = 0.0
        # Snow instead of rain, on Christmas.
        self.snow = False

    @property
    def frame_seconds(self):
        return SNOW_FRAME_SECONDS if self.snow else FRAME_SECONDS

    def _follow(self, world):
        if world is not self._world:
            self._world = world
            self._weather = Weather(world.seed if world.seed is not None else 0)
            self._override = None

    def toggle(self, world):
        self._follow(world)
        now = world.time
        rain = self._weather.rain_at(now)

        if self.active:
            # Off until the rain falling ends, if one falls.
            self._override = (rain[1], False) if rain else None
        else:
            start, end = self._weather.next_rain(now)
            self._override = (now + end - start, True)

        self.active = not self.active

    @property
    def shade(self):
        '''
        How much darker the world is, from 0 to GLOOM.
        '''
        return GLOOM * self.gloom

    def update(self, dt, camera, world):
        self._follow(world)
        now = world.time

        if self._override is not None and now >= self._override[0]:
            self._override = None

        if self._override is not None:
            self.active = self._override[1]
        else:
            self.active = self._weather.rain_at(now) is not None

        step = dt / GLOOM_SECONDS
        self.gloom = min(1.0, self.gloom + step) if self.active else max(0.0, self.gloom - step)

        for drop in self.drops:
            drop[2] += dt

        self.drops = [d for d in self.drops if d[2] < self.frame_count * self.frame_seconds]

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
            frame = frames[min(self.frame_count - 1, int(age / self.frame_seconds))]
            surface.blit(frame, (int(x - camera.x) - TILE_SIZE // 2, int(y - camera.y) - TILE_SIZE // 2))
