'''
Laws of the world for planting. Planting takes one wheat from whoever
plants; bread cannot be planted.
'''

from simulation.world.resources import ResourceKind
from simulation.world.terrain import Terrain


PLANTABLE = (Terrain.GRASS, Terrain.DIRT)


def can_plant(world, x, y):
    return (
        world.in_bounds(x, y)
        and world.terrain_at(x, y) in PLANTABLE
        and world.resource_at(x, y) is None
        # Nothing is planted over a grave, for now.
        and (x, y) not in world.graves
    )


def plant(world, x, y):
    '''
    Places wheat at its first stage. Returns it, or None if the tile
    cannot be planted.
    '''
    if not can_plant(world, x, y):
        return None

    return world.add_resource(ResourceKind.WHEAT, x, y, stage=0)
