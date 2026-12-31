'''
What the dead carried, for themselves or for a store, stays in their
grave until someone takes it, or until wheat grown over the grave uses
it up.
'''

from collections import Counter


# Seconds to take what lies in a grave.
TAKE_SECONDS = 1.0


def leave(world, human, tile):
    '''
    Moves everything the human carried into the grave on the tile.
    '''
    goods = Counter()

    for carried in (human.inventory, human.load):
        for item, count in carried.items():
            goods[item] += count
            carried.remove(item, count)

    if goods:
        world.grave_goods[tile] = goods


def holds(world, x, y, item):
    '''
    Whether the grave there holds the item.
    '''
    return world.grave_goods.get((x, y), {}).get(item, 0) > 0


def take(world, x, y, item, room):
    '''
    Takes as much of the item as fits in the room and returns how much.
    '''
    goods = world.grave_goods.get((x, y))

    if not goods:
        return 0

    taken = max(0, min(goods[item], room))
    goods[item] -= taken

    if goods[item] <= 0:
        del goods[item]

    if not goods:
        del world.grave_goods[(x, y)]

    return taken
