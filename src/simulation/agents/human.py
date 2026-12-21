import math
from dataclasses import dataclass, field
from enum import Enum

from simulation.world.pathfinding import NEIGHBORS, find_path
from simulation.world.resources import ResourceKind
from simulation.world.terrain import Terrain


# Satiety and hydration go from FULL down to 0. Reaching 0 kills.
FULL = 100

# Points lost per second.
SATIETY_DECAY = 0.8
HYDRATION_DECAY = 1.4

# At or below this, the human goes after food or water.
SEEK_THRESHOLD = 55

# Satiety a mature wheat plant gives. Eating it takes the plant back to
# its first stage.
WHEAT_NOURISHMENT = 60

# Tiles per second.
WALK_SPEED = 2.5

# How far a wandering human goes, in tiles, and how long it rests
# between walks, in seconds.
WANDER_DISTANCE = 6
REST_SECONDS = (0.5, 2.5)


class Goal(Enum):
    REST = 'rest'
    WANDER = 'wander'
    DRINK = 'drink'
    EAT = 'eat'


class Facing(Enum):
    DOWN = 0
    LEFT = 1
    RIGHT = 2
    UP = 3


@dataclass
class Human:
    '''
    For now a human only survives: it wanders, drinks next to water and
    eats mature wheat straight from the plant. Gathering, inventories
    and everything social come later.
    '''

    id: int

    # Position in tiles: (3, 4) is the center of tile (3, 4).
    x: float
    y: float

    satiety: float = FULL
    hydration: float = FULL
    alive: bool = True

    goal: Goal = Goal.REST
    facing: Facing = Facing.DOWN
    path: list = field(default_factory=list)
    rest_time: float = 0.0

    @property
    def tile(self):
        return round(self.x), round(self.y)

    @property
    def moving(self):
        return bool(self.path)

    def update(self, dt, world):
        if not self.alive:
            return

        self.satiety = max(0.0, self.satiety - SATIETY_DECAY * dt)
        self.hydration = max(0.0, self.hydration - HYDRATION_DECAY * dt)

        if self.satiety <= 0 or self.hydration <= 0:
            self.die()
            return

        if self.path:
            self._walk(dt)

            if not self.path:
                self._arrive(world)

            return

        self.rest_time -= dt

        # An urgent need interrupts the rest.
        if self.rest_time <= 0 or self._urgent_need() is not None:
            self._decide(world)

    def die(self):
        self.alive = False
        self.path.clear()
        self.goal = Goal.REST

    def _urgent_need(self):
        needs = [
            (self.hydration, Goal.DRINK),
            (self.satiety, Goal.EAT)
        ]
        value, goal = min(needs, key=lambda need: need[0])

        return goal if value <= SEEK_THRESHOLD else None

    def _decide(self, world):
        need = self._urgent_need()

        if need is not None:
            path = find_path(world, self.tile, self._goal_test(world, need))

            if path is not None:
                self._start(need, path, world)
                return

        self._wander(world)

    def _goal_test(self, world, goal):
        if goal is Goal.DRINK:
            return lambda x, y: _next_to_water(world, x, y)

        return lambda x, y: _has_mature_wheat(world, x, y)

    def _wander(self, world):
        rng = world.rng
        target = (
            self.tile[0] + rng.randint(-WANDER_DISTANCE, WANDER_DISTANCE),
            self.tile[1] + rng.randint(-WANDER_DISTANCE, WANDER_DISTANCE)
        )
        path = find_path(world, self.tile, lambda x, y: (x, y) == target, WANDER_DISTANCE * 2)

        if path:
            self._start(Goal.WANDER, path, world)
        else:
            self._rest(world)

    def _start(self, goal, path, world):
        self.goal = goal
        self.path = path

        # Already there.
        if not path:
            self._arrive(world)

    def _rest(self, world):
        self.goal = Goal.REST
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

        if self.goal is Goal.DRINK and _next_to_water(world, x, y):
            self.hydration = FULL
            self._face_water(world, x, y)

        elif self.goal is Goal.EAT and _has_mature_wheat(world, x, y):
            wheat = world.resource_at(x, y)
            wheat.stage = 0
            wheat.growth_time = 0.0
            self.satiety = min(FULL, self.satiety + WHEAT_NOURISHMENT)

        # If the target was gone (someone else ate the wheat), the rest
        # is short and the human decides again.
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


def _next_to_water(world, x, y):
    return any(
        world.in_bounds(x + dx, y + dy) and world.terrain_at(x + dx, y + dy) is Terrain.WATER
        for dx, dy in NEIGHBORS
    )


def _has_mature_wheat(world, x, y):
    node = world.resource_at(x, y)

    return node is not None and node.kind is ResourceKind.WHEAT and node.mature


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
