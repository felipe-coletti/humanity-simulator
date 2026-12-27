'''
Hunger and thirst: consuming, reserves and what a human lacks.
'''

from simulation.agents.common import (
    ARRIVAL_SPARE,
    FULL,
    HYDRATION_DECAY,
    PREGNANCY_DEMAND,
    SATIETY_DECAY,
    SEEK_THRESHOLD,
    NOURISHMENT,
    SOURCES,
    WALK_SPEED,
    Goal,
)
from simulation.humanity.economy import Item
from simulation.humanity.territory import may_gather
from simulation.world import gathering
from simulation.world.pathfinding import find_path
from simulation.mindsets import decide
from simulation.agents.actions import _spare



class Needs:
    def _need(self, item):
        attribute, _ = NOURISHMENT[item]

        return getattr(self, attribute)

    def _supply(self, attribute):
        '''
        Units in the inventory that restore the given need.
        '''
        return sum(
            self.inventory.count(item)
            for item, (restores, _) in NOURISHMENT.items()
            if restores == attribute
        )

    def _consume(self):
        '''
        Eats or drinks one unit of whatever is low and in the inventory,
        preferring the most nourishing item.
        '''
        consumed = set()

        for item, (attribute, _) in NOURISHMENT.items():
            if attribute in consumed:
                continue

            if getattr(self, attribute) <= SEEK_THRESHOLD and self.inventory.remove(item):
                self._restore(item)
                consumed.add(attribute)

    def _restore(self, item):
        attribute, amount = NOURISHMENT[item]
        setattr(self, attribute, min(FULL, getattr(self, attribute) + amount))

    def _missing_needs(self):
        '''
        Needs that are low with nothing in the inventory to restore
        them, most urgent first.
        '''
        missing = [
            attribute for attribute in SOURCES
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
                believed is not None and believed[0] is kind and not believed[1]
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
