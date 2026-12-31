'''
Rulers, workers and stores: keep in exchange for work.
'''

from simulation.agents.common import (
    FOODS,
    HARDSHIP_LIMIT,
    RULER_CARRY,
    SOURCES,
    Goal,
    offers_keep,
    stock_target,
)
from simulation.humanity.economy import Item
from simulation.humanity.institutions.building import deliver, owes
from simulation.humanity.territory.buildings import STORE_COST, bring_wood, room, wants_wood
from simulation.mindsets import decide
from simulation.world.events import Kind
from simulation.world.pathfinding import find_path


class Labor:
    '''
    Working for a ruler and keeping a store.
    '''

    def _free(self, world):
        '''
        No territory and no employer: bound by no ruler's decisions.
        '''
        return self.employer is None and self._own_territory(world) is None

    def _own_territory(self, world):
        return world.territories.of(self.id)

    def _at_home(self, world):
        territory = self._own_territory(world)

        return territory is not None and self.tile in territory.tiles

    def _employer_territory(self, world):
        if self.employer is None:
            return None

        return world.territories.of(self.employer)

    def _take_from(self, store, world=None):
        '''
        Takes from a store the food and water missing for the reserve.
        Returns how much it took.
        '''
        taken = 0

        for attribute, goods in FOODS.items():
            for good in goods:
                while (
                    self._supply(attribute) < self._reserve(attribute, world)
                    and self.inventory.space > 0
                    and store.remove(good)
                ):
                    self.inventory.add(good, 1)
                    taken += 1

        return taken

    def _tend_store(self, world):
        '''
        A ruler inside their territory takes from the store what it
        needs, and leaves there what it has to sell and whatever else it
        carries beyond its reserve and what it pays with. A worker inside
        their ruler's territory takes their keep: food and water up to
        the reserve, nothing more.
        '''
        employer_territory = self._employer_territory(world)

        if employer_territory is not None and self.tile in employer_territory.tiles:
            # Kept again, the first shortage has passed.
            if self._take_from(employer_territory.store, world) and self.in_grace:
                self.grace = None
                self.in_grace = False

            if decide(world, self, 'leaves_surplus'):
                self._leave_surplus(employer_territory, world)

        if not self._at_home(world):
            return

        territory = self._own_territory(world)
        store = territory.store
        self._take_from(store, world)

        # Wood carried beyond what it pays with goes to the building.
        spare = self.inventory.count(Item.WOOD) - RULER_CARRY

        if spare > 0 and wants_wood(territory):
            self.inventory.remove(Item.WOOD, bring_wood(world, territory, spare))

        for item in territory.items:
            self._carry_to_store(item, store, room(territory), world=world)

        if decide(world, self, 'leaves_surplus'):
            self._leave_surplus(territory, world)

    def _leave_surplus(self, territory, world):
        '''
        Leaves in the store whatever else it carries beyond its reserve
        and what it pays with.
        '''
        for item, _ in self.inventory.items():
            if item not in territory.items and not self._holds_back(item, territory, world):
                self._carry_to_store(item, territory.store, room(territory), take=False, world=world)

    @staticmethod
    def _holds_back(item, territory, world):
        '''
        What a ruler keeps on itself: its spear, its fertilizer, and the
        wheat it plants while another rules wheat.
        '''
        if item in (Item.SPEAR, Item.FERTILIZER):
            return True

        return item is Item.WHEAT and Item.WHEAT not in territory.items and world.territories.ruled(Item.WHEAT)

    def _carry_to_store(self, item, store, space=float('inf'), take=True, world=None):
        # Stone and wood are carried to trade. Food and water are kept up
        # to the reserve, counting the other goods that do the same job.
        attribute = next((a for a, goods in FOODS.items() if item in goods), None)

        if attribute is None:
            carry = RULER_CARRY
        else:
            others = self._supply(attribute) - self.inventory.count(item)
            carry = max(0, self._reserve(attribute, world) - others)

        # What it set aside to pay with stays with it too.
        carry += self.set_aside.get(item, 0)
        surplus = min(self.inventory.count(item) - carry, space)

        if surplus > 0:
            self.inventory.remove(item, surplus)
            store.add(item, surplus)
        elif take:
            while self.inventory.count(item) < carry and self.inventory.space > 0 and store.remove(item):
                self.inventory.add(item, 1)

    def _go_join(self, attribute, world):
        '''
        Walks to the nearest store that has what the human needs, to
        offer work in exchange for protection. Only the unarmed do.
        '''
        goods = FOODS[attribute]

        return self._go_to_ruler(world, lambda store: any(store.has(good) for good in goods))

    def _accept_offer(self, world):
        '''
        Rulers want workers, who add to their wealth, and offer keep:
        food and water from their store. An unarmed human who spends
        most of their time paying to survive accepts the nearest offer.
        '''
        if self.hardship < HARDSHIP_LIMIT or self._own_territory(world) is not None:
            return False

        return self._go_to_ruler(world, offers_keep)

    def _go_to_ruler(self, world, accepts):
        if self.armed or self.employer is not None:
            return False

        rulers = {
            territory.door: territory
            for territory in self._known_territories(world)
            if territory.owner != self.id and accepts(territory.store)
        }

        if not rulers:
            return False

        path = find_path(world, self.tile, lambda x, y: (x, y) in rulers)

        if path is None:
            return False

        self.goal = Goal.JOIN
        self.target_item = None
        self.trade_with = rulers[path[-1] if path else self.tile].id
        self.path = path

        if not path:
            self._arrive(world)

        return True

    def _work(self, world):
        '''
        A worker gathers their ruler's resource inside the territory,
        and harvests the wheat planted there; all of it goes to the
        ruler's store.
        '''
        territory = self._employer_territory(world)

        if territory is None:
            return False

        # Wood for the store's building first, wherever it may be had.
        if wants_wood(territory) and self._go_gather_for(territory, Item.WOOD, world):
            return True

        # Then the ruler's part of the institution's wood, by one worker.
        if self._carrier(world, territory.owner) is self and self._raise(world, territory):
            return True

        # Wheat where it runs short, before the ruler's resource.
        if self._plant(world):
            return True

        if room(territory) <= 0:
            return False

        if self._gather_keep(territory, world):
            return True

        if Item.WHEAT not in territory.items and self._go_gather_into(territory, world, Item.WHEAT):
            return True

        return self._go_gather_into(territory, world)

    def _gather_keep(self, territory, world):
        '''
        With workers to keep and no food, or no water, in the store, the
        ruler and its workers gather what is missing for it, wherever
        they may gather for the ruler.
        '''
        if territory is None or room(territory) <= 0:
            return False

        if not any(human.alive and not human.child and human.employer == territory.owner for human in world.humans):
            return False

        for attribute, goods in FOODS.items():
            if not any(territory.store.has(good) for good in goods) and self._go_gather_for(
                territory, SOURCES[attribute], world
            ):
                return True

        return False

    def _go_home_for(self, attribute, world, territory, far=False):
        '''
        Walks to the store for food or water, if it reaches it before
        the need runs out or, with far, wherever it is.
        '''
        if territory is None or not any(territory.store.has(good) for good in FOODS[attribute]):
            return False

        path = find_path(world, self.tile, lambda x, y: (x, y) in territory.tiles)

        if path is None or not (far or self._reaches(attribute, path, gathering=False)):
            return False

        self.goal = Goal.HOME
        self.target_item = None
        self.path = path

        if not path:
            self._arrive(world)

        return True

    def _go_into(self, territory, world):
        path = find_path(world, self.tile, lambda x, y: (x, y) in territory.tiles)

        if path is None:
            return False

        self.goal = Goal.HOME
        self.target_item = None
        self.path = path

        if not path:
            self._arrive(world)

        return True

    def _haul(self, world, now=False):
        '''
        Takes what it gathered for a store to its door: once its hands,
        shared with its own goods, are full or it has what the store's building, or the store,
        still takes; with now, whatever it has.
        '''
        if not self.load.total:
            return False

        territory = world.territories.get(self.load_for)

        if territory is None:
            self._drop_load()
            return False

        if wants_wood(territory):
            enough = self.load.count(Item.WOOD) >= STORE_COST - territory.wood
        else:
            enough = self.load.total >= room(territory)

        if not (now or enough or self.inventory.space == 0):
            return False

        door = territory.door
        path = find_path(world, self.tile, lambda x, y: (x, y) == door)

        if path is None:
            return False

        self.goal = Goal.DELIVER
        self.target_item = self.load.items()[0][0]
        self.path = path

        if not path:
            self._arrive(world)

        return True

    def _go_gather_for(self, territory, item, world):
        '''
        Gathers the item for the territory's store, wherever the human
        may gather it for their ruler.
        '''
        path = find_path(world, self.tile, lambda x, y: self._may_target(world, x, y, item, for_ruler=True))

        if path is None:
            return False

        self.goal = Goal.GATHER
        self.target_item = item
        self.deposit_to = territory.id
        self.path = path

        if not path:
            self._arrive(world)

        return True

    def _restock(self, world):
        '''
        A ruler without workers keeps their store stocked with their own
        resource.
        '''
        territory = self._own_territory(world)

        if territory is None or room(territory) <= 0:
            return False

        if all(territory.store.count(item) >= stock_target(world, item) for item in territory.items):
            return False

        if any(human.alive and human.employer == self.id for human in world.humans):
            return False

        return self._go_gather_into(territory, world)

    def _build(self, world):
        '''
        A ruler gathers wood for its store's building, wherever it may.
        '''
        territory = self._own_territory(world)

        if territory is None or not wants_wood(territory):
            return False

        return self._go_gather_for(territory, Item.WOOD, world)

    @staticmethod
    def _carrier(world, ruler_id):
        '''
        Who carries a founder's wood to the institution's work: its
        first worker who is not a guard, else its first guard, as long as
        its store keeps them in food and water; otherwise they fend for
        themselves, and the founder carries it.
        '''
        territory = world.territories.of(ruler_id)
        staff = [h for h in world.humans if h.alive and not h.child and h.employer == ruler_id]

        if territory is None or not staff or not offers_keep(territory.store):
            return world.human(ruler_id)

        return min(staff, key=lambda h: (h.armed, h.id))

    def _raise_institution(self, world):
        territory = self._own_territory(world)

        if territory is None or self._carrier(world, self.id) is not self:
            return False

        return self._raise(world, territory)

    def _raise_as_guard(self, world):
        '''
        A guard chosen to carry leaves its escort to do it.
        '''
        territory = self._employer_territory(world)

        if territory is None or not self.armed or self._carrier(world, territory.owner) is not self:
            return False

        return self._raise(world, territory)

    def _raise(self, world, territory):
        '''
        Brings wood from the store to the institution's work: takes it
        there, fetching it first from the store, which gathers it when it
        has none.
        '''
        owed = owes(world, territory.owner)
        pile = world.institution.pile if world.institution is not None else None

        if owed <= 0 or pile is None or not self._seen(world, *pile):
            return False

        if self.inventory.count(Item.WOOD) == 0 and self.tile in territory.tiles:
            units = min(owed, territory.store.count(Item.WOOD), self.inventory.space)
            territory.store.remove(Item.WOOD, units)
            self.inventory.add(Item.WOOD, units)

        if self.inventory.count(Item.WOOD) > 0:
            path = find_path(world, self.tile, lambda x, y: (x, y) == pile)

            if path is None:
                return False

            self.goal = Goal.RAISE
            self.target_item = None
            self.path = path

            if not path:
                self._arrive(world)

            return True

        if territory.store.has(Item.WOOD):
            return self._go_into(territory, world)

        return self._go_gather_for(territory, Item.WOOD, world)

    def _deliver_wood(self, world):
        ruler = self.employer if self.employer is not None else self.id
        self.inventory.remove(Item.WOOD, deliver(world, ruler, self.inventory.count(Item.WOOD)))

    def _go_gather_into(self, territory, world, item=None):
        '''
        Walks to gather the item for the territory's store or, with no
        item given, whichever of its resources the store is shortest of
        and can be gathered now; what lies in its graves first or, by a
        mindset that does not turn to graves first, last.
        '''
        items = [item] if item is not None else by_need(world, territory)
        graves_first = decide(world, self, 'graves_first')

        if graves_first and self._go_grave_into(territory, world, items):
            return True

        for item in items:
            path = find_path(
                world,
                self.tile,
                lambda x, y, item=item: (
                    (x, y) in territory.tiles and self._may_target(world, x, y, item, for_ruler=True)
                ),
            )

            if path is not None:
                break
        else:
            return not graves_first and self._go_grave_into(territory, world, items)

        self.goal = Goal.GATHER
        self.target_item = item
        self.deposit_to = territory.id
        self.path = path

        if not path:
            self._arrive(world)

        return True

    def _join(self, world):
        territory = world.territories.get(self.trade_with)
        self.trade_with = None

        if territory is None or self.tile != territory.door or self.armed:
            return

        # The ruler accepts anyone: workers add to their wealth.
        self.employer = territory.owner
        world.record(Kind.JOINED, worker=self.id, ruler=territory.owner, bound=False)
        self.hardship = 0.0
        self.grace = territory.owner
        self.in_grace = False
        self._take_from(territory.store, world)
        self._consume(world)


def by_need(world, territory):
    '''
    The territory's resources, the one its store is shortest of first,
    for its stock target.
    '''
    return sorted(territory.items, key=lambda item: territory.store.count(item) / stock_target(world, item))


def needed(world, territory):
    '''
    The resource the territory's store is shortest of.
    '''
    return by_need(world, territory)[0]
