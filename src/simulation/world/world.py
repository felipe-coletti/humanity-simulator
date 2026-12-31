import random

from simulation.humanity.territory.buildings import STORE_COST, build
from simulation.humanity.territory.territory import Territories, refresh_found
from simulation.world.events import Events, Kind
from simulation.world.farming import FLOWER_INTERVAL, spread_flowers, use_up_graves
from simulation.world.pathfinding import NEIGHBORS
from simulation.world.resources import ResourceNode
from simulation.world.terrain import Terrain


# Seconds of simulated time in each step. The world always advances by
# whole steps, however fast the frames come, so a seed tells the same
# story on any machine.
STEP = 0.1


class World:
    '''
    The tile grid (one terrain per tile and at most one resource on
    top) and the humans living on it.
    '''

    def __init__(self, width, height, seed=None):
        self.width = width
        self.height = height
        self.seed = seed

        # How its humans weigh their choices (see simulation.mindsets);
        # None is the default.
        self.mindset = None

        # Name of the scenario the world was made from, if any.
        self.scenario = None

        # Every random choice made while the world runs comes from here,
        # so a seed replays the same story.
        self.rng = random.Random(seed)

        # Seconds of simulated time, and real time not yet simulated.
        self.time = 0.0
        self._pending = 0.0

        self.terrain = [[Terrain.GRASS] * width for _ in range(height)]
        self.resources = {}
        self.humans = []
        self.territories = Territories(width, height)

        # Everything that happens, in order: see events.
        self.events = Events()

        # The first economic institution, once founded.
        self.institution = None
        # What each ruler lost buying from other rulers at prices by
        # force, against prices by scarcity.
        self.ruler_losses = {}
        self.price_cache = {}

        # Debtors whose debt fell due and could not be collected.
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
        # What the dead carried, by grave tile: see simulation.world.graves.
        self.grave_goods = {}

    def record(self, kind, **data):
        '''
        Records an event at the current time.
        '''
        return self.events.record(self.time, kind, **data)

    def in_bounds(self, x, y):
        '''
        Whether the tile is inside the world.
        '''
        return 0 <= x < self.width and 0 <= y < self.height

    def terrain_at(self, x, y):
        '''
        What the tile is made of.
        '''
        return self.terrain[y][x]

    def set_terrain(self, x, y, terrain):
        '''
        Changes what the tile is made of.
        '''
        self.terrain[y][x] = terrain

        if not terrain.walkable:
            self.resources.pop((x, y), None)

    def next_to_water(self, x, y):
        '''
        Whether the tile touches water.
        '''
        return any(
            self.in_bounds(x + dx, y + dy) and self.terrain_at(x + dx, y + dy) is Terrain.WATER for dx, dy in NEIGHBORS
        )

    def resource_at(self, x, y):
        '''
        The resource on the tile, or None.
        '''
        return self.resources.get((x, y))

    def can_place_resource(self, x, y):
        '''
        Whether a resource can be put on the tile.
        '''
        return (
            self.in_bounds(x, y)
            and self.terrain_at(x, y).walkable
            and (x, y) not in self.resources
            and (x, y) not in self.territories.built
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
        '''
        Takes the resource off the tile and returns it.
        '''
        return self.resources.pop((x, y), None)

    def advance(self, seconds):
        '''
        Simulates the elapsed time in whole steps; what is left of a
        step waits for the next call. Returns the steps taken.
        '''
        self._pending += seconds
        steps = 0

        # A little slack so that 0.1 + 0.1 + 0.1 counts as three steps.
        while self._pending >= STEP - 1e-9:
            self._pending -= STEP
            self.update(STEP)
            steps += 1

        return steps

    def update(self, dt):
        '''
        Advances everything in the world by dt seconds.
        '''
        # Imported here: the world package must not import the economy
        # at load time.
        from simulation.agents.family import inherit
        from simulation.agents.family import update as families
        from simulation.humanity.economy.credit import close, forget, watch_defaults

        self.time += dt

        for node in self.resources.values():
            node.update(dt)

        for human in self.humans:
            human.update(dt, self)

            if not human.alive and not human.buried:
                self.record(Kind.DEATH, human=human.id, child=human.child)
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
        from simulation.humanity.institutions import Institution, founders
        from simulation.humanity.institutions.building import found as found_building
        from simulation.humanity.institutions.building import settle

        # Once a second, the rulers who would gain from prices by
        # scarcity see whether they are strong enough to impose them.
        second = int(self.time) != int(self.time - dt)
        found = founders(self) if second else None

        if found:
            self.institution = Institution(self.time, found)
            found_building(self, self.institution)
            self.record(Kind.INSTITUTION, founders=found)

        if second:
            settle(self)

        watch_defaults(self)
        families(self, dt)

        if int(self.time / FLOWER_INTERVAL) != int((self.time - dt) / FLOWER_INTERVAL):
            spread_flowers(self)

        # Once a second, each territory notes which resources it has
        # inside.
        if int(self.time) != int(self.time - dt):
            for territory in self.territories:
                refresh_found(self, territory)

                # Wood enough, waiting for a free site.
                if territory.site is None and territory.wood >= STORE_COST:
                    build(self, territory)

    def bury(self, human):
        '''
        A grave where the human died or, if that tile is not empty, on
        the nearest empty one, with what it carried.
        '''
        from simulation.world.graves import leave

        hx, hy = human.tile
        tiles = sorted(
            ((x, y) for y in range(self.height) for x in range(self.width) if self.empty_for_grave(x, y)),
            key=lambda tile: ((tile[0] - hx) ** 2 + (tile[1] - hy) ** 2, tile[1], tile[0]),
        )

        human.buried = True

        if tiles:
            human.grave = tiles[0]
            self.graves[tiles[0]] = human.id
            leave(self, human, tiles[0])

    def empty_for_grave(self, x, y):
        '''
        Dry land with no resource and no grave.
        '''
        return (
            self.terrain_at(x, y) is not Terrain.WATER and self.resource_at(x, y) is None and (x, y) not in self.graves
        )

    @property
    def next_human_id(self):
        '''
        The number the next human gets: one past the highest, counting
        the display names written as numbers, as #12. A map can keep
        numbers with gaps, as #11 after #5.
        '''
        return max(self.named_numbers | {human.id for human in self.humans}, default=-1) + 1

    @property
    def named_numbers(self):
        '''
        The numbers display names take, written as #12.
        '''
        return {
            int(human.display_name[1:])
            for human in self.humans
            if human.display_name and human.display_name[0] == '#' and human.display_name[1:].isdigit()
        }

    def label(self, id):
        '''
        How a human is shown: its display name, given in the editor, or
        else its number.
        '''
        if id is None:
            return None

        human = next((h for h in self.humans if h.id == id), None)

        if human is not None and human.display_name:
            return human.display_name

        return f'#{id}'

    def human(self, id):
        '''
        The human with that number.
        '''
        return next(human for human in self.humans if human.id == id)

    def humans_at(self, x, y):
        '''
        The humans standing on the tile.
        '''
        return [human for human in self.humans if human.tile == (x, y)]


# How many events of each kind have happened, by the names the HUD and
# the measurements use.
COUNTS = {
    'trades': Kind.TRADE,
    'broken_rules': Kind.RULE_BROKEN,
    'caught': Kind.CAUGHT,
    'secret_trades': Kind.SECRET_TRADE,
    'secret_buys': Kind.SECRET_BUY,
    'thefts': Kind.THEFT,
    'thieves_caught': Kind.THIEF_CAUGHT,
    'conflicts': Kind.CONFLICT,
    'owners_changed': Kind.OWNER_CHANGED,
    'guards_armed': Kind.GUARD_ARMED,
    'arms_bought': Kind.ARMS_BOUGHT,
    'pregnancies': Kind.PREGNANCY,
    'births': Kind.BIRTH,
    'inheritances': Kind.INHERITANCE,
    'credit_sales': Kind.CREDIT_SALE,
    'collections': Kind.COLLECTION,
    'defaults': Kind.DEFAULT,
}

for _name, _kind in COUNTS.items():
    setattr(World, _name, property(lambda self, kind=_kind: self.events.count(kind)))
