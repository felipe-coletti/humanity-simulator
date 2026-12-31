'''
Walking, gathering, making and arriving where a goal leads.
'''

import math

from simulation.agents.common import (
    ARMS,
    ARRIVAL_SPARE,
    HYDRATION_DECAY,
    NOURISHMENT,
    PREGNANCY_DEMAND,
    REST_SECONDS,
    SATIETY_DECAY,
    SOURCES,
    WALK_SPEED,
    Facing,
    Goal,
)
from simulation.humanity.economy import CARRY_CAPACITY, Inventory, Item
from simulation.humanity.economy.credit import creditor, settle
from simulation.humanity.economy.prices import value
from simulation.humanity.territory.buildings import bring_wood, room
from simulation.humanity.territory.rules import claimable_source, is_source, may_claim, may_extend, may_gather
from simulation.world.crafting import RECIPES, can_craft, craft
from simulation.world.events import Kind
from simulation.world.gathering import GATHER_SECONDS, can_gather, gather
from simulation.world.graves import TAKE_SECONDS, take
from simulation.world.pathfinding import NEIGHBORS, find_path
from simulation.world.terrain import Terrain


class Actions:
    def _be_child(self, world):
        '''
        A child follows whoever raises it. With no one, it gathers what
        it needs, and wanders.
        '''
        raiser = next((h for h in world.humans if h.id == self.raised_by), None)

        if raiser is not None and raiser.alive:
            rx, ry = raiser.tile

            if abs(self.tile[0] - rx) <= 1 and abs(self.tile[1] - ry) <= 1:
                self._rest(world)
                return

            path = find_path(world, self.tile, lambda x, y: abs(x - rx) <= 1 and abs(y - ry) <= 1)

            if path:
                self.goal = Goal.WANDER
                self.target_item = None
                self.path = path
                return

        for attribute in self._missing_needs():
            if self._go_gather(SOURCES[attribute], world):
                return

        self._wander(world)

    def start_crafting(self, item):
        '''
        Starts making the item where the human stands. Returns False if
        an input is missing.
        '''
        if not can_craft(self.inventory, item):
            return False

        self.path.clear()
        self.goal = Goal.CRAFT
        self.target_item = item
        self.work_time = RECIPES[item].seconds

        return True

    def _may_gather_at(self, world, x, y, item, for_ruler=None):
        if for_ruler is None:
            for_ruler = self.restocking

        return can_gather(world, x, y, item) and (
            may_gather(world, self, x, y, for_ruler) or self._defies_at(world, x, y)
        )

    def _may_target(self, world, x, y, item, for_ruler=None):
        '''
        Whether, as far as it knows, it may gather the item there.
        '''
        if for_ruler is None:
            for_ruler = self.restocking

        return self._believes_gatherable(world, x, y, item) and (
            may_gather(world, self, x, y, for_ruler) or self._defies_at(world, x, y)
        )

    def _gather_path(self, item, world):
        path = find_path(world, self.tile, lambda x, y: self._may_target(world, x, y, item))

        # In need, a source it would not reach before the need runs out
        # is not worth the walk while there is still somewhere to explore.
        attribute = NOURISHMENT[item][0] if item in NOURISHMENT else None

        if path and attribute in self._missing_needs() and not self._reaches(attribute, path) and self._unexplored():
            return None

        return path

    def _reaches(self, attribute, path, gathering=True):
        '''
        Whether the need lasts the walk and, on arriving, the time to
        gather what restores it (none from a store) and a second more.
        '''
        decay = SATIETY_DECAY if attribute == 'satiety' else HYDRATION_DECAY
        demand = PREGNANCY_DEMAND if self.pregnant else 1
        seconds = len(path) / WALK_SPEED + _spare(attribute, gathering)

        return getattr(self, attribute) - decay * demand * seconds > 0

    def _go_gather(self, item, world, path=None):
        if path is None:
            path = self._gather_path(item, world)

        if path is None:
            return False

        self.goal = Goal.GATHER
        self.target_item = item
        self.path = path
        self.gather_from = (path[-1] if path else self.tile) if item in NOURISHMENT else None

        # Already there.
        if not path:
            self._arrive(world)

        return True

    def _unload(self, world):
        '''
        At the store's door, leaves what it carries for it: wood first to
        the store's building; without one, the store keeps only so much.
        A debtor's work pays its debt.
        '''
        territory = world.territories.get(self.load_for)

        if territory is not None and self.tile == territory.door:
            paid = 0

            for item, units in self.load.items():
                used = bring_wood(world, territory, units) if item is Item.WOOD else 0
                kept = min(units - used, room(territory))
                territory.store.add(item, kept)
                paid += (used + kept) * value(world, item)

            if creditor(world, territory, self) is territory:
                settle(world, territory, self, paid)

        self._drop_load()

    def _drop_load(self):
        self.load = Inventory()
        self.load_for = None
        self.inventory.capacity = CARRY_CAPACITY

    def _rest(self, world):
        self.deposit_to = None
        self.from_grave = False
        self.goal = Goal.REST
        self.target_item = None
        self.rest_time = world.rng.uniform(*REST_SECONDS)

    def _walk(self, dt):
        distance = WALK_SPEED * dt

        while distance > 0 and self.path:
            tx, ty = self.path[0]
            dx, dy = tx - self.x, ty - self.y
            remaining = math.hypot(dx, dy)

            if remaining:
                self.facing = _facing(dx, dy)

            if remaining <= distance:
                self.x, self.y = tx, ty
                self.path.pop(0)
                distance -= remaining
            else:
                self.x += dx / remaining * distance
                self.y += dy / remaining * distance
                distance = 0

    def _arrive(self, world):
        x, y = self.tile

        if self.goal is Goal.GATHER and self.from_grave:
            if self._may_take_from(world, x, y, self.target_item, believed=False):
                self.work_time = TAKE_SECONDS
                return

            self.from_grave = False

        elif self.goal is Goal.GATHER and self._may_gather_at(world, x, y, self.target_item):
            self.work_time = GATHER_SECONDS[self.target_item]

            if self.target_item is Item.WATER:
                self._face_water(world, x, y)

            return

        if self.goal is Goal.TRADE:
            self._buy(world)
            self._consume()

        if self.goal is Goal.JOIN:
            self._join(world)

        if self.goal is Goal.PLANT:
            self.plant_wheat(world)

        if self.goal is Goal.SMUGGLE:
            self._buy_in_secret(world)

        if self.goal is Goal.ARM:
            self._buy_arms(world)

        if self.goal is Goal.COLLECT and not self._seize(world):
            # The debtor walked away: follow them.
            if self._go_collect(world):
                return

        if self.goal is Goal.CHALLENGE and self._challenge(world) is None:
            # The ruler walked away: follow them.
            if self._go_challenge(world):
                return

        if self.goal is Goal.SECRET and self._trade_in_secret(world) is None:
            # The partner walked away: follow them.
            if self._go_trade_in_secret(world):
                return

        if self.goal is Goal.SEEDS and self._buy_seeds(world) is None:
            # The seller walked away: follow them.
            if self._go_buy_seeds(world):
                return

        if self.goal is Goal.RAISE:
            self._deliver_wood(world)

        if self.goal is Goal.SHARE:
            self._give(world)

        if self.goal is Goal.DELIVER:
            self._unload(world)

        if self.goal is Goal.HOME and self.fetch_payment is not None:
            self._fetch_payment(world)

        if self.goal is Goal.CLAIM and self.expanding and may_extend(world, self):
            self._grow(world, x, y)
        elif (
            self.goal is Goal.CLAIM and not self.expanding and claimable_source(world, x, y, self.target_item, self.id)
        ):
            if may_claim(world, self):
                territory = world.territories.claim(self.id, self.target_item, (x, y))
                self.aspiring = False

                if territory is not None:
                    world.record(Kind.CLAIM, ruler=self.id, territory=territory.id, item=self.target_item)

        # The target was gone (someone else harvested it first): a short
        # rest, then the human decides again.
        self._rest(world)

    def _grow(self, world, x, y):
        '''
        Attached to their land, the ruler takes the largest rectangle
        that fits; apart from it, only a whole square.
        '''
        territory = world.territories.of(self.id)

        if not is_source(world, x, y, self.target_item):
            return

        attached = world.territories.attached_extension(territory, (x, y))

        if attached:
            world.territories.annex(territory, attached)
            self.expanding = False
        elif claimable_source(world, x, y, self.target_item, self.id):
            world.territories.extend(territory, (x, y))
            self.expanding = False

    def _finish_gathering(self, world):
        item = self.target_item
        x, y = self.tile

        # The tile may have been claimed by someone else meanwhile.
        allowed = may_gather(world, self, x, y, self.restocking)
        defying = not allowed and self._defies_at(world, x, y)
        if not (allowed or defying):
            gained = 0
        elif self.from_grave:
            gained = take(world, x, y, item, self.inventory.space)
        else:
            gained = gather(world, x, y, item)

        if self.restocking:
            territory = world.territories.get(self.deposit_to)

            # A defiant worker keeps one stone or wood for itself.
            if self.defiant and item in ARMS and gained and self.inventory.space > 0:
                self.inventory.add(item, 1)
                gained -= 1
                world.record(Kind.RULE_BROKEN, human=self.id, rule='hidden')
                self._risk(world)

            # Carried to the store's door, apart from its own goods; lost
            # if the territory ended meanwhile.
            if territory is not None:
                if self.load_for != territory.id:
                    self._drop_load()

                self.load_for = territory.id
                self.load.add(item, min(gained, self.inventory.space))
                self.inventory.capacity = CARRY_CAPACITY - self.load.total

            self._rest(world)
            return

        if defying and gained:
            world.record(Kind.RULE_BROKEN, human=self.id, rule='gathered')
            land = world.territories.at(x, y)

            # Stolen: the owner of the land, or its guards, may see it
            # and take it back.
            if land is not None and land.owner != self.employer:
                world.record(Kind.THEFT, human=self.id, territory=land.id, item=item)
                owner = next((h for h in world.humans if h.id == land.owner), None)

                if self._watched(world, owner):
                    land.store.add(item, gained)
                    world.record(Kind.THIEF_CAUGHT, human=self.id, owner=land.owner)
                    self._rest(world)
                    return

            if self._risk(world):
                self._rest(world)
                return

        added = self.inventory.add(item, gained)

        # With a full inventory, food and water are consumed on the spot.
        if gained and not added and item in NOURISHMENT:
            self._restore(item)

        self._consume()

        # Water does not run out: keep filling up while there is room.
        wants_more = item is Item.WATER and self.inventory.count(item) < self._reserve('hydration', world)

        if (
            added
            and wants_more
            and not self.from_grave
            and self.inventory.space > 0
            and self._may_gather_at(world, x, y, item)
        ):
            self.work_time = GATHER_SECONDS[item]
            return

        self._rest(world)

    def _finish_crafting(self, world):
        if self.bake_for is not None:
            territory = world.territories.get(self.bake_for)
            self.bake_for = None

            # From the store's goods, into the store; lost if the
            # territory ended meanwhile or the inputs were sold.
            if territory is not None:
                craft(territory.store, self.target_item)
        else:
            # Fails if an input was eaten or drunk while working.
            craft(self.inventory, self.target_item)

        # Armed, a worker no longer serves anyone: it turns on its
        # ruler. (A guard was given its spear, and may bake.)
        if self.target_item is Item.SPEAR and self.armed and self.employer is not None:
            self.rival = self.employer
            self.employer = None
            self.defiant = False
            self.aspiring = True

        self._rest(world)

    def _face_water(self, world, x, y):
        for dx, dy in NEIGHBORS:
            if world.in_bounds(x + dx, y + dy) and world.terrain_at(x + dx, y + dy) is Terrain.WATER:
                self.facing = _facing(dx, dy)
                return


def _spare(attribute, gathering=True):
    '''
    Seconds a need must last past arriving: to gather what restores it,
    if gathered, and ARRIVAL_SPARE more. Eating and drinking take none.
    '''
    gather = GATHER_SECONDS[SOURCES[attribute]] if gathering else 0.0

    return gather + ARRIVAL_SPARE


def _facing(dx, dy):
    if abs(dx) >= abs(dy):
        return Facing.LEFT if dx < 0 else Facing.RIGHT

    return Facing.UP if dy < 0 else Facing.DOWN
