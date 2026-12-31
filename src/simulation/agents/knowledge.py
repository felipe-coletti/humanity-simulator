'''
What a human knows of the world: what it sees, and what it remembers of
what it saw.

A human sees the tiles in a rectangle around it, as they are now: up
to SIGHT_FRONT tiles ahead, where it faces, SIGHT_BACK behind and
SIGHT_SIDE to either side. Of a tile it
saw before, it remembers the resource there as it was when it last saw
it, and expects a growing plant to have ripened in the time it needed.
Of a tile it never saw, it knows nothing. Nobody starts knowing anything
beyond its sight: not resources, not water, not stores.

What it seeks, it seeks among what it knows; on arriving, it finds the
tile as it really is.
'''

from simulation.agents.common import WANDER_DISTANCE, Facing, Goal
from simulation.humanity.economy import Item
from simulation.world.farming import PLANTABLE
from simulation.world.gathering import SOURCES as RESOURCE_OF
from simulation.world.gathering import can_gather
from simulation.world.graves import holds
from simulation.world.pathfinding import find_path


# Tiles a human sees ahead, to either side and behind.
SIGHT_FRONT = 40
SIGHT_SIDE = 20
SIGHT_BACK = 10

# Seconds in a row away from home after which a free human makes its
# home where it was last well fed.
HOME_AFTER = 300

# Tiles from home within which food and water must be had for a free
# human to stay home.
HOME_REACH = SIGHT_SIDE

# Scarcity at home is a moving average over SCARCITY_WINDOW seconds;
# from SCARCITY_LIMIT on, home is unmarked.
SCARCITY_WINDOW = 600
SCARCITY_LIMIT = 0.35


class Knowledge:
    '''
    What a human has seen and remembers, and where its home is.
    '''

    def learn_map(self, world):
        '''
        Makes it know the whole map as it is now, as if it had seen
        every tile.
        '''
        self._look(world)
        self.seen = bytearray(b'\x01' * (world.width * world.height))

        for y in range(world.height):
            for x in range(world.width):
                if not self._sees(x, y):
                    self._remember(world, x, y)

    def _view(self, tile=None, facing=None):
        '''
        The rectangle it sees from the tile, facing that way:
        (left, top, right, bottom), inclusive.
        '''
        x, y = self.tile if tile is None else tile
        facing = self.facing if facing is None else facing

        if facing is Facing.DOWN:
            return x - SIGHT_SIDE, y - SIGHT_BACK, x + SIGHT_SIDE, y + SIGHT_FRONT

        if facing is Facing.UP:
            return x - SIGHT_SIDE, y - SIGHT_FRONT, x + SIGHT_SIDE, y + SIGHT_BACK

        if facing is Facing.LEFT:
            return x - SIGHT_FRONT, y - SIGHT_SIDE, x + SIGHT_BACK, y + SIGHT_SIDE

        return x - SIGHT_BACK, y - SIGHT_SIDE, x + SIGHT_FRONT, y + SIGHT_SIDE

    def _sees(self, x, y):
        left, top, right, bottom = self._view()

        return left <= x <= right and top <= y <= bottom

    def _seen(self, world, x, y):
        '''
        Whether it sees the tile now or saw it once.
        '''
        if self._sees(x, y):
            return True

        return self.seen is not None and world.in_bounds(x, y) and self.seen[y * world.width + x] == 1

    def _look(self, world):
        '''
        Updates what it saw as it moves or turns: tiles that leave its
        sight are remembered as they were, tiles that come into it are
        marked as seen.
        '''
        if self.seen is None:
            self.seen = bytearray(world.width * world.height)
            self.home = self.tile

        looking = (self.tile, self.facing)

        if looking == self.looked_from:
            return

        old = self.looked_from
        self.looked_from = looking
        left, top, right, bottom = self._view()

        for y in range(max(0, top), min(world.height, bottom + 1)):
            row = y * world.width

            for x in range(max(0, left), min(world.width, right + 1)):
                self.seen[row + x] = 1

        if old is None:
            return

        old_left, old_top, old_right, old_bottom = self._view(*old)

        for y in range(max(0, old_top), min(world.height, old_bottom + 1)):
            for x in range(max(0, old_left), min(world.width, old_right + 1)):
                if not (left <= x <= right and top <= y <= bottom):
                    self._remember(world, x, y)

    def _remember(self, world, x, y):
        goods = world.grave_goods.get((x, y))

        if goods:
            self.grave_memory[(x, y)] = frozenset(goods)
        else:
            self.grave_memory.pop((x, y), None)

        node = world.resource_at(x, y)

        if node is None:
            self.memory.pop((x, y), None)
            return

        from simulation.agents.needs import ripe_in

        ripe_at = None if node.growth is None else world.time + ripe_in(node)
        self.memory[(x, y)] = (node.kind, ripe_at)

    def _believed(self, world, x, y):
        '''
        The resource it thinks is on the tile and whether it thinks it
        ripe: (kind, ripe), or None.
        '''
        if self._sees(x, y):
            node = world.resource_at(x, y)

            return None if node is None else (node.kind, node.mature)

        remembered = self.memory.get((x, y))

        if remembered is None:
            return None

        kind, ripe_at = remembered

        return kind, ripe_at is None or world.time >= ripe_at

    def _known_territories(self, world):
        '''
        The territories it knows: its own, its ruler's, and those whose
        store it saw.
        '''
        return [
            territory
            for territory in world.territories
            if territory.owner in (self.id, self.employer)
            or self._seen(world, *territory.door)
            or self._seen(world, *territory.center)
        ]

    def _settle(self, world):
        '''
        For a free human, home is where it was born until it spends
        HOME_AFTER seconds in a row farther than WANDER_DISTANCE from it,
        or HOME_AFTER seconds without a home (see _leave_home): then home
        becomes the last place it was well fed (satiety and hydration at
        WELL_FED or more).
        '''
        from simulation.agents.family import WELL_FED

        if self.satiety >= WELL_FED and self.hydration >= WELL_FED:
            self.fed_at = self.tile

        if not self._free(world):
            self.away_since = None
            return

        if self.home is not None:
            x, y = self.tile

            if max(abs(x - self.home[0]), abs(y - self.home[1])) <= WANDER_DISTANCE:
                self.away_since = None
                return

            if self.away_since is None:
                self.away_since = world.time
                return

        # Freed again without a home, the time without one starts now.
        elif self.away_since is None:
            self.away_since = world.time
            return

        if self.away_since is not None and world.time - self.away_since >= HOME_AFTER and self.fed_at is not None:
            self.home = self.fed_at
            self.away_since = None

    def _leave_home(self, dt, world):
        '''
        Scarcity: a moving average, over SCARCITY_WINDOW seconds, of the
        time a free human spends going for food or water farther than
        HOME_REACH from home. From SCARCITY_LIMIT on there is not enough
        of it there, and home is no longer home. Until it has another, it
        wanders around wherever it is.
        '''
        if self.home is None or not self._free(world):
            return

        far = (
            self.goal is Goal.GATHER
            and self.gather_from is not None
            and max(abs(self.gather_from[0] - self.home[0]), abs(self.gather_from[1] - self.home[1])) > HOME_REACH
        )
        self.scarcity += (float(far) - self.scarcity) * min(1.0, dt / SCARCITY_WINDOW)

        if self.scarcity >= SCARCITY_LIMIT:
            self.home = None
            self.away_since = world.time
            self.scarcity = 0.0

    def _home_tile(self, world):
        '''
        Where it lives: its ruler's store, its own or, for one free of
        both, its home (see _settle).
        '''
        for owner in (self.employer, self.id):
            territory = world.territories.of(owner) if owner is not None else None

            if territory is not None:
                return territory.door

        return self.home

    def _wander(self, world):
        '''
        A human in need that knows nowhere near enough to get it
        explores, walking to the nearest place it never saw. Well fed and
        with nothing to do, it explores with a chance equal to its
        ambition. Otherwise it stays where it lives, wandering near it.
        '''
        from simulation.agents.family import WELL_FED

        rng = world.rng
        fed = self.satiety >= WELL_FED and self.hydration >= WELL_FED

        if self._missing_needs() or (fed and rng.random() < self.ambition):
            path = find_path(world, self.tile, lambda x, y: not self._seen(world, x, y))

            if path:
                self.goal = Goal.WANDER
                self.target_item = None
                self.path = path
                return

        hx, hy = self._home_tile(world) or self.tile
        target = (
            hx + rng.randint(-WANDER_DISTANCE, WANDER_DISTANCE),
            hy + rng.randint(-WANDER_DISTANCE, WANDER_DISTANCE),
        )
        far = max(abs(self.tile[0] - hx), abs(self.tile[1] - hy)) > WANDER_DISTANCE
        path = find_path(world, self.tile, lambda x, y: (x, y) == target, None if far else WANDER_DISTANCE * 2)

        if path:
            self.goal = Goal.WANDER
            self.target_item = None
            self.path = path
        else:
            self._rest(world)

    def _unexplored(self):
        '''
        Whether some of the map is still unknown to it.
        '''
        return self.seen is not None and 0 in self.seen

    def _ripe_in_believed(self, world, x, y):
        '''
        Seconds until it expects the plant on the tile to be ripe.
        '''
        from simulation.agents.needs import ripe_in

        if self._sees(x, y):
            node = world.resource_at(x, y)

            return 0.0 if node is None else ripe_in(node)

        remembered = self.memory.get((x, y))

        if remembered is None or remembered[1] is None:
            return 0.0

        return max(0.0, remembered[1] - world.time)

    def _believes_source(self, world, x, y, item):
        '''
        Whether it thinks the tile is a source of the item, ripe or not.
        '''
        if not self._seen(world, x, y):
            return False

        if item is Item.WATER:
            return can_gather(world, x, y, item)

        believed = self._believed(world, x, y)

        return believed is not None and believed[0] is RESOURCE_OF.get(item)

    def _believes_plantable(self, world, x, y):
        '''
        Whether it thinks the tile free to plant: seen, plantable ground
        with no building, and no resource on it when last seen.
        '''
        if not self._seen(world, x, y):
            return False

        if world.terrain_at(x, y) not in PLANTABLE or (x, y) in world.territories.built:
            return False

        return self._believed(world, x, y) is None

    def _believes_in_grave(self, world, x, y, item):
        '''
        Whether it thinks a grave on the tile holds the item.
        '''
        if self._sees(x, y):
            return holds(world, x, y, item)

        return item in self.grave_memory.get((x, y), ())

    def _believes_gatherable(self, world, x, y, item):
        '''
        Whether it thinks the item can be gathered on the tile now.
        '''
        if not self._seen(world, x, y):
            return False

        if item is Item.WATER:
            return can_gather(world, x, y, item)

        believed = self._believed(world, x, y)

        return believed is not None and believed[0] is RESOURCE_OF.get(item) and believed[1]
