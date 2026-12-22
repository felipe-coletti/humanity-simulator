'''
Laws of the world for planting. Planting takes one wheat from whoever
plants; bread cannot be planted.
'''

from simulation.world.resources import ResourceKind
from simulation.world.terrain import Terrain


PLANTABLE = (Terrain.GRASS, Terrain.DIRT)

# Wheat planted on a grave grows this many times faster, and uses the
# grave up once it is ripe.
GRAVE_GROWTH = 2.0

# Wheat planted with fertilizer grows this many times faster, until it
# is harvested.
FERTILIZER_GROWTH = 1.5

# Chance per second that a flower sows another on a free tile next to
# it, while there are fewer than the world began with (world.flowers).
# With no flowers left, none come back.
FLOWER_SPREAD = 0.005


def can_plant(world, x, y):
    return (
        world.in_bounds(x, y)
        and world.terrain_at(x, y) in PLANTABLE
        and world.resource_at(x, y) is None
    )


def plant(world, x, y, fertilized=False):
    '''
    Places wheat at its first stage. Returns it, or None if the tile
    cannot be planted.
    '''
    if not can_plant(world, x, y):
        return None

    node = world.add_resource(ResourceKind.WHEAT, x, y, stage=0)

    if fertilized:
        node.growth_rate = FERTILIZER_GROWTH

    if (x, y) in world.graves:
        node.growth_rate = GRAVE_GROWTH

    return node


def use_up_graves(world):
    '''
    Wheat grown over a grave has used it up: the grave is gone, and the
    wheat grows at the normal pace from then on.
    '''
    for tile in list(world.graves):
        node = world.resource_at(*tile)

        if node is not None and node.growth_rate > 1 and node.mature:
            world.human(world.graves.pop(tile)).grave = None
            node.growth_rate = 1.0


def spread_flowers(world, seconds):
    '''
    Flowers sow themselves on free grass next to them.
    '''
    from simulation.world.pathfinding import NEIGHBORS

    flowers = [node for node in world.resources.values() if node.kind is ResourceKind.FLOWER]
    room = world.flowers - len(flowers)

    for node in flowers:
        if room <= 0:
            return

        if world.rng.random() >= FLOWER_SPREAD * seconds:
            continue

        dx, dy = world.rng.choice(NEIGHBORS)
        x, y = node.x + dx, node.y + dy

        if world.in_bounds(x, y) and world.terrain_at(x, y) is Terrain.GRASS and world.resource_at(x, y) is None:
            world.add_resource(ResourceKind.FLOWER, x, y)
            room -= 1
