from dataclasses import dataclass, field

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

    # Wood each founder still owes for the building, by ruler id; whoever
    # inherits a founder's land inherits its part.
    owed: dict = field(default_factory=dict)

    # How much each founder gained by the change, splitting the cost.
    gains: dict = field(default_factory=dict)

    # Wood brought to the work, where it is piled, and the building's
    # top-left tile once built.
    wood: int = 0
    pile: tuple = None
    site: tuple = None

    @property
    def built(self):
        '''
        Whether its building stands.
        '''
        return self.site is not None

    @property
    def door(self):
        '''
        Where the institution is used: below its middle once built, the
        pile before.
        '''
        if self.site is None:
            return self.pile

        from simulation.humanity.territory.buildings import INSTITUTION_DOOR

        return self.site[0] + INSTITUTION_DOOR[0], self.site[1] + INSTITUTION_DOOR[1]


def wealth(world, ruler, territory, price):
    '''
    What a ruler holds, in its store and on itself, at the given prices.
    '''
    goods = list(territory.store.items()) + list(ruler.inventory.items())

    return sum(price(world, item) * amount for item, amount in goods)


# Fewest living rulers for a balance of power.
MIN_RULERS = 3

# Loss a ruler accumulates buying from other rulers at prices by force,
# against prices by scarcity, before it has reason to want the
# institution.
LOSS_LIMIT = 40


def founders(world):
    '''
    Rulers need no institution while one of them can still impose prices
    on the rest. It may come once there are at least MIN_RULERS, a living
    ruler has lost LOSS_LIMIT buying from other rulers at prices by
    force, so they fall on the rulers themselves, and no ruler with its
    guards would beat all the others together.

    Then each ruler compares its share of the rulers' wealth at prices by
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

    if len(rulers) < MIN_RULERS or sum(by_force) <= 0 or sum(by_scarcity) <= 0:
        return None

    if max(world.ruler_losses.get(ruler.id, 0.0) for ruler, _ in rulers) < LOSS_LIMIT:
        return None

    everyone = [ruler for ruler, _ in rulers]

    for ruler in everyone:
        others = [other for other in everyone if other is not ruler]

        if odds(side(world, [ruler]), side(world, others))[0] > 0.5:
            return None

    gainers, losers = [], []

    for (ruler, _), forced, scarce in zip(rulers, by_force, by_scarcity, strict=True):
        gains = scarce / sum(by_scarcity) > forced / sum(by_force)
        (gainers if gains else losers).append(ruler)

    if not gainers:
        return None

    if losers and odds(side(world, gainers), side(world, losers))[0] <= 0.5:
        return None

    return tuple(sorted(ruler.id for ruler in gainers))


def gains_of(world, ids):
    '''
    How much each ruler's share of the rulers' wealth grows from prices
    by force to prices by scarcity.
    '''
    rulers = [
        (world.human(territory.owner), territory)
        for territory in world.territories
        if world.human(territory.owner) is not None and world.human(territory.owner).alive
    ]
    by_force = [wealth(world, ruler, territory, force_value) for ruler, territory in rulers]
    by_scarcity = [wealth(world, ruler, territory, scarcity_value) for ruler, territory in rulers]
    forced_total, scarce_total = sum(by_force) or 1, sum(by_scarcity) or 1

    return {
        ruler.id: max(0.0, scarce / scarce_total - forced / forced_total)
        for (ruler, _), forced, scarce in zip(rulers, by_force, by_scarcity, strict=True)
        if ruler.id in ids
    }


def side(world, rulers):
    '''
    Strengths of rulers and their armed guards: the guards fight first.
    '''
    guards = [guard for ruler in rulers for guard in guards_of(world, ruler)]

    return [guard.fighting_strength() for guard in guards] + [ruler.fighting_strength() for ruler in rulers]
