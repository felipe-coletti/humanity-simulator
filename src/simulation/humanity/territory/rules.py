'''
Laws of society about territory: what humans may do without breaking
the rules in force. They are not physical limits (those are the laws
of the world, in simulation/world): breaking them is possible, and
will be part of disobedience.
'''

from simulation.humanity.economy.items import Item
from simulation.world.gathering import SOURCES


def may_gather(world, human, x, y, for_ruler=False):
    '''
    Nobody gathers in someone else's territory. Walking through it is
    allowed. A worker gathers in their ruler's territory, but only for
    the ruler's store (for_ruler), never for themselves.
    '''
    territory = world.territories.at(x, y)

    if territory is None or territory.owner == human.id:
        return True

    return for_ruler and human.employer == territory.owner


def may_claim(world, human):
    '''
    Territorial right comes, at first, from the ability to enforce a
    claim by force: only the armed claim, one territory each.
    '''
    return human.armed and world.territories.of(human.id) is None


def may_extend(world, human):
    '''
    A ruler grows their territory by the same means they claimed it:
    armed, and in person.
    '''
    return human.armed and world.territories.of(human.id) is not None


def claimable_source(world, x, y, item, owner):
    '''
    A free tile that is a source of the item (a stone, a tree or wheat,
    or a shore for water) whose square would take no one else's land.
    '''
    if not world.in_bounds(x, y) or world.territories.at(x, y) is not None:
        return False

    if not world.territories.free_for(owner, (x, y)):
        return False

    return is_source(world, x, y, item)


def attached_source(world, x, y, item, territory):
    '''
    A free source of the item near the territory, from which it can
    grow without a gap: some rectangle around the source touches the
    territory and takes no one else's land.
    '''
    if not world.in_bounds(x, y) or world.territories.at(x, y) is not None:
        return False

    if not is_source(world, x, y, item):
        return False

    return world.territories.attached_extension(territory, (x, y)) is not None


def is_source(world, x, y, item):
    '''
    Whether the tile is a source of the item.
    '''
    if item is Item.WATER:
        return world.next_to_water(x, y)

    node = world.resource_at(x, y)

    return node is not None and node.kind is SOURCES[item]


def may_buy(world, human, item):
    '''
    Once the institution exists, rulers keep stone and wood from their
    workers, so they cannot make spears and claim property. Prices are
    impartial; the rules of property are not.
    '''
    restricted = world.institution is not None and human.employer is not None

    return not (restricted and item in (Item.STONE, Item.WOOD))
