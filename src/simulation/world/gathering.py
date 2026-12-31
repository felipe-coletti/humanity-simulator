'''
Laws of the world for gathering: what a tile yields and how long it
takes. Whether someone is allowed to gather there is a law of society,
not decided here.
'''

from simulation.humanity.economy.items import Item
from simulation.world.resources import ResourceKind


# Seconds of work for one gathering.
GATHER_SECONDS = {Item.WATER: 1.0, Item.WHEAT: 2.0, Item.STONE: 3.0, Item.WOOD: 4.0, Item.FLOWER: 1.0}

# Units one gathering yields.
YIELD = {Item.WATER: 2, Item.WHEAT: 2, Item.STONE: 1, Item.WOOD: 3, Item.FLOWER: 1}

# Resource each item comes from. Water comes from the terrain instead:
# it is gathered from a tile next to water.
SOURCES = {
    Item.WHEAT: ResourceKind.WHEAT,
    Item.STONE: ResourceKind.STONE,
    Item.WOOD: ResourceKind.TREE,
    Item.FLOWER: ResourceKind.FLOWER,
}


def can_gather(world, x, y, item):
    '''
    Whether the item can be gathered on the tile.
    '''
    if item is Item.WATER:
        return world.in_bounds(x, y) and world.next_to_water(x, y)

    node = world.resource_at(x, y)

    # Plants only yield when mature; stone is always "mature".
    return node is not None and node.kind is SOURCES[item] and node.mature


def gather(world, x, y, item):
    '''
    Takes the item from the tile and returns how many units it yields
    (0 if there is nothing to gather there). Harvested plants go back to
    their first stage; a stone deposit disappears once empty.
    '''
    if not can_gather(world, x, y, item):
        return 0

    if item is not Item.WATER:
        node = world.resource_at(x, y)

        if node.growth is not None:
            node.stage = 0
            node.growth_time = 0.0

            # Fertilizer lasts until the harvest.
            node.growth_rate = 1.0
            node.fertilized = False

        if node.remaining is not None:
            node.remaining -= 1

            if node.remaining <= 0:
                world.remove_resource(x, y)

    return YIELD[item]
