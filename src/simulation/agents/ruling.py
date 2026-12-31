'''
What rulers do for their land: guards, collecting debts, bread and wheat fields.
'''

from simulation.agents.common import (
    ARMS,
    ESCORT_DISTANCE,
    SEED_REACH,
    Goal,
    richer_than,
    stock_target,
)
from simulation.humanity.economy import Item
from simulation.humanity.economy.barter import choose_payment, tradable, trade
from simulation.humanity.economy.credit import ally_of, balance, creditor, enforceable, overdue, postpone, settle
from simulation.humanity.economy.prices import value
from simulation.humanity.territory.conflict import guards_of, keeps
from simulation.mindsets import bread_monopoly, decide
from simulation.world.crafting import RECIPES
from simulation.world.events import Kind
from simulation.world.farming import can_plant, plant
from simulation.world.pathfinding import find_path
from simulation.world.resources import ResourceKind


# Wheat plants a human wants for each one it feeds, itself included. A
# plant ripens in 40 s and yields 2 wheat, nearly twice what one eats in
# that time; one each leaves room for the walk to it.
PLANTS_PER_MOUTH = 1


class Ruling:
    '''
    What a ruler and its guards do, and planting wheat.
    '''

    def _escort(self, world):
        '''
        A guard stays near its ruler instead of working.
        '''
        if not self.guard:
            return False

        ruler = world.human(self.employer)
        rx, ry = ruler.tile

        def near(x, y, reach):
            return abs(x - rx) <= reach and abs(y - ry) <= reach

        if near(*self.tile, ESCORT_DISTANCE):
            self._rest(world)
            return True

        path = find_path(world, self.tile, lambda x, y: near(x, y, 1))

        if path is None:
            return False

        self.goal = Goal.ESCORT
        self.target_item = None
        self.path = path

        if not path:
            self._rest(world)

        return True

    def _go_collect(self, world):
        '''
        A ruler walks to the nearest debtor whose debt has fallen due
        and whom it can still make pay.
        '''
        territory = self._own_territory(world)

        # A mindset may keep force from being weighed.
        if territory is None or not decide(world, self, 'weighs_force'):
            self.collect_from = None
            return False

        debtors = {}

        for human in overdue(world, territory):
            if (
                human is not self
                and self._sees(*human.tile)
                and human.employer != self.id
                and not ally_of(world, territory, human)
                and enforceable(world, territory, human)
            ):
                debtors.setdefault(human.tile, human)

        if not debtors:
            self.collect_from = None
            return False

        near = {(x + dx, y + dy): human for (x, y), human in debtors.items() for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
        path = find_path(world, self.tile, lambda x, y: (x, y) in near)

        if path is None:
            return False

        self.goal = Goal.COLLECT
        self.target_item = None
        self.collect_from = near[path[-1] if path else self.tile].id
        self.path = path

        if not path:
            self._arrive(world)

        return True

    def _seize(self, world):
        '''
        Takes everything the debtor carries into the store. What is
        still owed, the debtor pays in work. Returns False if the
        debtor is out of reach.
        '''
        territory = self._own_territory(world)
        debtor = next((h for h in world.humans if h.id == self.collect_from), None)
        self.collect_from = None

        if (
            territory is None
            or debtor is None
            or not debtor.alive
            or creditor(world, territory, debtor) is not territory
        ):
            return True

        if abs(debtor.x - self.x) > 1.5 or abs(debtor.y - self.y) > 1.5:
            return False

        if not enforceable(world, territory, debtor):
            return True

        taken = 0.0

        for item, units in list(debtor.inventory.items()):
            debtor.inventory.remove(item, units)
            territory.store.add(item, units)

            if tradable(world, item, free=True):
                taken += value(world, item) * units

        world.record(Kind.COLLECTION, territory=territory.id, debtor=debtor.id)
        settle(world, territory, debtor, taken)

        if balance(world, territory, debtor) < 0:
            debtor.employer = self.id
            debtor.bound = True
            world.record(Kind.JOINED, worker=debtor.id, ruler=self.id, bound=True)
            debtor.defiant = False
            debtor.rival = None
            # Whatever it was doing, it stops.
            debtor.path.clear()
            debtor.work_time = 0.0
            debtor._rest(world)

            # If it runs away, the debt falls due again.
            postpone(world, territory, debtor)

        self._rest(world)

        return True

    def _arm_guard(self, world):
        '''
        A ruler arms the weakest of its workers whom it would still
        beat together with its other guards, with a spear made from
        stone and wood of its store, or gathered.
        '''
        territory = self._own_territory(world)

        if territory is None or not self.armed:
            return False

        guards = guards_of(world, self)
        workers = [
            human
            for human in world.humans
            if human.alive
            and human.employer == self.id
            and not human.armed
            and not human.defiant
            and not human.child
            and not human.pregnant
        ]

        # The heir is armed first, stronger or not.
        heir = next((human for human in workers if human.id == self.heir), None)
        candidates = [heir] if heir is not None else [human for human in workers if keeps(self, guards + [human])]

        if not candidates:
            return False

        if self.inventory.count(Item.SPEAR) > 1:
            guard = heir or min(candidates, key=lambda human: human.strength)

            if guard.inventory.space > 0:
                self.inventory.remove(Item.SPEAR)
                guard.inventory.add(Item.SPEAR, 1)
                world.record(Kind.GUARD_ARMED, ruler=self.id, guard=guard.id)

            return False

        for item in ARMS:
            if not self.inventory.has(item) and self.inventory.space > 0 and territory.store.remove(item):
                self.inventory.add(item, 1)

        for item in ARMS:
            if not self.inventory.has(item):
                return self._go_gather(item, world) or self._go_buy_arms(world, item)

        return self.start_crafting(Item.SPEAR)

    def _go_buy_arms(self, world, item):
        '''
        A ruler who cannot gather the stone or wood for a guard's spear
        buys it at the nearest store that sells it or, if none does, a
        spear ready made. It fetches the payment from its own store if
        what it carries is not enough.
        '''
        exclude = ARMS + (Item.SPEAR,)

        for wanted in (item, Item.SPEAR):
            stores = {
                territory.door: territory
                for territory in self._known_territories(world)
                if territory.owner != self.id and territory.store.has(wanted)
            }

            if stores:
                item = wanted
                break
        else:
            return False

        price = value(world, item)

        if choose_payment(world, self.inventory, price, exclude=exclude) is None and not self._take_payment_here(
            world, price, exclude
        ):
            return self._go_fetch_payment(world, price, exclude)

        path = find_path(world, self.tile, lambda x, y: (x, y) in stores)

        if path is None:
            return False

        self.goal = Goal.ARM
        self.target_item = item
        self.trade_with = stores[path[-1] if path else self.tile].id
        self.path = path

        if not path:
            self._arrive(world)

        return True

    def _buy_arms(self, world):
        territory = world.territories.get(self.trade_with)
        item = self.target_item
        self.trade_with = None

        if territory is None or self.tile != territory.door or item is None:
            return False

        if not trade(
            world, self.inventory, territory.store, item, ARMS + (Item.SPEAR,), account=(territory, self), ruler=True
        ):
            return False

        world.record(Kind.ARMS_BOUGHT, ruler=self.id, territory=territory.id, item=item)

        return True

    def _bake_for_store(self, world):
        '''
        Under the bread monopoly, a ruler and their workers turn the
        store's wheat into bread, the only food it sells, fetching water
        for it when the store has none.
        '''
        if not bread_monopoly(world):
            return False

        territory = self._own_territory(world) or self._employer_territory(world)

        if territory is None:
            return False

        store = territory.store

        if not store.has(Item.WHEAT) or store.count(Item.BREAD) >= stock_target(world, Item.BREAD):
            return False

        if not store.has(Item.WATER):
            return self._go_gather_for(territory, Item.WATER, world)

        if self.tile not in territory.tiles:
            return self._go_into(territory, world)

        self.path.clear()
        self.goal = Goal.CRAFT
        self.target_item = Item.BREAD
        self.bake_for = territory.id
        self.work_time = RECIPES[Item.BREAD].seconds

        return True

    def _plant(self, world):
        '''
        Wheat is planted where it runs short: by anyone, wherever it farms
        (see _farm), when the wheat plants it knows there are fewer than
        PLANTS_PER_MOUTH for each one it feeds (see _mouths). A ruler with
        no wheat in its land, while another's land has some, plants in its
        own whatever there is. It plants on graves first (wheat grows
        faster there), with the wheat it can spare: beyond its own
        reserve, or beyond what the store keeps.
        '''
        territory, within = self._farm(world)
        own = self._own_territory(world)
        reacting = own is not None and Item.WHEAT not in own.items and world.territories.ruled(Item.WHEAT)

        if not reacting and not self._wheat_short(world, within):
            return False

        field = sum(1 for (x, y), node in world.resources.items() if node.kind is ResourceKind.WHEAT and within(x, y))

        has_seed = self.seeds > 0 and self.inventory.has(Item.WHEAT)
        has_spare = self.inventory.has(Item.WHEAT) and self._supply('satiety') > self._reserve('satiety', world)

        if not has_seed and not has_spare:
            if territory is None or self.inventory.space <= 0:
                return False

            if territory.store.count(Item.WHEAT) <= stock_target(world, Item.WHEAT):
                # Reacting, with no wheat of their own and none free to
                # gather, rulers buy seeds from the free.
                if (
                    reacting
                    and field == 0
                    and not territory.store.has(Item.WHEAT)
                    and self._gather_path(Item.WHEAT, world) is None
                ):
                    return self._go_buy_seeds(world)

                return False

            if self.tile not in territory.tiles:
                return self._go_into(territory, world)

            territory.store.remove(Item.WHEAT)
            self.inventory.add(Item.WHEAT, 1)

        graves_first = decide(world, self, 'graves_first')

        # Fertilizer first, for a ruler: made from two flowers, taken from
        # the store or, with flowers in its land, gathered for it.
        if (
            own is not None
            and decide(world, self, 'uses_flowers')
            and not self.inventory.has(Item.FERTILIZER)
            and self._get_fertilizer(world, own)
        ):
            return True

        # Only tiles it saw empty, as far as it remembers; one taken
        # meanwhile is seen on arriving, and the next one is tried.
        def plantable(x, y):
            return within(x, y) and self._believes_plantable(world, x, y)

        def on_grave(x, y):
            return (x, y) in world.graves and plantable(x, y)

        def off_graves(x, y):
            return (x, y) not in world.graves and plantable(x, y)

        first, then = (on_grave, plantable) if graves_first else (off_graves, on_grave)
        path = find_path(world, self.tile, first)

        if path is None:
            path = find_path(world, self.tile, then)

        if path is None:
            return False

        self.goal = Goal.PLANT
        self.target_item = Item.WHEAT
        self.path = path

        if not path:
            self._arrive(world)

        return True

    def _farm(self, world):
        '''
        Where a human plants and counts its wheat: its land, its ruler's,
        or, free, unclaimed ground within HOME_REACH of home (of where it
        is, without one). Returns the territory, None for the free, and
        whether a tile is in it.
        '''
        from simulation.agents.knowledge import HOME_REACH

        territory = self._own_territory(world) or self._employer_territory(world)

        if territory is not None:
            return territory, lambda x, y: (x, y) in territory.tiles

        hx, hy = self.home or self.tile

        def within(x, y):
            return abs(x - hx) <= HOME_REACH and abs(y - hy) <= HOME_REACH and world.territories.at(x, y) is None

        return None, within

    def _mouths(self, world):
        '''
        Those a human feeds: itself and the children it raises, and a
        ruler its workers too; a worker counts its ruler's.
        '''
        if self.employer is not None:
            ruler = next((human for human in world.humans if human.id == self.employer and human.alive), None)

            if ruler is not None and ruler.employer is None:
                return ruler._mouths(world)

        children = len(self._children(world))
        workers = sum(1 for human in world.humans if human.alive and human.employer == self.id)

        return 1 + children + workers

    def _wheat_short(self, world, within):
        '''
        Whether the wheat plants it knows where it farms, ripe or growing,
        are fewer than PLANTS_PER_MOUTH for each one it feeds.
        '''
        plants = 0

        for (x, y), node in world.resources.items():
            if node.kind is ResourceKind.WHEAT and within(x, y):
                believed = self._believed(world, x, y)
                plants += believed is not None and believed[0] is ResourceKind.WHEAT

        return plants < PLANTS_PER_MOUTH * self._mouths(world)

    def _get_fertilizer(self, world, territory):
        '''
        Makes fertilizer from two flowers carried, or takes it, or the
        flowers, from the store when at home, or gathers flowers in its
        land into the store. Returns True if it set out to do any of it.
        '''
        flowers = RECIPES[Item.FERTILIZER].inputs[Item.FLOWER]

        if self.inventory.count(Item.FLOWER) >= flowers:
            return self.start_crafting(Item.FERTILIZER)

        if self._at_home(world) and self.inventory.space > 0:
            if territory.store.remove(Item.FERTILIZER):
                self.inventory.add(Item.FERTILIZER, 1)
                return False

            missing = flowers - self.inventory.count(Item.FLOWER)

            if self.inventory.space >= missing and territory.store.remove(Item.FLOWER, missing):
                self.inventory.add(Item.FLOWER, missing)
                return self.start_crafting(Item.FERTILIZER)

        if Item.FLOWER in territory.items and self.inventory.space > 0:
            return self._go_gather_into(territory, world, Item.FLOWER)

        return False

    def _go_buy_seeds(self, world):
        '''
        Walks to the nearest free human who would sell wheat, paying from
        what it carries or, without enough, fetching the payment from
        its store first.
        '''
        price = value(world, Item.WHEAT)
        has_richer = any(self.inventory.has(item) for item in richer_than(Item.WHEAT))

        if (
            not has_richer
            and choose_payment(world, self.inventory, price, exclude=(Item.WHEAT,)) is None
            and not self._take_payment_here(world, price, (Item.WHEAT,))
        ):
            return self._go_fetch_payment(world, price, (Item.WHEAT,))

        sellers = {}

        for human in world.humans:
            if (
                human is not self
                and human.alive
                and self._sees(*human.tile)
                and human._free(world)
                and self._seed_payment(world, human)
            ):
                sellers.setdefault(human.tile, human)

        if not sellers:
            return False

        path = find_path(world, self.tile, lambda x, y: (x, y) in sellers)

        if path is None:
            return False

        self.goal = Goal.SEEDS
        self.target_item = Item.WHEAT
        self.trade_with = sellers[path[-1] if path else self.tile].id
        self.path = path

        if not path:
            self._arrive(world)

        return True

    def _buy_seeds(self, world):
        '''
        Buys one wheat from the seller, if it is still near and still
        has some to spare. Returns True if it bought, False if it could
        not, and None if the seller walked away.
        '''
        seller = next((h for h in world.humans if h.id == self.trade_with), None)
        self.trade_with = None

        if seller is None or not seller.alive or not seller._free(world):
            return False

        payment = self._seed_payment(world, seller)

        if payment is None:
            return False

        if abs(seller.x - self.x) > SEED_REACH or abs(seller.y - self.y) > SEED_REACH:
            return None

        # The seller must be able to carry what it is paid.
        if payment is None or sum(payment.values()) - 1 > seller.inventory.space:
            return False

        for good, units in payment.items():
            self.inventory.remove(good, units)
            seller.inventory.add(good, units)

        seller.inventory.remove(Item.WHEAT)
        self.inventory.add(Item.WHEAT, 1)
        self.seeds += 1
        world.record(Kind.TRADE, buyer=self.id, seller=seller.id, item=Item.WHEAT)

        return True

    def _seed_payment(self, world, seller):
        '''
        What the seller accepts for one wheat: any fair payment for
        wheat beyond their food reserve, and, for wheat from the
        reserve, only a food that feeds more than wheat.
        '''
        if seller.spare_wheat(world) > 0:
            return choose_payment(world, self.inventory, value(world, Item.WHEAT), exclude=(Item.WHEAT,))

        if not seller.inventory.has(Item.WHEAT):
            return None

        food = next((item for item in richer_than(Item.WHEAT) if self.inventory.has(item)), None)

        return {food: 1} if food is not None else None

    def spare_wheat(self, world=None):
        '''
        Wheat beyond the food reserve: what a free human sells as seed.
        '''
        return min(self.inventory.count(Item.WHEAT), self._supply('satiety') - self._reserve('satiety', world))

    def plant_wheat(self, world):
        '''
        Plants one wheat from the inventory on the human's tile. Returns
        the new plant, or None if there is no wheat or the tile cannot
        be planted.
        '''
        x, y = self.tile

        if not self.inventory.has(Item.WHEAT) or not can_plant(world, x, y):
            return None

        self.inventory.remove(Item.WHEAT)
        self.seeds = max(0, self.seeds - 1)
        fertilized = decide(world, self, 'uses_flowers') and self.inventory.remove(Item.FERTILIZER)
        node = plant(world, x, y, fertilized)

        # A ruler of something else grows their own wheat: the wheat
        # rulers react by trading only bread.
        territory = self._own_territory(world)
        rival = territory is not None and Item.WHEAT not in territory.items

        # A mindset may keep the rulers from so much as thinking of it.
        if (
            rival
            and world.territories.ruled(Item.WHEAT)
            and world.bread_monopoly is None
            and decide(world, None, 'keeps_bread_monopoly')
        ):
            world.bread_monopoly = world.time
            world.record(Kind.BREAD_MONOPOLY, ruler=self.id)

        return node
