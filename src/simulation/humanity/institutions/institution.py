from dataclasses import dataclass

from simulation.humanity.economy.prices import force_value, scarcity_value
from simulation.humanity.territory.conflict import guards_of, odds


@dataclass
class Institution:
    '''
    The first impartial system: the value of a resource depends on how
    scarce it is, never on who owns it. It does not make society equal:
    the rulers keep their territories.
    '''

    # Seconds of simulated time when it was founded.
    founded_at: float

    # Rulers who founded it.
    founders: tuple


def wealth(world, ruler, territory, price):
    '''
    What a ruler holds, in its store and on itself, at the given prices.
    '''
    goods = list(territory.store.items()) + list(ruler.inventory.items())

    return sum(price(world, item) * amount for item, amount in goods)


def founders(world):
    '''
    Each ruler compares its share of the rulers' wealth at prices by
    force and at prices by scarcity. Those whose share grows with
    scarcity found the institution, once their rulers and armed guards
    together would beat those whose share shrinks (a chance above 0.5,
    as in a fight). Returns the founders' ids, or None.
    '''
    if world.institution is not None:
        return None

    rulers = []

    for territory in world.territories:
        ruler = world.human(territory.owner)

        if ruler is not None and ruler.alive:
            rulers.append((ruler, territory))

    by_force = [wealth(world, ruler, territory, force_value) for ruler, territory in rulers]
    by_scarcity = [wealth(world, ruler, territory, scarcity_value) for ruler, territory in rulers]

    if len(rulers) < 2 or sum(by_force) <= 0 or sum(by_scarcity) <= 0:
        return None

    gainers, losers = [], []

    for (ruler, _), forced, scarce in zip(rulers, by_force, by_scarcity):
        gains = scarce / sum(by_scarcity) > forced / sum(by_force)
        (gainers if gains else losers).append(ruler)

    if not gainers:
        return None

    if losers and odds(side(world, gainers), side(world, losers))[0] <= 0.5:
        return None

    return tuple(sorted(ruler.id for ruler in gainers))


def side(world, rulers):
    '''
    Strengths of rulers and their armed guards: the guards fight first.
    '''
    guards = [guard for ruler in rulers for guard in guards_of(world, ruler)]

    return [guard.fighting_strength() for guard in guards] + [ruler.fighting_strength() for ruler in rulers]
