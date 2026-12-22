import random

from simulation.world.resources import GROWTH, ResourceKind
from simulation.world.terrain import Terrain
from simulation.world.world import World


NEIGHBORS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def generate_world(width, height, seed=None, humans=0):
    '''
    Builds a world with lakes, dirt patches and clustered resources.

    The same seed always produces the same world. Every resource kind
    appears at least once, since each one is the base of a future
    territory.
    '''
    if seed is None:
        seed = random.randrange(2**32)

    rng = random.Random(seed)
    world = World(width, height, seed)
    area = width * height

    for _ in range(max(2, area // 1200)):
        _paint(world, rng, Terrain.WATER, rng.randint(area // 120, area // 50))

    for _ in range(max(3, area // 600)):
        _paint(world, rng, Terrain.DIRT, rng.randint(area // 400, area // 150))

    _scatter(world, rng, ResourceKind.TREE, clusters=max(3, area // 900), radius=(4, 7), density=0.45)
    _scatter(world, rng, ResourceKind.STONE, clusters=max(2, area // 1600), radius=(2, 3), density=0.6)
    _scatter(world, rng, ResourceKind.WHEAT, clusters=max(2, area // 1600), radius=(2, 4), density=0.7, near_water=True)
    _scatter(world, rng, ResourceKind.FLOWER, clusters=max(3, area // 1200), radius=(2, 3), density=0.5)
    world.flowers = sum(node.kind is ResourceKind.FLOWER for node in world.resources.values())

    # Imported here: agents depend on the world package, so a top-level
    # import would be circular.
    from simulation.agents import spawn_humans

    spawn_humans(world, humans)

    return world


def _random_tile(world, rng):
    return rng.randrange(world.width), rng.randrange(world.height)


def _paint(world, rng, terrain, size):
    '''
    Grows an irregular blob of the given terrain from a random tile.
    '''
    start = _random_tile(world, rng)
    blob = {start}
    frontier = [start]

    while frontier and len(blob) < size:
        x, y = frontier.pop(rng.randrange(len(frontier)))

        for dx, dy in NEIGHBORS:
            tile = (x + dx, y + dy)

            if tile in blob or not world.in_bounds(*tile):
                continue

            # Skipping some neighbors makes the edges irregular.
            if rng.random() < 0.7:
                blob.add(tile)
                frontier.append(tile)

        # Keeps growing even if every neighbor was skipped.
        if not frontier:
            frontier.append(rng.choice(tuple(blob)))

    for tile in blob:
        world.set_terrain(*tile, terrain)


def _find_center(world, rng, near_water):
    candidates = []

    for _ in range(200):
        x, y = _random_tile(world, rng)

        if not world.can_place_resource(x, y):
            continue

        if not near_water or _distance_to_water(world, x, y, limit=4) is not None:
            return x, y

        candidates.append((x, y))

    return candidates[0] if candidates else None


def _distance_to_water(world, x, y, limit):
    for r in range(1, limit + 1):
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                tx, ty = x + dx, y + dy

                if world.in_bounds(tx, ty) and world.terrain_at(tx, ty) is Terrain.WATER:
                    return r

    return None


def _scatter(world, rng, kind, clusters, radius, density, near_water=False):
    placed = 0

    for _ in range(clusters):
        center = _find_center(world, rng, near_water)

        if center is None:
            continue

        cx, cy = center
        r = rng.randint(*radius)

        for x in range(cx - r, cx + r + 1):
            for y in range(cy - r, cy + r + 1):
                falloff = 1 - ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5 / (r + 1)

                if falloff > 0 and rng.random() < density * falloff:
                    if world.add_resource(kind, x, y, _initial_stage(rng, kind)):
                        placed += 1

    # Guarantees at least one of each kind.
    while placed == 0:
        x, y = _random_tile(world, rng)

        if world.add_resource(kind, x, y, _initial_stage(rng, kind)):
            placed += 1


def _initial_stage(rng, kind):
    growth = GROWTH.get(kind)

    return rng.randrange(growth.stages) if growth else 0
