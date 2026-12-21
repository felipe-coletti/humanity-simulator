from simulation.world.resources import ResourceNode
from simulation.world.terrain import Terrain


class World:
    '''
    The tile grid: one terrain per tile and at most one resource on top.
    '''

    def __init__(self, width, height, seed=None):
        self.width = width
        self.height = height
        self.seed = seed

        # Seconds of simulated time.
        self.time = 0.0

        self.terrain = [[Terrain.GRASS] * width for _ in range(height)]
        self.resources = {}

    def in_bounds(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def terrain_at(self, x, y):
        return self.terrain[y][x]

    def set_terrain(self, x, y, terrain):
        self.terrain[y][x] = terrain

        if not terrain.walkable:
            self.resources.pop((x, y), None)

    def resource_at(self, x, y):
        return self.resources.get((x, y))

    def can_place_resource(self, x, y):
        return (
            self.in_bounds(x, y)
            and self.terrain_at(x, y).walkable
            and (x, y) not in self.resources
        )

    def add_resource(self, kind, x, y, stage=0):
        '''
        Places a resource and returns it, or None if the tile is out of
        bounds, water or already occupied.
        '''
        if not self.can_place_resource(x, y):
            return None

        node = ResourceNode(kind, x, y, stage)
        self.resources[(x, y)] = node

        return node

    def remove_resource(self, x, y):
        return self.resources.pop((x, y), None)

    def update(self, dt):
        self.time += dt

        for node in self.resources.values():
            node.update(dt)
