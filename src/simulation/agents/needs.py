'''
Hunger and thirst: consuming, reserves and what a human lacks.
'''

from simulation.agents.actions import _spare
from simulation.agents.common import (
    ARRIVAL_SPARE,
    FULL,
    HYDRATION_DECAY,
    NOURISHMENT,
    PREGNANCY_DEMAND,
    SATIETY_DECAY,
    SEEK_THRESHOLD,
    SOURCES,
    WALK_SPEED,
    Goal,
)
from simulation.humanity.economy import Item
from simulation.humanity.economy.barter import tradable
from simulation.humanity.economy.prices import dear, value
from simulation.humanity.territory import may_gather
from simulation.mindsets import decide
from simulation.world import gathering
from simulation.world.pathfinding import find_path


class Needs:
    '''
    Hunger and thirst: eating, reserves and getting food and water.
    '''

    def _need(self, item):
        attribute, _ = NOURISHMENT[item]

        return getattr(self, attribute)

    def _supply(self, attribute):
        '''
        Units in the inventory that restore the given need.
        '''
        return sum(self.inventory.count(item) for item, (restores, _) in NOURISHMENT.items() if restores == attribute)

    def _consume(self, world=None):
        '''
        Eats or drinks one unit of whatever is low and in the inventory,
        preferring the most nourishing item. Carrying more than its
        reserve, it eats and drinks what is beyond it until full: past
        100, the rest lost, or only what fits, as its mindset has it. It
        keeps what it has to pay: while it gets the means to buy
        something, or is on the way to, it eats nothing beyond its
        reserve; owing a store, only while what is left still covers the
        debt, unless it defies. Nor does it eat the wheat it is taking to
        plant. What it carries for a store is apart (see load). While an
        item is dear, it keeps its surplus to sell instead, if it may
        sell it: after the bread monopoly, rulers and their workers sell
        wheat only by defying.
        '''
        keeping = (
            self.paying
            or self.goal in (Goal.PLANT, Goal.TRADE, Goal.SEEDS, Goal.ARM, Goal.SMUGGLE)
            or self.fetch_payment is not None
        )
        owed = 0.0 if world is None or self.defiant else self._owed(world)

        consumed = set()

        for item, (attribute, amount) in NOURISHMENT.items():
            if attribute in consumed:
                continue

            level = getattr(self, attribute)
            low = level <= SEEK_THRESHOLD
            spare = (
                world is not None
                and not keeping
                and not self.set_aside.get(item)
                and level < FULL
                and self._supply(attribute) > self._reserve(attribute, world)
                and not (dear(world, item) and (tradable(world, item, self._free(world)) or self.defiant))
                and (not owed or self._worth(world) - value(world, item) >= owed)
                and (level + amount <= FULL or decide(world, self, 'eats_past_full'))
            )

            if (low or spare) and self.inventory.remove(item):
                self._restore(item)
                consumed.add(attribute)

    def _owed(self, world):
        '''
        What it owes the stores, or the institution once it holds the
        credit.
        '''
        if world.financial is not None:
            return max(0.0, -world.accounts.get(self.id, 0.0))

        return sum(max(0.0, -territory.ledger.get(self.id, 0.0)) for territory in world.territories)

    def _worth(self, world):
        '''
        What what it carries would pay, at today's prices.
        '''
        return sum(
            units * value(world, item)
            for item, units in self.inventory.items()
            if tradable(world, item, self._free(world))
        )

    def _restore(self, item):
        attribute, amount = NOURISHMENT[item]
        setattr(self, attribute, min(FULL, getattr(self, attribute) + amount))

    def _missing_needs(self):
        '''
        Needs that are low with nothing in the inventory to restore
        them, most urgent first.
        '''
        missing = [
            attribute
            for attribute in SOURCES
            if getattr(self, attribute) <= SEEK_THRESHOLD and not self._supply(attribute)
        ]

        return sorted(missing, key=lambda attribute: getattr(self, attribute))

    def _wait_to_gather(self, item, world, route):
        '''
        With every plant it may gather still green, waits beside the
        nearest one if it ripens before the nearest store selling the
        need can be reached. If another harvests it first, it weighs
        again.
        '''
        kind = gathering.SOURCES.get(item)

        def green(x, y):
            believed = self._believed(world, x, y) if self._seen(world, x, y) else None

            return (
                believed is not None
                and believed[0] is kind
                and not believed[1]
                and (may_gather(world, self, x, y, self.restocking) or self._defies_at(world, x, y))
            )

        if kind is None or item is Item.WATER:
            return False

        path = find_path(world, self.tile, green)

        if path is None:
            return False

        target = path[-1] if path else self.tile
        ready = max(len(path) / WALK_SPEED, self._ripe_in_believed(world, *target))

        if route is not None and len(route[0]) / WALK_SPEED <= ready:
            return False

        self.goal = Goal.WAIT
        self.target_item = item
        self.path = path

        return True

    def _short_on(self, path, world=None):
        '''
        Needs that would run out on the way: their level plus what it
        carries for them, minus what the walk takes, below nothing. The
        need the walk is for does not count: going for it is the answer.
        On Christmas it walks at the pace of the children it raises, and
        what it carries must also cover what each of them would lack.
        '''
        children = self._raised_children(world)
        seconds = self._walk_seconds(path, world)
        demand = PREGNANCY_DEMAND if self.pregnant else 1
        served = NOURISHMENT[self.target_item][0] if self.target_item in NOURISHMENT else None
        short = []

        for attribute, decay in (('satiety', SATIETY_DECAY), ('hydration', HYDRATION_DECAY)):
            if attribute == served:
                continue

            carried = sum(
                self.inventory.count(item) * amount
                for item, (restores, amount) in NOURISHMENT.items()
                if restores == attribute
            )

            spare = _spare(attribute) if not carried else ARRIVAL_SPARE

            lacking = decay * demand * (seconds + spare) - getattr(self, attribute)
            lacking = max(0.0, lacking) if children else lacking
            lacking += sum(max(0.0, decay * (seconds + spare) - getattr(child, attribute)) for child in children)

            if carried - lacking < 0:
                short.append(attribute)

        return short

    def _check_trip(self, world):
        '''
        Whenever it sets out for a new place, a human checks that its
        needs last the way; if one would not, it gets that one first.
        '''
        if self.checking_trip or not self.path:
            return

        self.checking_trip = True

        try:
            for attribute in self._short_on(self.path, world):
                if self._provide(attribute, world, urgent=True):
                    return
        finally:
            self.checking_trip = False

    def _provide(self, attribute, world, urgent=False):
        '''
        Gets food or water: from its own store or its ruler's if it
        reaches it before the need runs out, by gathering where it may,
        by buying, from a store too far if nothing else works, and, only
        when the need is urgent and nothing else does, by offering to
        work for a ruler.
        '''
        if self._go_home_for(attribute, world, self._own_territory(world)):
            return True

        if self._go_home_for(attribute, world, self._employer_territory(world)):
            return True

        # What lies in graves: before anything else, or, by a mindset
        # that does not turn to graves first, only when nothing else
        # works.
        graves_first = decide(world, self, 'graves_first')

        if graves_first and self._go_grave_for(attribute, world):
            return True

        if self._go_gather(SOURCES[attribute], world):
            return True

        route = self._buy_route(attribute, world)

        # Only hunger is worth waiting for, not a reserve.
        if urgent and self._wait_to_gather(SOURCES[attribute], world, route):
            return True

        if self._go_buy(attribute, world, route):
            return True

        for territory in (self._own_territory(world), self._employer_territory(world)):
            if self._go_home_for(attribute, world, territory, far=True):
                return True

        if not graves_first and self._go_grave_for(attribute, world, far=True):
            return True

        if not urgent:
            return False

        # The ruler's store cannot keep them: the worker leaves.
        if self.employer is not None:
            self.employer = None

        return self._go_join(attribute, world)


def ripe_in(node):
    '''
    Seconds until a plant is ripe.
    '''
    if node.mature:
        return 0.0

    left = (node.max_stage - node.stage) * node.growth.seconds_per_stage - node.growth_time

    return left / node.growth_rate
