'''
Ambition: claiming land, growing it and challenging rulers.
'''

from simulation.agents.common import (
    ASPIRE_CHANCE,
    CLAIM_ORDER,
    EXPAND_CHANCE,
    SOURCES,
    Goal,
)
from simulation.humanity.economy import Item
from simulation.humanity.territory.conflict import fight
from simulation.humanity.territory.rules import attached_source, claimable_source
from simulation.mindsets import decide
from simulation.world.pathfinding import find_path


class Power:
    '''
    Arming, claiming land and fighting for it.
    '''

    def _go_challenge(self, world, only_rival=False):
        '''
        Walks to its rival or, without one, to the nearest ruler of what
        it needs most, to fight for their territory.
        '''
        if not self.armed or world.territories.of(self.id) is not None:
            self.rival = None
            return False

        # A mindset may keep force from being weighed; a rival waits.
        if not decide(world, self, 'weighs_force'):
            return False

        rival = self._rival(world, only_rival)

        if rival is None:
            return False

        # In sight it walks to the rival; out of sight, to the rival's
        # store, where it expects to find them.
        goal = rival.tile if self._sees(*rival.tile) else world.territories.of(rival.id).door

        # At the store and the rival is not in sight: it is not there.
        if goal == self.tile and not self._sees(*rival.tile):
            return False

        path = find_path(world, self.tile, lambda x, y: (x, y) == goal)

        if path is None:
            return False

        self.goal = Goal.CHALLENGE
        self.rival = rival.id
        self.path = path

        if not path:
            self._arrive(world)

        return True

    def _rival(self, world, only_rival=False):
        if self.rival is not None:
            rival = next((h for h in world.humans if h.id == self.rival), None)

            if rival is not None and rival.alive and world.territories.of(rival.id) is not None:
                # It waits for the birth of its own child.
                return None if rival.pregnant_by == self.id else rival

            self.rival = None

        if only_rival:
            return None

        # The need that is lowest decides which resource it fights for.
        attribute = min(SOURCES, key=lambda a: getattr(self, a))
        wanted = SOURCES[attribute]
        rulers = [
            world.human(territory.owner)
            for territory in self._known_territories(world)
            if territory.owner != self.id and world.human(territory.owner).pregnant_by != self.id
        ]

        if not rulers:
            return None

        def distance(human):
            return abs(human.x - self.x) + abs(human.y - self.y)

        preferred = [h for h in rulers if wanted in world.territories.of(h.id).items]

        return min(preferred or rulers, key=distance)

    def _challenge(self, world):
        '''
        Fights the rival when it reaches them. Returns True if it won,
        False if it lost or there was no fight, None if the rival walked
        away.
        '''
        rival = self._rival(world, only_rival=True)

        if rival is None or not self.armed or not decide(world, self, 'weighs_force'):
            return False

        if abs(rival.x - self.x) > 1 or abs(rival.y - self.y) > 1:
            return None

        self.rival = None

        return fight(world, self, rival) is self

    def _pursue_ambition(self, world):
        '''
        Arms itself and claims a territory, one step at a time. Returns
        False when there is nothing to do this time.
        '''
        if world.territories.of(self.id) is not None:
            return self._expand(world)

        # A worker does not seek power while employed: it breaks away
        # only by disobeying and arming itself (see _defy).
        if self.employer is not None:
            return False

        # Pregnant, a female cannot fight for land.
        if self.pregnant:
            return False

        if not self.aspiring:
            if world.rng.random() >= self.ambition * ASPIRE_CHANCE:
                return False

            self.aspiring = True

        if not self.armed:
            for item in (Item.STONE, Item.WOOD):
                if not self.inventory.has(item):
                    return self._go_gather(item, world)

            return self.start_crafting(Item.SPEAR)

        # A worker who armed itself turns on its ruler first.
        if self.rival is not None and self._go_challenge(world, only_rival=True):
            return True

        # With no free land left to claim, land is taken by force.
        return self._go_claim(world) or self._go_challenge(world)

    def _expand(self, world):
        '''
        A ruler grows over the nearest free source of their resource.
        '''
        if not self.expanding:
            if world.rng.random() >= self.ambition * EXPAND_CHANCE:
                return False

            self.expanding = True

        territory = world.territories.of(self.id)
        item = territory.item

        # Land next to their own comes first; only without it does the
        # territory grow a separate piece, a whole square.
        path = find_path(
            world,
            self.tile,
            lambda x, y: self._believes_source(world, x, y, item) and attached_source(world, x, y, item, territory),
        )

        if path is None:
            path = find_path(
                world,
                self.tile,
                lambda x, y, item=item: (
                    self._believes_source(world, x, y, item) and claimable_source(world, x, y, item, self.id)
                ),
            )

        # No free source of it is left anywhere: nothing to grow over.
        if path is None:
            self.expanding = False
            return False

        self.goal = Goal.CLAIM
        self.target_item = item
        self.path = path

        if not path:
            self._arrive(world)

        return True

    def _go_claim(self, world):
        territories = world.territories
        items = sorted(CLAIM_ORDER, key=lambda item: (territories.ruled(item), CLAIM_ORDER.index(item)))

        for item in items:
            path = find_path(
                world,
                self.tile,
                lambda x, y, item=item: (
                    self._believes_source(world, x, y, item) and claimable_source(world, x, y, item, self.id)
                ),
            )

            if path is not None:
                self.goal = Goal.CLAIM
                self.target_item = item
                self.path = path

                if not path:
                    self._arrive(world)

                return True

        return False
