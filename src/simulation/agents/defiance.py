'''
Workers breaking the rules: hiding, trading and buying in secret, stealing.
'''

from simulation.agents.common import (
    ARMS,
    DEFY_CHANCE,
    RULER_SIGHT,
    SEED_REACH,
    Goal,
)
from simulation.humanity.economy import Item
from simulation.humanity.economy.barter import choose_payment, trade
from simulation.humanity.economy.credit import may_owe
from simulation.humanity.economy.prices import value
from simulation.mindsets import decide
from simulation.world.events import Kind
from simulation.world.pathfinding import find_path


class Defiance:
    '''
    Breaking its ruler's rules, and being caught.
    '''

    def _defies_at(self, world, x, y):
        '''
        A defiant worker gathers for itself in its ruler's territory and,
        when it sets out to steal, in any other.
        '''
        if not self.defiant or self.employer is None:
            return False

        territory = world.territories.at(x, y)

        if territory is None or territory.owner == self.id:
            return False

        return territory.owner == self.employer or self.stealing

    def _defy(self, world):
        '''
        A worker may start breaking the rules, pushed by ambition or by
        hardship. Defiant, it hides stone and wood while working, trades
        in secret for what it lacks and makes a spear.
        '''
        # A decision to turn on a ruler holds only while it still guards
        # that ruler.
        if not self.guard or self.revolt_against != self.employer:
            self.revolt_against = None

        if self.employer is None:
            return False

        # A mindset may keep it from being weighed at all.
        if not decide(world, self, 'weighs_betrayal'):
            self.revolt_against = None
            return False

        # A guard is already armed: defiant, it turns on its ruler. A
        # pregnant guard, who would fight at half strength, waits for the
        # child to be born.
        if self.guard:
            if self.revolt_against is None:
                if world.rng.random() >= DEFY_CHANCE * (self.ambition + self.hardship):
                    return False

                self.revolt_against = self.employer

            if self.pregnant:
                return False

            # Nor does it turn on a ruler pregnant with its child, until
            # the birth.
            ruler = next((h for h in world.humans if h.id == self.employer), None)

            if ruler is not None and ruler.pregnant_by == self.id:
                return False

            self.revolt_against = None
            self.rival = self.employer
            self.employer = None
            self.aspiring = True

            return self._go_challenge(world, only_rival=True)

        if self.armed:
            return False

        if not self.defiant:
            if world.rng.random() >= DEFY_CHANCE * (self.ambition + self.hardship):
                return False

            self.defiant = True

        missing = [item for item in ARMS if not self.inventory.has(item)]

        if not missing:
            if self._risk(world):
                return False

            world.record(Kind.RULE_BROKEN, human=self.id, rule='spear')

            return self.start_crafting(Item.SPEAR)

        # What its ruler produces, it hides while working.
        territory = self._employer_territory(world)
        produced = territory.items if territory is not None else ()

        wanted = [item for item in missing if item not in produced]

        # Free first; then from another defiant worker, from another
        # ruler's store, and last stolen from another ruler's land.
        for attempt in (self._go_gather, self._go_trade_in_secret, self._go_buy_in_secret, self._go_steal):
            for item in wanted:
                if attempt(item, world) if attempt == self._go_gather else attempt(world, item):
                    return True

        return False

    def _go_steal(self, world, item):
        self.stealing = True

        if self._go_gather(item, world):
            return True

        self.stealing = False

        return False

    def _keep(self):
        '''
        What a defiant worker never pays with: the stone or wood it has
        only one of, for its spear.
        '''
        return tuple(item for item in ARMS if self.inventory.count(item) <= 1)

    def _go_buy_in_secret(self, world, item):
        '''
        Walks to the nearest store of another ruler that sells the
        missing stone or wood, to buy it although workers may not.
        '''
        stores = {
            territory.door: territory
            for territory in self._known_territories(world)
            if territory.owner not in (self.id, self.employer)
            and territory.store.has(item)
            and (
                choose_payment(world, self.inventory, value(world, item), exclude=(item, *self._keep())) is not None
                or may_owe(world, territory, self, owing=value(world, item))
            )
        }

        if not stores:
            return False

        path = find_path(world, self.tile, lambda x, y: (x, y) in stores)

        if path is None:
            return False

        self.goal = Goal.SMUGGLE
        self.target_item = item
        self.trade_with = stores[path[-1] if path else self.tile].id
        self.path = path

        if not path:
            self._arrive(world)

        return True

    def _buy_in_secret(self, world):
        territory = world.territories.get(self.trade_with)
        item = self.target_item
        self.trade_with = None

        if territory is None or self.tile != territory.door or item is None:
            return False

        world.record(Kind.RULE_BROKEN, human=self.id, rule='secret buy')

        if self._risk(world):
            return False

        if not trade(world, self.inventory, territory.store, item, self._keep(), account=(territory, self)):
            return False

        world.record(Kind.SECRET_BUY, human=self.id, territory=territory.id, item=item)

        return True

    def _watched(self, world, ruler):
        '''
        Whether the ruler, or one of its guards, sees this human.
        '''
        if ruler is None or not ruler.alive:
            return False

        watchers = [ruler] + [h for h in world.humans if h.alive and h.guard and h.employer == ruler.id]

        return any(abs(h.x - self.x) <= RULER_SIGHT and abs(h.y - self.y) <= RULER_SIGHT for h in watchers)

    def _risk(self, world):
        '''
        A broken rule the ruler sees: it takes the stone and wood the
        worker carries into its store and sends the worker away. Returns
        True if the worker was caught.
        '''
        if self.employer is None:
            return False

        ruler = next((h for h in world.humans if h.id == self.employer), None)

        if not self._watched(world, ruler):
            return False

        territory = world.territories.of(ruler.id)

        for item in ARMS:
            units = self.inventory.count(item)

            if units and territory is not None:
                self.inventory.remove(item, units)
                territory.store.add(item, units)

        self.employer = None
        self.defiant = False
        world.record(Kind.CAUGHT, human=self.id, ruler=ruler.id)

        return True

    def _go_trade_in_secret(self, world, item=None):
        '''
        Walks to the nearest worker of another ruler who carries the
        missing stone or wood, to trade for it.
        '''
        if item is None:
            item = next((i for i in ARMS if not self.inventory.has(i)), None)

        if item is None:
            return False

        partners = {}

        for human in world.humans:
            if self._sees(*human.tile) and self._secret_partner(world, human, item):
                partners.setdefault(human.tile, human)

        if not partners:
            return False

        path = find_path(world, self.tile, lambda x, y: (x, y) in partners)

        if path is None:
            return False

        self.goal = Goal.SECRET
        self.target_item = item
        self.trade_with = partners[path[-1] if path else self.tile].id
        self.path = path

        if not path:
            self._arrive(world)

        return True

    def _secret_partner(self, world, human, item):
        return (
            human is not self
            and human.alive
            and human.employer is not None
            and human.employer != self.employer
            and human.inventory.has(item)
            and choose_payment(world, self.inventory, value(world, item), exclude=(item, *self._keep())) is not None
        )

    def _trade_in_secret(self, world):
        '''
        Buys one unit of the missing item from the partner, at the
        price of the day. Both break the rules, and either ruler may
        see it. Returns True if traded, False if not, None if the
        partner walked away.
        '''
        item = self.target_item
        partner = next((h for h in world.humans if h.id == self.trade_with), None)
        self.trade_with = None

        if item is None or partner is None or not self._secret_partner(world, partner, item):
            return False

        if abs(partner.x - self.x) > SEED_REACH or abs(partner.y - self.y) > SEED_REACH:
            return None

        payment = choose_payment(world, self.inventory, value(world, item), exclude=(item, *self._keep()))

        if sum(payment.values()) - 1 > partner.inventory.space:
            return False

        world.record(Kind.RULE_BROKEN, human=self.id, rule='secret trade')
        world.record(Kind.RULE_BROKEN, human=partner.id, rule='secret trade')
        caught = self._risk(world)
        caught = partner._risk(world) or caught

        if caught:
            return False

        for good, units in payment.items():
            self.inventory.remove(good, units)
            partner.inventory.add(good, units)

        partner.inventory.remove(item)
        self.inventory.add(item, 1)
        world.record(Kind.TRADE, buyer=self.id, seller=partner.id, item=item)
        world.record(Kind.SECRET_TRADE, buyer=self.id, seller=partner.id, item=item)

        return True
