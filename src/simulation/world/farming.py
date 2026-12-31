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

# Every FLOWER_INTERVAL seconds, each flower has FLOWER_SPREAD chance
# to sow another on a free grass tile next to it. With no flowers left,
# none come back.
FLOWER_INTERVAL = 60
FLOWER_SPREAD = 0.1


def can_plant(world, x, y):
    '''
    Whether wheat can be planted on the tile.
    '''
    return (
        world.in_bounds(x, y)
        and world.terrain_at(x, y) in PLANTABLE
        and world.resource_at(x, y) is None
        and (x, y) not in world.territories.built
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
        node.fertilized = True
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
            world.grave_goods.pop(tile, None)
            node.growth_rate = 1.0


def spread_flowers(world):
    '''
    Flowers sow themselves on free grass next to them.
    '''
    from simulation.world.pathfinding import NEIGHBORS

    flowers = [node for node in world.resources.values() if node.kind is ResourceKind.FLOWER]

    for node in flowers:
        if world.rng.random() >= FLOWER_SPREAD:
            continue

        dx, dy = world.rng.choice(NEIGHBORS)
        x, y = node.x + dx, node.y + dy

        if world.in_bounds(x, y) and world.terrain_at(x, y) is Terrain.GRASS and world.resource_at(x, y) is None:
            world.add_resource(ResourceKind.FLOWER, x, y)
