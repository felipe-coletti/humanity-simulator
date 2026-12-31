'''
Buying food and water at the stores, and getting the means to pay.
'''

from simulation.agents.common import (
    EARN_ORDER,
    FAILED_PAYMENT,
    FOODS,
    Goal,
)
from simulation.humanity.economy import Inventory, Item
from simulation.humanity.economy.barter import choose_payment, tradable, trade
from simulation.humanity.economy.credit import balance, may_owe
from simulation.humanity.economy.prices import value
from simulation.humanity.territory.rules import may_buy
from simulation.mindsets import bread_monopoly
from simulation.world.crafting import RECIPES
from simulation.world.gathering import GATHER_SECONDS, YIELD
from simulation.world.pathfinding import find_path


class Trading:
    '''
    Buying, selling and paying.
    '''

    def _not_to_pay_with(self, world, attribute):
        '''
        Paying for food with food, or water with water, gains nothing.
        Under the bread monopoly, though, a free human pays for bread
        with wheat: the seeds it trades to survive. No store sells
        wheat back, so this cannot go round in circles.
        '''
        goods = FOODS[attribute]

        if attribute == 'satiety' and bread_monopoly(world) and self._free(world):
            goods = tuple(good for good in goods if good is not Item.WHEAT)

        # A defiant worker keeps the stone and wood for its spear.
        if self.defiant:
            goods = (*goods, *self._keep())

        return goods

    def _buy_route(self, attribute, world):
        '''
        The nearest store selling something that restores the need:
        (path, territory, good, price), or None.
        '''
        goods = FOODS[attribute]
        sellers = {
            territory.door: territory
            for territory in self._known_territories(world)
            if territory.owner != self.id and any(territory.store.has(good) and tradable(world, good) for good in goods)
        }

        if not sellers:
            return None

        path = find_path(world, self.tile, lambda x, y: (x, y) in sellers)

        if path is None:
            return None

        territory = sellers[path[-1] if path else self.tile]
        good = next(good for good in goods if territory.store.has(good) and tradable(world, good))

        return path, territory, good, value(world, good)

    def _can_pay(self, world, price, attribute, territory=None):
        if territory is not None:
            if may_owe(world, territory, self):
                return True

            price -= max(0.0, balance(world, territory, self))

        return (
            choose_payment(
                world, self.inventory, price, exclude=self._not_to_pay_with(world, attribute), free=self._free(world)
            )
            is not None
        )

    def _go_buy(self, attribute, world, route=None):
        '''
        Walks to the nearest store selling something that restores the
        need. Without the means to pay, fetches them from their own
        store (a ruler) or gathers free goods to pay with.
        '''
        route = route or self._buy_route(attribute, world)

        if route is None:
            return False

        path, territory, good, price = route

        if not self._can_pay(world, price, attribute, territory):
            goods = self._not_to_pay_with(world, attribute)

            if not (self._take_payment_here(world, price, goods) and self._can_pay(world, price, attribute, territory)):
                self.paying = self._go_fetch_payment(world, price, goods) or self._go_earn(world, exclude=goods)

                return self.paying

        self.paying = True
        self.goal = Goal.TRADE
        self.target_item = good
        self.trade_with = territory.id
        self.path = path

        if not path:
            self._arrive(world)

        return True

    def _take_payment_here(self, world, price, exclude):
        '''
        A ruler at home who cannot pay from what they carry takes the
        payment from their store there and then. Returns True if it did.
        '''
        if self._own_territory(world) is None or not self._at_home(world):
            return False

        self.fetch_payment = (price, exclude)
        self._fetch_payment(world)

        return bool(self.set_aside)

    def _go_fetch_payment(self, world, price, exclude):
        '''
        A ruler who cannot pay from what they carry goes home to take it
        from their store.
        '''
        territory = self._own_territory(world)

        if territory is None or self._at_home(world):
            return False

        if choose_payment(world, territory.store, price, exclude=exclude) is None:
            return False

        path = find_path(world, self.tile, lambda x, y: (x, y) in territory.tiles)

        if path is None:
            return False

        self.goal = Goal.HOME
        self.target_item = None
        self.fetch_payment = (price, exclude)
        self.path = path

        if not path:
            self._arrive(world)

        return True

    def _go_earn(self, world, exclude):
        if self.inventory.space <= 0:
            return False

        # Whatever pays most for each second of work first: a gathered
        # resource, or fertilizer made from two flowers. Only free
        # sources can be gathered, so whatever is gathered here was free.
        options = [item for item in EARN_ORDER + (Item.FERTILIZER,) if item not in exclude]
        options.sort(key=lambda item: -earning_rate(world, item))

        for item in options:
            if item is Item.FERTILIZER:
                if self.inventory.count(Item.FLOWER) >= 2:
                    return self.start_crafting(Item.FERTILIZER)

                if self._go_gather(Item.FLOWER, world):
                    return True
            elif self._go_gather(item, world):
                return True

        return False

    def _buy(self, world):
        territory = world.territories.get(self.trade_with)
        self.trade_with = None

        if territory is None or self.tile != territory.door:
            return

        attribute = next(a for a, goods in FOODS.items() if self.target_item in goods)
        bought = 0

        # Buys up to the reserve, while it can pay and the store has some.
        while self._supply(attribute) < self._reserve(attribute, world):
            good = next((g for g in FOODS[attribute] if territory.store.has(g) and tradable(world, g)), None)

            # Paying for food with food, or water with water, gains nothing.
            if good is None or not may_buy(world, self, good):
                break

            if not trade(
                world,
                self.inventory,
                territory.store,
                good,
                self._not_to_pay_with(world, attribute),
                free=self._free(world),
                account=(territory, self),
            ):
                break

            bought += 1

        if not bought and not self.forgiven:
            self.hardship = min(1.0, self.hardship + FAILED_PAYMENT)

    def _fetch_payment(self, world):
        price, exclude = self.fetch_payment
        self.fetch_payment = None
        territory = self._own_territory(world)

        if territory is None or not self._at_home(world):
            return

        # What it carries and what the store keeps, together.
        both = Inventory(capacity=float('inf'))

        for goods in (self.inventory, territory.store):
            for good, units in goods.items():
                both.add(good, units)

        payment = choose_payment(world, both, price, exclude=exclude)
        self.set_aside = {}

        if payment is None:
            return

        # Set aside to pay with: not left in the store again as surplus.
        for good, units in payment.items():
            missing = max(0, units - self.inventory.count(good))
            moved = min(missing, territory.store.count(good))
            moved = self.inventory.add(good, moved)
            territory.store.remove(good, moved)
            self.set_aside[good] = units


def earning_rate(world, item):
    '''
    What a second of work earns, gathering the item or, for fertilizer,
    gathering two flowers and making it.
    '''
    if item is Item.FERTILIZER:
        seconds = (
            RECIPES[Item.FERTILIZER].inputs[Item.FLOWER] * GATHER_SECONDS[Item.FLOWER]
            + RECIPES[Item.FERTILIZER].seconds
        )

        return value(world, Item.FERTILIZER) / seconds

    return value(world, item) * YIELD[item] / GATHER_SECONDS[item]
