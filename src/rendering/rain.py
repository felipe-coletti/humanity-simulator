import random

from settings import TILE_SIZE


# Drops started per second for each visible tile.
DROPS_PER_TILE_SECOND = 0.04
FRAME_SECONDS = 0.08

# The rain falling, drawn over the world tile by tile, turns a frame
# this often; snow, on Christmas, falls slower.
FALL_SECONDS = 0.08
SNOW_FALL_SECONDS = 0.25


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
        '''
        The first rain to start after that time.
        '''
        self._draw_to(time)

        return next(rain for rain in self.rains if rain[0] > time)


# While it rains the world darkens, by this much at most, over these
# seconds of the world's time, and lightens as long when it stops.
GLOOM = 0.2
GLOOM_SECONDS = 3.0


class Rain:
    '''
    Visual only: the rain falling over the world, a sheet repeated tile
    by tile and appearing as the world darkens, and each drop's splash,
    played once at its own position and starting time. Snow falls the
    same way, slower, with no splashes. Its effect on the economy is
    still an open decision.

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
        # Seconds passed, for the frames of what falls.
        self.clock = 0.0

    def _follow(self, world):
        if world is not self._world:
            self._world = world
            self._weather = Weather(world.seed if world.seed is not None else 0)
            self._override = None

    def toggle(self, world):
        '''
        Starts or stops the rain.
        '''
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
        '''
        Moves the drops and the darkening by dt seconds.
        '''
        self._follow(world)
        now = world.time

        if self._override is not None and now >= self._override[0]:
            self._override = None

        if self._override is not None:
            self.active = self._override[1]
        else:
            self.active = self._weather.rain_at(now) is not None

        self.clock += dt
        step = dt / GLOOM_SECONDS
        self.gloom = min(1.0, self.gloom + step) if self.active else max(0.0, self.gloom - step)

        for drop in self.drops:
            drop[2] += dt

        self.drops = [d for d in self.drops if d[2] < self.frame_count * FRAME_SECONDS]

        if not self.active or self.snow:
            return

        view_width, view_height = camera.view_size
        tiles = view_width * view_height / TILE_SIZE**2
        self._pending += dt * tiles * DROPS_PER_TILE_SECOND

        while self._pending >= 1:
            self._pending -= 1
            self.drops.append(
                [camera.x + random.uniform(0, view_width), camera.y + random.uniform(0, view_height), 0.0]
            )

    def draw(self, surface, sprites, camera):
        '''
        Draws the falling rain or snow and the drops.
        '''
        if self.gloom > 0:
            self._draw_fall(surface, sprites.snow if self.snow else sprites.rain_fall, camera)

        for x, y, age in self.drops:
            frame = sprites.rain[min(self.frame_count - 1, int(age / FRAME_SECONDS))]
            surface.blit(frame, (int(x - camera.x) - TILE_SIZE // 2, int(y - camera.y) - TILE_SIZE // 2))

    def _draw_fall(self, surface, frames, camera):
        '''
        The frame of the moment, repeated over the surface tile by tile,
        fixed to the world; as clear as the world is dark.
        '''
        seconds = SNOW_FALL_SECONDS if self.snow else FALL_SECONDS
        frame = frames[int(self.clock / seconds) % len(frames)]
        frame.set_alpha(round(255 * self.gloom))
        width, height = surface.get_size()
        left = -int(camera.x) % TILE_SIZE - TILE_SIZE
        top = -int(camera.y) % TILE_SIZE - TILE_SIZE

        for y in range(top, height, TILE_SIZE):
            for x in range(left, width, TILE_SIZE):
                surface.blit(frame, (x, y))
