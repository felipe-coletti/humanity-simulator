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


def can_plant(world, x, y):
    return (
        world.in_bounds(x, y)
        and world.terrain_at(x, y) in PLANTABLE
        and world.resource_at(x, y) is None
    )


def plant(world, x, y):
    '''
    Places wheat at its first stage. Returns it, or None if the tile
    cannot be planted.
    '''
    if not can_plant(world, x, y):
        return None

    node = world.add_resource(ResourceKind.WHEAT, x, y, stage=0)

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
