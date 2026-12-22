import random

from simulation.world.farming import use_up_graves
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

        # Rules of society broken, and how many times a ruler caught a
        # worker breaking them.
        self.broken_rules = 0
        self.caught = 0

        # Ways a defiant worker gets what its ruler does not produce:
        # trading with other defiant workers, buying from other rulers'
        # stores, and stealing from their land (and how often the owner
        # saw it).
        self.secret_trades = 0
        self.secret_buys = 0
        self.thefts = 0
        self.thieves_caught = 0

        # Fights over territory, and how many gave a territory a new
        # owner.
        self.conflicts = 0
        self.owners_changed = 0

        # Spears rulers gave to their guards.
        self.guards_armed = 0

        # Stone or wood rulers bought to make a guard's spear.
        self.arms_bought = 0

        # Pregnancies, births, and territories that passed to an heir.
        self.pregnancies = 0
        self.births = 0
        self.inheritances = 0

        # Sales on credit, debts collected by force, and debts fallen
        # due that could not be collected.
        self.credit_sales = 0
        self.collections = 0
        self.defaults = 0
        self.defaulted = set()

        # Time the institution took over credit, and from then on one
        # account per human, the time each debt falls due and the
        # territory it is owed to.
        self.financial = None
        self.accounts = {}
        self.due = {}
        self.creditors = {}

        # Time the bread monopoly began: once a ruler of something else
        # plants wheat, wheat leaves trade and only bread is sold.
        self.bread_monopoly = None

        # Tile of each grave: the id of the human buried there. One
        # grave per tile.
        self.graves = {}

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
        # Imported here: the world package must not import the economy
        # at load time.
        from simulation.economy.credit import close, forget, watch_defaults
        from simulation.agents.family import inherit, update as families

        self.time += dt

        for node in self.resources.values():
            node.update(dt)

        for human in self.humans:
            human.update(dt, self)

            if not human.alive and not human.buried:
                self.bury(human)

                forget(self, human)

        use_up_graves(self)

        # A territory exists only while its ruler lives, and so does
        # the bond with their workers.
        for territory in list(self.territories):
            if not self.human(territory.owner).alive:
                if inherit(self, territory, self.human(territory.owner)):
                    continue

                self.territories.release(territory)
                close(self, territory)

                for human in self.humans:
                    if human.employer == territory.owner:
                        human.employer = None
                        human.bound = False

        # Imported here: institutions depend on the economy, which the
        # world package must not import at load time.
        from simulation.institutions import Institution, should_found

        if should_found(self):
            founders = tuple(sorted(t.owner for t in self.territories))
            self.institution = Institution(self.time, founders)

        watch_defaults(self)
        families(self)

    def bury(self, human):
        '''
        A grave where the human died or, if that tile is not empty, on
        the nearest empty one.
        '''
        hx, hy = human.tile
        tiles = sorted(
            ((x, y) for y in range(self.height) for x in range(self.width) if self.empty_for_grave(x, y)),
            key=lambda tile: ((tile[0] - hx) ** 2 + (tile[1] - hy) ** 2, tile[1], tile[0])
        )

        human.buried = True

        if tiles:
            human.grave = tiles[0]
            self.graves[tiles[0]] = human.id

    def empty_for_grave(self, x, y):
        '''
        Dry land with no resource and no grave.
        '''
        return (
            self.terrain_at(x, y) is not Terrain.WATER
            and self.resource_at(x, y) is None
            and (x, y) not in self.graves
        )

    def human(self, id):
        return next(human for human in self.humans if human.id == id)

    def humans_at(self, x, y):
        return [human for human in self.humans if human.tile == (x, y)]
