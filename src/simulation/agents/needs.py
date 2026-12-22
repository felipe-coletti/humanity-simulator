'''
Hunger and thirst: consuming, reserves and what a human lacks.
'''

from simulation.agents.common import (
    FULL,
    SEEK_THRESHOLD,
    NOURISHMENT,
    SOURCES,
)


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

    def _provide(self, attribute, world, urgent=False):
        '''
        Gets food or water: from its own store or its ruler's, by
        gathering where it may, by buying, and, only when the need is
        urgent and nothing else works, by offering to work for a ruler.
        '''
        if self._go_home_for(attribute, world, self._own_territory(world)):
            return True

        if self._go_home_for(attribute, world, self._employer_territory(world)):
            return True

        if self._go_gather(SOURCES[attribute], world):
            return True

        if self._go_buy(attribute, world):
            return True

        if not urgent:
            return False

        # The ruler's store cannot keep them: the worker leaves.
        if self.employer is not None:
            self.employer = None

        return self._go_join(attribute, world)
