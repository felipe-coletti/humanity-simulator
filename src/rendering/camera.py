import math

from settings import TILE_SIZE, ZOOM_DEFAULT, ZOOM_MAX, ZOOM_MIN


class Camera:
    '''
    Works in native pixels (the sprites' own pixels). The view is drawn
    at native size and then scaled by an integer zoom, which keeps the
    pixel art sharp.
    '''

    def __init__(self, screen_size):
        self.screen_width, self.screen_height = screen_size
        self.zoom = ZOOM_DEFAULT

        # Top-left corner of the view, in native pixels.
        self.x = 0
        self.y = 0

    @property
    def view_size(self):
        '''
        The size of the world shown, in pixels of the world.
        '''
        return (math.ceil(self.screen_width / self.zoom), math.ceil(self.screen_height / self.zoom))

    def change_zoom(self, step):
        '''
        Zooms in or out by that many steps.
        '''
        self.zoom = max(ZOOM_MIN, min(ZOOM_MAX, self.zoom + step))

    def follow(self, target_x, target_y, world):
        '''
        Centers the view on a point, without showing beyond the world's
        edges (a world smaller than the view stays centered).
        '''
        view_width, view_height = self.view_size

        self.x = self._clamp(target_x - view_width / 2, world.width * TILE_SIZE, view_width)
        self.y = self._clamp(target_y - view_height / 2, world.height * TILE_SIZE, view_height)

        # Whole pixels: fractions would make sprites shimmer.
        self.x = round(self.x)
        self.y = round(self.y)

    @staticmethod
    def _clamp(value, world_size, view_size):
        if world_size <= view_size:
            return (world_size - view_size) / 2

        return max(0, min(world_size - view_size, value))

    def screen_to_tile(self, screen_x, screen_y):
        '''
        The tile under a point of the screen.
        '''
        return (
            math.floor((self.x + screen_x / self.zoom) / TILE_SIZE),
            math.floor((self.y + screen_y / self.zoom) / TILE_SIZE),
        )

    def visible_tiles(self):
        '''
        Tile range covering the view, with one extra row below so tall
        sprites standing just off screen still show their top.
        '''
        view_width, view_height = self.view_size

        return (
            math.floor(self.x / TILE_SIZE),
            math.floor(self.y / TILE_SIZE),
            math.ceil((self.x + view_width) / TILE_SIZE),
            math.ceil((self.y + view_height) / TILE_SIZE) + 1,
        )
