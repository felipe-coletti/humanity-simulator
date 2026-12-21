'''
Laws of society about territory: what humans may do without breaking
the rules in force. They are not physical limits (those are the laws
of the world, in simulation/world): breaking them is possible, and
will be part of disobedience.
'''

from simulation.economy.items import Item
from simulation.world.gathering import SOURCES


def may_gather(world, human, x, y):
    '''
    Nobody gathers in someone else's territory. Walking through it is
    allowed.
    '''
    territory = world.territories.at(x, y)

    return territory is None or territory.owner == human.id


def may_claim(world, human):
    '''
    Territorial right comes, at first, from the ability to enforce a
    claim by force: only the armed claim, one territory each.
    '''
    return human.armed and world.territories.of(human.id) is None


def claimable_source(world, x, y, item):
    '''
    A free tile that is a source of the item: a stone, a tree or wheat,
    or a shore for water.
    '''
    if not world.in_bounds(x, y) or world.territories.at(x, y) is not None:
        return False

    if item is Item.WATER:
        return world.next_to_water(x, y)

    node = world.resource_at(x, y)

    return node is not None and node.kind is SOURCES[item]
