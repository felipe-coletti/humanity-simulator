'''
Taking what lies in graves: food or water for oneself, and goods for a
store. It follows the land's rules, like gathering there: on someone
else's land only stealing. A mindset that does not turn to graves first
takes from them only when it knows no other way (see simulation.mindsets).
'''

from simulation.agents.common import FOODS, Goal
from simulation.humanity.territory.rules import may_gather
from simulation.world.graves import holds
from simulation.world.pathfinding import find_path


class Graves:
    '''
    Taking what lies in graves.
    '''

    def _may_take_from(self, world, x, y, item, for_ruler=None, believed=True):
        '''
        Whether it may take the item from a grave there: as far as it
        knows, or, with believed false, as it is.
        '''
        if for_ruler is None:
            for_ruler = self.restocking

        found = self._believes_in_grave(world, x, y, item) if believed else holds(world, x, y, item)

        return found and (may_gather(world, self, x, y, for_ruler) or self._defies_at(world, x, y))

    def _go_grave_for(self, attribute, world, far=False):
        '''
        Walks to the nearest grave it knows holding food or water for the
        need, best food first, if it reaches it before the need runs out
        or, with far, wherever it is.
        '''
        if self.inventory.space <= 0:
            return False

        for item in FOODS[attribute]:
            path = find_path(
                world, self.tile, lambda x, y, item=item: self._may_take_from(world, x, y, item, for_ruler=False)
            )

            if path is not None and (far or self._reaches(attribute, path, gathering=False)):
                return self._set_out_to_take(item, path, world)

        return False

    def _go_grave_into(self, territory, world, items):
        '''
        Walks to a grave in the territory holding one of the items, in
        order, to carry it to the store.
        '''
        if self.inventory.space <= 0:
            return False

        for item in items:
            path = find_path(
                world,
                self.tile,
                lambda x, y, item=item: (
                    (x, y) in territory.tiles and self._may_take_from(world, x, y, item, for_ruler=True)
                ),
            )

            if path is not None:
                self.deposit_to = territory.id

                return self._set_out_to_take(item, path, world)

        return False

    def _set_out_to_take(self, item, path, world):
        self.goal = Goal.GATHER
        self.target_item = item
        self.from_grave = True
        self.path = path

        if not path:
            self._arrive(world)

        return True
