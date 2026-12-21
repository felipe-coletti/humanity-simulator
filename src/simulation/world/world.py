import random

from simulation.world.pathfinding import NEIGHBORS
from simulation.world.resources import ResourceNode
from simulation.world.terrain import Terrain
from simulation.territory.territory import Territories


class World:
    '''
    The tile grid (one terrain per tile and at most one resource on
    top) and the humans living on it.
    '''

    def __init__(self, width, height, seed=None):
        self.width = width
        self.height = height
        self.seed = seed

        # Every random choice made while the world runs comes from here,
        # so a seed replays the same story.
        self.rng = random.Random(seed)

        # Seconds of simulated time.
        self.time = 0.0

        self.terrain = [[Terrain.GRASS] * width for _ in range(height)]
        self.resources = {}
        self.humans = []
        self.territories = Territories(width, height)

        # Trades made since the world began.
        self.trades = 0

        # The first economic institution, once founded.
        self.institution = None
        self.price_cache = {}

    def in_bounds(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def terrain_at(self, x, y):
        return self.terrain[y][x]

    def set_terrain(self, x, y, terrain):
        self.terrain[y][x] = terrain

        if not terrain.walkable:
            self.resources.pop((x, y), None)

    def next_to_water(self, x, y):
        return any(
            self.in_bounds(x + dx, y + dy) and self.terrain_at(x + dx, y + dy) is Terrain.WATER
            for dx, dy in NEIGHBORS
        )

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

        for human in self.humans:
            human.update(dt, self)

        # A territory exists only while its ruler lives, and so does
        # the bond with their workers.
        for territory in list(self.territories):
            if not self.human(territory.owner).alive:
                self.territories.release(territory)

                for human in self.humans:
                    if human.employer == territory.owner:
                        human.employer = None

        # Imported here: institutions depend on the economy, which the
        # world package must not import at load time.
        from simulation.institutions import Institution, should_found

        if should_found(self):
            founders = tuple(sorted(t.owner for t in self.territories))
            self.institution = Institution(self.time, founders)

    def human(self, id):
        return next(human for human in self.humans if human.id == id)

    def humans_at(self, x, y):
        return [human for human in self.humans if human.tile == (x, y)]
