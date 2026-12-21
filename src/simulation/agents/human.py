import math
from dataclasses import dataclass, field
from enum import Enum

from simulation.economy import Inventory, Item
from simulation.world.crafting import RECIPES, can_craft, craft
from simulation.world.farming import can_plant, plant
from simulation.world.gathering import GATHER_SECONDS, can_gather, gather
from simulation.world.pathfinding import NEIGHBORS, find_path
from simulation.world.terrain import Terrain


# Satiety and hydration go from FULL down to 0. Reaching 0 kills.
FULL = 100

# Points lost per second.
SATIETY_DECAY = 0.8
HYDRATION_DECAY = 1.4

# At or below this, the human eats or drinks from the inventory, or goes
# gather food or water if it has none.
SEEK_THRESHOLD = 55

# What consuming one unit restores, in order of preference: bread is
# eaten before raw wheat.
NOURISHMENT = {
    Item.BREAD: ('satiety', 50),
    Item.WHEAT: ('satiety', 30),
    Item.WATER: ('hydration', 40)
}

# What a human gathers when a need is low and it has nothing to consume.
SOURCES = {
    'satiety': Item.WHEAT,
    'hydration': Item.WATER
}

# Units a human keeps in reserve when nothing is urgent, for each need.
RESERVE = {
    'satiety': 2,
    'hydration': 2
}

# Tiles per second.
WALK_SPEED = 2.5

# How far a wandering human goes, in tiles, and how long it rests
# between walks, in seconds.
WANDER_DISTANCE = 6
REST_SECONDS = (0.5, 2.5)


class Goal(Enum):
    REST = 'rest'
    WANDER = 'wander'
    GATHER = 'gather'
    CRAFT = 'craft'


class Facing(Enum):
    DOWN = 0
    LEFT = 1
    RIGHT = 2
    UP = 3


@dataclass
class Human:
    '''
    For now a human only survives: it gathers food and water, keeps a
    small reserve, bakes bread when it can spare the water, eats and
    drinks from its inventory, and wanders. Everything social comes
    later.

    Humans can make spears and plant wheat (see craft_spear and
    plant_wheat), but nobody decides to yet: that belongs to claiming
    territory.
    '''

    id: int

    # Position in tiles: (3, 4) is the center of tile (3, 4).
    x: float
    y: float

    satiety: float = FULL
    hydration: float = FULL
    alive: bool = True

    inventory: Inventory = field(default_factory=Inventory)

    goal: Goal = Goal.REST

    # Item the human is walking to gather, gathering or making.
    target_item: Item | None = None

    facing: Facing = Facing.DOWN
    path: list = field(default_factory=list)
    rest_time: float = 0.0

    # Seconds of work (gathering or making) left; above 0 the human
    # stands still.
    work_time: float = 0.0

    @property
    def tile(self):
        return round(self.x), round(self.y)

    @property
    def working(self):
        return self.work_time > 0

    @property
    def activity(self):
        if not self.alive:
            return 'dead'

        if self.goal is Goal.GATHER:
            verb = 'gathering' if self.working else 'going to gather'

            return f'{verb} {self.target_item.value}'

        if self.goal is Goal.CRAFT:
            return f'making {self.target_item.value}'

        return self.goal.value

    @property
    def armed(self):
        return self.inventory.has(Item.SPEAR)

    def update(self, dt, world):
        if not self.alive:
            return

        self.satiety = max(0.0, self.satiety - SATIETY_DECAY * dt)
        self.hydration = max(0.0, self.hydration - HYDRATION_DECAY * dt)

        if self.satiety <= 0 or self.hydration <= 0:
            self.die()
            return

        self._consume()

        if self.working:
            self.work_time -= dt

            if not self.working:
                if self.goal is Goal.CRAFT:
                    self._finish_crafting(world)
                else:
                    self._finish_gathering(world)

            return

        if self.path:
            self._walk(dt)

            if not self.path:
                self._arrive(world)

            return

        self.rest_time -= dt

        # An urgent need interrupts the rest.
        if self.rest_time <= 0 or self._missing_needs():
            self._decide(world)

    def die(self):
        self.alive = False
        self.path.clear()
        self.goal = Goal.REST
        self.target_item = None
        self.work_time = 0.0

    def _need(self, item):
        attribute, _ = NOURISHMENT[item]

        return getattr(self, attribute)

    def _supply(self, attribute):
        '''
        Units in the inventory that restore the given need.
        '''
        return sum(
            self.inventory.count(item)
            for item, (restores, _) in NOURISHMENT.items()
            if restores == attribute
        )

    def _consume(self):
        '''
        Eats or drinks one unit of whatever is low and in the inventory,
        preferring the most nourishing item.
        '''
        consumed = set()

        for item, (attribute, _) in NOURISHMENT.items():
            if attribute in consumed:
                continue

            if getattr(self, attribute) <= SEEK_THRESHOLD and self.inventory.remove(item):
                self._restore(item)
                consumed.add(attribute)

    def _restore(self, item):
        attribute, amount = NOURISHMENT[item]
        setattr(self, attribute, min(FULL, getattr(self, attribute) + amount))

    def _missing_needs(self):
        '''
        Needs that are low with nothing in the inventory to restore
        them, most urgent first.
        '''
        missing = [
            attribute for attribute in SOURCES
            if getattr(self, attribute) <= SEEK_THRESHOLD and not self._supply(attribute)
        ]

        return sorted(missing, key=lambda attribute: getattr(self, attribute))

    def _decide(self, world):
        for attribute in self._missing_needs():
            if self._go_gather(SOURCES[attribute], world):
                return

        if self.inventory.space > 0:
            for attribute, amount in RESERVE.items():
                if self._supply(attribute) < amount and self._go_gather(SOURCES[attribute], world):
                    return

        # Bread feeds more than raw wheat, so wheat becomes bread as long
        # as at least one water is left afterwards.
        if can_craft(self.inventory, Item.BREAD) and self.inventory.count(Item.WATER) > 1:
            self.start_crafting(Item.BREAD)
            return

        self._wander(world)

    def start_crafting(self, item):
        '''
        Starts making the item where the human stands. Returns False if
        an input is missing.
        '''
        if not can_craft(self.inventory, item):
            return False

        self.path.clear()
        self.goal = Goal.CRAFT
        self.target_item = item
        self.work_time = RECIPES[item].seconds

        return True

    def plant_wheat(self, world):
        '''
        Plants one wheat from the inventory on the human's tile. Returns
        the new plant, or None if there is no wheat or the tile cannot
        be planted.
        '''
        x, y = self.tile

        if not self.inventory.has(Item.WHEAT) or not can_plant(world, x, y):
            return None

        self.inventory.remove(Item.WHEAT)

        return plant(world, x, y)

    def _go_gather(self, item, world):
        path = find_path(world, self.tile, lambda x, y: can_gather(world, x, y, item))

        if path is None:
            return False

        self.goal = Goal.GATHER
        self.target_item = item
        self.path = path

        # Already there.
        if not path:
            self._arrive(world)

        return True

    def _wander(self, world):
        rng = world.rng
        target = (
            self.tile[0] + rng.randint(-WANDER_DISTANCE, WANDER_DISTANCE),
            self.tile[1] + rng.randint(-WANDER_DISTANCE, WANDER_DISTANCE)
        )
        path = find_path(world, self.tile, lambda x, y: (x, y) == target, WANDER_DISTANCE * 2)

        if path:
            self.goal = Goal.WANDER
            self.target_item = None
            self.path = path
        else:
            self._rest(world)

    def _rest(self, world):
        self.goal = Goal.REST
        self.target_item = None
        self.rest_time = world.rng.uniform(*REST_SECONDS)

    def _walk(self, dt):
        distance = WALK_SPEED * dt

        while distance > 0 and self.path:
            tx, ty = self.path[0]
            dx, dy = tx - self.x, ty - self.y
            remaining = math.hypot(dx, dy)

            if remaining:
                self.facing = _facing(dx, dy)

            if remaining <= distance:
                self.x, self.y = tx, ty
                self.path.pop(0)
                distance -= remaining
            else:
                self.x += dx / remaining * distance
                self.y += dy / remaining * distance
                distance = 0

    def _arrive(self, world):
        x, y = self.tile

        if self.goal is Goal.GATHER and can_gather(world, x, y, self.target_item):
            self.work_time = GATHER_SECONDS[self.target_item]

            if self.target_item is Item.WATER:
                self._face_water(world, x, y)

            return

        # The target was gone (someone else harvested it first): a short
        # rest, then the human decides again.
        self._rest(world)

    def _finish_gathering(self, world):
        item = self.target_item
        x, y = self.tile
        gained = gather(world, x, y, item)
        added = self.inventory.add(item, gained)

        # With a full inventory, food and water are consumed on the spot.
        if gained and not added and item in NOURISHMENT:
            self._restore(item)

        self._consume()

        # Water does not run out: keep filling up while there is room.
        wants_more = item is Item.WATER and self.inventory.count(item) < RESERVE['hydration']

        if added and wants_more and self.inventory.space > 0 and can_gather(world, x, y, item):
            self.work_time = GATHER_SECONDS[item]
            return

        self._rest(world)

    def _finish_crafting(self, world):
        # Fails if an input was eaten or drunk while working.
        craft(self.inventory, self.target_item)
        self._rest(world)

    def _face_water(self, world, x, y):
        for dx, dy in NEIGHBORS:
            if world.in_bounds(x + dx, y + dy) and world.terrain_at(x + dx, y + dy) is Terrain.WATER:
                self.facing = _facing(dx, dy)
                return


def _facing(dx, dy):
    if abs(dx) >= abs(dy):
        return Facing.LEFT if dx < 0 else Facing.RIGHT

    return Facing.UP if dy < 0 else Facing.DOWN


def spawn_humans(world, count):
    '''
    Places humans on random walkable tiles, with satiety and hydration
    already partly spent so they do not all get hungry at the same
    moment.
    '''
    rng = world.rng
    humans = []

    while len(humans) < count:
        x, y = rng.randrange(world.width), rng.randrange(world.height)

        if not world.terrain_at(x, y).walkable:
            continue

        human = Human(len(world.humans) + len(humans), x, y)
        human.satiety = rng.uniform(SEEK_THRESHOLD, FULL)
        human.hydration = rng.uniform(SEEK_THRESHOLD, FULL)
        human.rest_time = rng.uniform(*REST_SECONDS)
        humans.append(human)

    world.humans.extend(humans)

    return humans
