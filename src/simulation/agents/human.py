import math
from dataclasses import dataclass, field
from enum import Enum

from simulation.economy import Inventory, Item
from simulation.economy.barter import choose_payment, tradable, trade
from simulation.economy.credit import balance, creditor, enforceable, may_owe, overdue, postpone, settle
from simulation.economy.prices import value
from simulation.territory.conflict import fight, guards_of, keeps
from simulation.territory.rules import attached_source, claimable_source, is_source, may_buy, may_claim, may_extend, may_gather
from simulation.world.events import Kind
from simulation.world.crafting import RECIPES, can_craft, craft
from simulation.world.farming import can_plant, plant
from simulation.world.gathering import GATHER_SECONDS, can_gather, gather
from simulation.world.pathfinding import NEIGHBORS, find_path
from simulation.world.resources import ResourceKind
from simulation.world.terrain import Terrain


# Satiety and hydration go from FULL down to 0. Reaching 0 kills.
FULL = 100

# Points lost per second.
SATIETY_DECAY = 0.8
HYDRATION_DECAY = 1.4

# At or below this, the human eats or drinks from the inventory, or goes
# gather food or water if it has none.
SEEK_THRESHOLD = 55

# What consuming one unit restores, in order of preference: bread is
# eaten before raw wheat.
NOURISHMENT = {
    Item.BREAD: ('satiety', 50),
    Item.WHEAT: ('satiety', 30),
    Item.WATER: ('hydration', 40)
}

# Goods that restore each need, best first.
FOODS = {
    'satiety': (Item.BREAD, Item.WHEAT),
    'hydration': (Item.WATER,)
}

# What a human gathers when a need is low and it has nothing to consume.
SOURCES = {
    'satiety': Item.WHEAT,
    'hydration': Item.WATER
}

# Units a human keeps in reserve when nothing is urgent, for each need.
RESERVE = {
    'satiety': 2,
    'hydration': 2
}

# Units of their own resource a ruler keeps in the store for sale, and
# carries to pay for what it buys (stone and wood only).
STOCK_TARGET = 20
# Under the institution the target grows with the price, up to this.
STOCK_CAP = 200

# Tiles from a seller within which a buyer of seeds can trade with them.
SEED_REACH = 2

# Disobedience: at each decision a worker may start breaking the rules,
# with a chance of DEFY_CHANCE times its ambition plus its hardship. A
# ruler sees a broken rule within RULER_SIGHT tiles.
DEFY_CHANCE = 0.03
RULER_SIGHT = 5

# What a defiant worker needs for a spear, and hides or trades for.
ARMS = (Item.STONE, Item.WOOD)

# Strength in a fight: an inborn trait, times SPEAR_BONUS when armed,
# times a condition that falls to half as hunger or thirst reach zero.
STRENGTH_RANGE = (0.5, 1.5)
SPEAR_BONUS = 2

# Tiles from their ruler within which guards stay.
ESCORT_DISTANCE = 2
RULER_CARRY = 2

# Resources gathered from free sources to pay with, when a human has
# nothing to offer, in order of preference.
EARN_ORDER = (Item.WATER, Item.WOOD, Item.STONE, Item.WHEAT)

# Chance, at each calm decision, that a human with ambition 1 decides
# to arm itself and claim a territory. It scales with ambition.
ASPIRE_CHANCE = 0.03

# Chance, at each calm decision, that a ruler with ambition 1 decides
# to grow their territory around another source of their resource.
EXPAND_CHANCE = 0.03

# Hardship: the share of recent time an unarmed human spends paying for
# food and water (gathering to pay, walking to buy), averaged over about
# HARDSHIP_WINDOW seconds. From HARDSHIP_LIMIT on, it accepts a ruler's
# offer of keep in exchange for work. A purchase that fails adds
# FAILED_PAYMENT.
HARDSHIP_WINDOW = 120
HARDSHIP_LIMIT = 0.5
FAILED_PAYMENT = 0.25

# Resources claimed in order of preference, when several have the same
# number of rulers: weapon materials first, then food, then water.
CLAIM_ORDER = (Item.STONE, Item.WOOD, Item.WHEAT, Item.WATER)

# Tiles per second.
WALK_SPEED = 2.5

# How far a wandering human goes, in tiles, and how long it rests
# between walks, in seconds.
WANDER_DISTANCE = 6
REST_SECONDS = (0.5, 2.5)


class Goal(Enum):
    REST = 'rest'
    WANDER = 'wander'
    GATHER = 'gather'
    CRAFT = 'craft'
    CLAIM = 'claim'
    TRADE = 'trade'
    HOME = 'home'
    JOIN = 'join'
    PLANT = 'plant'
    SEEDS = 'seeds'
    SECRET = 'secret'
    ESCORT = 'escort'
    COLLECT = 'collect'
    SMUGGLE = 'smuggle'
    ARM = 'arm'
    CHALLENGE = 'challenge'


class Sex(Enum):
    FEMALE = 'female'
    MALE = 'male'


class Facing(Enum):
    DOWN = 0
    LEFT = 1
    RIGHT = 2
    UP = 3


@dataclass
class Human:
    '''
    For now a human only survives: it gathers food and water, keeps a
    small reserve, bakes bread when it can spare the water, eats and
    drinks from its inventory, and wanders. Everything social comes
    later.

    An ambitious human may decide, when calm, to gather stone and wood,
    make a spear and claim a territory around a free source. Humans
    obey the laws of society: they never gather in someone else's
    territory.
    '''

    id: int

    # Position in tiles: (3, 4) is the center of tile (3, 4).
    x: float
    y: float

    satiety: float = FULL
    hydration: float = FULL
    alive: bool = True

    # From 0 to 1: how likely the human is to seek power. A trait, not
    # a social class.
    ambition: float = 0.0
    strength: float = 1.0

    # Decided to arm itself and claim a territory, and working on it.
    aspiring: bool = False

    # A ruler who decided to grow their territory, and is on the way.
    expanding: bool = False

    inventory: Inventory = field(default_factory=Inventory)

    goal: Goal = Goal.REST

    # Item the human is walking to gather, gathering or making.
    target_item: Item | None = None

    facing: Facing = Facing.DOWN
    path: list = field(default_factory=list)
    rest_time: float = 0.0

    # Seconds of work (gathering or making) left; above 0 the human
    # stands still.
    work_time: float = 0.0

    # Territory whose store the human is walking to, to buy.
    trade_with: int | None = None

    # Territory whose store receives what the human is gathering: a
    # ruler restocking their own, or a worker working for their ruler.
    deposit_to: int | None = None

    # Id of the ruler the human works for, in exchange for protection.
    employer: int | None = None

    # Tile of the human's grave, once dead, until wheat uses it up.
    grave: tuple | None = None
    buried: bool = False

    # Whether what the human is doing now is paying for food or water.
    paying: bool = False

    hardship: float = 0.0

    # A ruler going home to take from their store what pays for a good
    # they want to buy: (price, goods not to pay with).
    fetch_payment: tuple | None = None

    # Territory whose store the human is baking bread for, from the
    # store's wheat and water.
    bake_for: int | None = None

    # Wheat bought to plant, not to eat.
    seeds: int = 0

    # A worker who has started breaking the rules: hiding stone and wood,
    # trading in secret, gathering for itself, arming itself.
    defiant: bool = False

    # A ruler this human means to fight for their territory.
    rival: int | None = None

    # Working for a ruler to pay a debt, until it is paid.
    bound: bool = False

    # A debtor this ruler is going to collect from.
    collect_from: int | None = None

    # A defiant worker going to steal from another ruler's territory.
    stealing: bool = False

    # Family (see family): parents' ids, when it was born and when it
    # grows up (None once an adult), who raises it, the father of the
    # child it carries and when that child is due, when it may become
    # pregnant again, and a ruler's heir.
    sex: Sex = Sex.FEMALE
    mother: int | None = None
    father: int | None = None
    born_at: float = 0.0
    grows_at: float | None = None
    raised_by: int | None = None
    pregnant_by: int | None = None
    due_at: float | None = None
    fertile_at: float = 0.0
    heir: int | None = None

    @property
    def tile(self):
        return round(self.x), round(self.y)

    @property
    def restocking(self):
        return self.deposit_to is not None

    @property
    def working(self):
        return self.work_time > 0

    @property
    def activity(self):
        if not self.alive:
            return 'dead'

        if self.goal is Goal.GATHER and self.restocking and self.employer is not None:
            verb = 'working' if self.working else 'going to work'

            return f'{verb} ({self.target_item.value})'

        if self.goal is Goal.GATHER:
            verb = 'gathering' if self.working else 'going to gather'

            return f'{verb} {self.target_item.value}'

        if self.goal is Goal.CRAFT and self.bake_for is not None:
            return 'baking bread for the store'

        if self.goal is Goal.CRAFT:
            return f'making {self.target_item.value}'

        if self.goal is Goal.PLANT:
            return 'going to plant wheat'

        if self.goal is Goal.SEEDS:
            return f'going to buy seeds from human {self.trade_with}'

        if self.goal is Goal.SECRET:
            return f'going to trade in secret with human {self.trade_with}'

        if self.goal is Goal.COLLECT:
            return f'going to collect a debt from human {self.collect_from}'

        if self.goal is Goal.SMUGGLE:
            return f'going to buy {self.target_item.value} in secret'

        if self.goal is Goal.ARM:
            return f'going to buy {self.target_item.value} for a spear'

        if self.goal is Goal.GATHER and self.stealing:
            return f'going to steal {self.target_item.value}'

        if self.goal is Goal.ESCORT:
            return f'escorting human {self.employer}'

        if self.goal is Goal.CHALLENGE:
            return f'going to challenge human {self.rival}'

        if self.goal is Goal.CLAIM:
            verb = 'going to extend over' if self.expanding else 'going to claim'

            return f'{verb} {self.target_item.value}'

        if self.goal is Goal.TRADE:
            return f'going to buy {self.target_item.value}'

        if self.goal is Goal.HOME:
            if self.fetch_payment is not None:
                return 'going home for goods to trade'

            return 'going home' if self.employer is None else 'going to the ruler\'s store'

        if self.goal is Goal.JOIN:
            return 'going to offer work'


        return self.goal.value

    @property
    def armed(self):
        return self.inventory.has(Item.SPEAR)

    @property
    def child(self):
        return self.grows_at is not None

    @property
    def pregnant(self):
        return self.pregnant_by is not None

    @property
    def guard(self):
        '''
        An armed human who serves a ruler.
        '''
        return self.employer is not None and self.armed

    def fighting_strength(self, armed=None):
        armed = self.armed if armed is None else armed
        condition = 0.5 + 0.5 * min(self.satiety, self.hydration) / FULL

        # A pregnant female, or a child, fights at half strength.
        if self.child or self.pregnant:
            condition /= 2

        return self.strength * (SPEAR_BONUS if armed else 1) * condition

    def update(self, dt, world):
        if not self.alive:
            return

        self.satiety = max(0.0, self.satiety - SATIETY_DECAY * dt)
        self.hydration = max(0.0, self.hydration - HYDRATION_DECAY * dt)
        self.hardship += (float(self.paying) - self.hardship) * min(1.0, dt / HARDSHIP_WINDOW)

        if self.satiety <= 0 or self.hydration <= 0:
            self.die()
            return

        if self.child:
            from simulation.agents.family import feed
            feed(world, self)

        self._tend_store(world)
        self._consume()

        if self.working:
            self.work_time -= dt

            if not self.working:
                if self.goal is Goal.CRAFT:
                    self._finish_crafting(world)
                else:
                    self._finish_gathering(world)

            return

        if self.path:
            self._walk(dt)

            if not self.path:
                self._arrive(world)

            return

        self.rest_time -= dt

        # An urgent need interrupts the rest.
        if self.rest_time <= 0 or self._missing_needs():
            self._decide(world)

    def die(self):
        self.alive = False
        self.path.clear()
        self.goal = Goal.REST
        self.target_item = None
        self.work_time = 0.0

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

    def _not_to_pay_with(self, world, attribute):
        '''
        Paying for food with food, or water with water, gains nothing.
        Under the bread monopoly, though, a free human pays for bread
        with wheat: the seeds it trades to survive. No store sells
        wheat back, so this cannot go round in circles.
        '''
        goods = FOODS[attribute]

        if attribute == 'satiety' and world.bread_monopoly is not None and self._free(world):
            goods = tuple(good for good in goods if good is not Item.WHEAT)

        # A defiant worker keeps the stone and wood for its spear.
        if self.defiant:
            goods = (*goods, *self._keep())

        return goods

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

    def _take_from(self, store):
        '''
        Takes from a store the food and water missing for the reserve.
        '''
        for attribute, goods in FOODS.items():
            for good in goods:
                while self._supply(attribute) < RESERVE[attribute] and self.inventory.space > 0 and store.remove(good):
                    self.inventory.add(good, 1)

    def _tend_store(self, world):
        '''
        A ruler inside their territory takes from the store what it
        needs, and leaves there what it has to sell. A worker inside
        their ruler's territory takes their keep: food and water up to
        the reserve, nothing more.
        '''
        employer_territory = self._employer_territory(world)

        if employer_territory is not None and self.tile in employer_territory.tiles:
            self._take_from(employer_territory.store)

        if not self._at_home(world):
            return

        store = self._own_territory(world).store
        self._take_from(store)

        item = self._own_territory(world).item

        # Stone and wood are carried to trade. Food and water are kept up
        # to the reserve, counting the other goods that do the same job.
        attribute = next((a for a, goods in FOODS.items() if item in goods), None)

        if attribute is None:
            carry = RULER_CARRY
        else:
            others = self._supply(attribute) - self.inventory.count(item)
            carry = max(0, RESERVE[attribute] - others)

        surplus = self.inventory.count(item) - carry

        if surplus > 0:
            self.inventory.remove(item, surplus)
            store.add(item, surplus)
        else:
            while self.inventory.count(item) < carry and self.inventory.space > 0 and store.remove(item):
                self.inventory.add(item, 1)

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

    def _decide(self, world):
        self.paying = False
        self.stealing = False

        if self.child:
            self._be_child(world)
            return

        if self._accept_offer(world):
            return

        for attribute in self._missing_needs():
            if self._provide(attribute, world, urgent=True):
                return

        if self.inventory.space > 0:
            for attribute, amount in RESERVE.items():
                if self._supply(attribute) < amount and self._provide(attribute, world):
                    return

        if self._defy(world):
            return

        if self._escort(world):
            return

        if self._go_collect(world):
            return

        if self._arm_guard(world):
            return

        if self._bake_for_store(world):
            return

        if self._work(world):
            return

        if self._restock(world):
            return

        if self._plant(world):
            return

        # Bread feeds more than raw wheat, so wheat becomes bread as long
        # as at least one water is left afterwards.
        if can_craft(self.inventory, Item.BREAD) and self.inventory.count(Item.WATER) > 1:
            self.start_crafting(Item.BREAD)
            return

        if self._pursue_ambition(world):
            return

        self._wander(world)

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
            territory.center: territory
            for territory in world.territories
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

        if territory.item is not Item.WHEAT and self._go_gather_into(territory, world, Item.WHEAT):
            return True

        return self._go_gather_into(territory, world)

    def _go_home_for(self, attribute, world, territory):
        if territory is None or not any(territory.store.has(good) for good in FOODS[attribute]):
            return False

        path = find_path(world, self.tile, lambda x, y: (x, y) in territory.tiles)

        if path is None:
            return False

        self.goal = Goal.HOME
        self.target_item = None
        self.path = path

        if not path:
            self._arrive(world)

        return True

    def _go_challenge(self, world, only_rival=False):
        '''
        Walks to its rival or, without one, to the nearest ruler of what
        it needs most, to fight for their territory.
        '''
        if not self.armed or world.territories.of(self.id) is not None:
            self.rival = None
            return False

        rival = self._rival(world, only_rival)

        if rival is None:
            return False

        path = find_path(world, self.tile, lambda x, y: (x, y) == rival.tile)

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
                return rival

            self.rival = None

        if only_rival:
            return None

        # The need that is lowest decides which resource it fights for.
        attribute = min(SOURCES, key=lambda a: getattr(self, a))
        wanted = SOURCES[attribute]
        rulers = [
            world.human(territory.owner)
            for territory in world.territories
            if territory.owner != self.id
        ]

        if not rulers:
            return None

        def distance(human):
            return abs(human.x - self.x) + abs(human.y - self.y)

        preferred = [h for h in rulers if world.territories.of(h.id).item is wanted]

        return min(preferred or rulers, key=distance)

    def _challenge(self, world):
        '''
        Fights the rival when it reaches them. Returns True if it won,
        False if it lost or there was no fight, None if the rival walked
        away.
        '''
        rival = self._rival(world, only_rival=True)

        if rival is None or not self.armed:
            return False

        if abs(rival.x - self.x) > 1 or abs(rival.y - self.y) > 1:
            return None

        self.rival = None

        return fight(world, self, rival) is self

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

        if territory is None:
            self.collect_from = None
            return False

        debtors = {}

        for human in overdue(world, territory):
            if human is not self and human.employer != self.id and enforceable(world, territory, human):
                debtors.setdefault(human.tile, human)

        if not debtors:
            self.collect_from = None
            return False

        near = {
            (x + dx, y + dy): human
            for (x, y), human in debtors.items()
            for dx in (-1, 0, 1) for dy in (-1, 0, 1)
        }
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

        if territory is None or debtor is None or not debtor.alive or creditor(world, territory, debtor) is not territory:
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
            human for human in world.humans
            if human.alive and human.employer == self.id and not human.armed and not human.defiant
            and not human.child and not human.pregnant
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
                territory.center: territory
                for territory in world.territories
                if territory.owner != self.id and territory.store.has(wanted)
            }

            if stores:
                item = wanted
                break
        else:
            return False

        price = value(world, item)

        if choose_payment(world, self.inventory, price, exclude=exclude) is None:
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

        if territory is None or self.tile != territory.center or item is None:
            return False

        if not trade(world, self.inventory, territory.store, item, ARMS + (Item.SPEAR,), account=(territory, self), ruler=True):
            return False

        world.record(Kind.ARMS_BOUGHT, ruler=self.id, territory=territory.id, item=item)

        return True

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
        if self.employer is None:
            return False

        # A guard is already armed: defiant, it turns on its ruler.
        if self.guard:
            if world.rng.random() >= DEFY_CHANCE * (self.ambition + self.hardship):
                return False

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
        produced = territory.item if territory is not None else None

        wanted = [item for item in missing if item is not produced]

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
            territory.center: territory
            for territory in world.territories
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

        if territory is None or self.tile != territory.center or item is None:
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
            if self._secret_partner(world, human, item):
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

    def _bake_for_store(self, world):
        '''
        Under the bread monopoly, a ruler and their workers turn the
        store's wheat into bread, the only food it sells, fetching water
        for it when the store has none.
        '''
        if world.bread_monopoly is None:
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
        A ruler of something other than wheat, while someone rules
        wheat, plants wheat in their own territory, on graves first
        (wheat grows faster there), with the wheat it can spare: beyond
        its own reserve, or beyond what its store keeps.
        '''
        territory = self._own_territory(world)

        if territory is None or territory.item is Item.WHEAT or not world.territories.ruled(Item.WHEAT):
            return False

        field = sum(
            1 for (x, y), node in world.resources.items()
            if node.kind is ResourceKind.WHEAT and (x, y) in territory.tiles
        )

        has_seed = self.seeds > 0 and self.inventory.has(Item.WHEAT)
        has_spare = self.inventory.has(Item.WHEAT) and self._supply('satiety') > RESERVE['satiety']

        if not has_seed and not has_spare:
            if self.inventory.space <= 0:
                return False

            if territory.store.count(Item.WHEAT) <= stock_target(world, Item.WHEAT):
                # With no wheat of their own and none free to gather,
                # they buy seeds from the free.
                if field == 0 and not territory.store.has(Item.WHEAT) and self._gather_path(Item.WHEAT, world) is None:
                    return self._go_buy_seeds(world)

                return False

            if not self._at_home(world):
                return self._go_into(territory, world)

            territory.store.remove(Item.WHEAT)
            self.inventory.add(Item.WHEAT, 1)

        def plantable(x, y):
            return (x, y) in territory.tiles and can_plant(world, x, y)

        path = find_path(world, self.tile, lambda x, y: (x, y) in world.graves and plantable(x, y))

        if path is None:
            path = find_path(world, self.tile, plantable)

        if path is None:
            return False

        self.goal = Goal.PLANT
        self.target_item = Item.WHEAT
        self.path = path

        if not path:
            self._arrive(world)

        return True

    def _go_buy_seeds(self, world):
        '''
        Walks to the nearest free human who would sell wheat, paying from
        what it carries or, without enough, fetching the payment from
        its store first.
        '''
        price = value(world, Item.WHEAT)
        has_richer = any(self.inventory.has(item) for item in richer_than(Item.WHEAT))

        if not has_richer and choose_payment(world, self.inventory, price, exclude=(Item.WHEAT,)) is None:
            return self._go_fetch_payment(world, price, (Item.WHEAT,))

        sellers = {}

        for human in world.humans:
            if human is not self and human.alive and human._free(world) and self._seed_payment(world, human):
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
        if seller.spare_wheat() > 0:
            return choose_payment(world, self.inventory, value(world, Item.WHEAT), exclude=(Item.WHEAT,))

        if not seller.inventory.has(Item.WHEAT):
            return None

        food = next((item for item in richer_than(Item.WHEAT) if self.inventory.has(item)), None)

        return {food: 1} if food is not None else None

    def spare_wheat(self):
        '''
        Wheat beyond the food reserve: what a free human sells as seed.
        '''
        return min(self.inventory.count(Item.WHEAT), self._supply('satiety') - RESERVE['satiety'])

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

    def _go_gather_for(self, territory, item, world):
        '''
        Gathers the item for the territory's store, wherever the human
        may gather it for their ruler.
        '''
        path = find_path(world, self.tile, lambda x, y: self._may_gather_at(world, x, y, item, for_ruler=True))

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

        if territory is None or territory.store.count(territory.item) >= stock_target(world, territory.item):
            return False

        if any(human.alive and human.employer == self.id for human in world.humans):
            return False

        return self._go_gather_into(territory, world)

    def _go_gather_into(self, territory, world, item=None):
        item = item or territory.item
        path = find_path(
            world,
            self.tile,
            lambda x, y: (x, y) in territory.tiles and self._may_gather_at(world, x, y, item, for_ruler=True)
        )

        if path is None:
            return False

        self.goal = Goal.GATHER
        self.target_item = item
        self.deposit_to = territory.id
        self.path = path

        if not path:
            self._arrive(world)

        return True

    def _buy_route(self, attribute, world):
        '''
        The nearest store selling something that restores the need:
        (path, territory, good, price), or None.
        '''
        goods = FOODS[attribute]
        sellers = {
            territory.center: territory
            for territory in world.territories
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

        return choose_payment(world, self.inventory, price, exclude=self._not_to_pay_with(world, attribute), free=self._free(world)) is not None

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

        # Only free sources can be gathered, so whatever is gathered here
        # was free.
        for item in EARN_ORDER:
            if item not in exclude and self._go_gather(item, world):
                return True

        return False

    def _buy(self, world):
        territory = world.territories.get(self.trade_with)
        self.trade_with = None

        if territory is None or self.tile != territory.center:
            return

        attribute = next(a for a, goods in FOODS.items() if self.target_item in goods)
        bought = 0

        # Buys up to the reserve, while it can pay and the store has some.
        while self._supply(attribute) < RESERVE[attribute]:
            good = next((g for g in FOODS[attribute] if territory.store.has(g) and tradable(world, g)), None)

            # Paying for food with food, or water with water, gains nothing.
            if good is None or not may_buy(world, self, good):
                break

            if not trade(world, self.inventory, territory.store, good, self._not_to_pay_with(world, attribute), free=self._free(world), account=(territory, self)):
                break

            bought += 1

        if not bought:
            self.hardship = min(1.0, self.hardship + FAILED_PAYMENT)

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
        path = find_path(world, self.tile, lambda x, y: attached_source(world, x, y, item, territory))

        if path is None:
            path = find_path(world, self.tile, lambda x, y: claimable_source(world, x, y, item, self.id))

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
            path = find_path(world, self.tile, lambda x, y: claimable_source(world, x, y, item, self.id))

            if path is not None:
                self.goal = Goal.CLAIM
                self.target_item = item
                self.path = path

                if not path:
                    self._arrive(world)

                return True

        return False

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
        node = plant(world, x, y)

        # A ruler of something else grows their own wheat: the wheat
        # rulers react by trading only bread.
        territory = self._own_territory(world)
        rival = territory is not None and territory.item is not Item.WHEAT

        if rival and world.territories.ruled(Item.WHEAT) and world.bread_monopoly is None:
            world.bread_monopoly = world.time
            world.record(Kind.BREAD_MONOPOLY, ruler=self.id)

        return node

    def _may_gather_at(self, world, x, y, item, for_ruler=None):
        if for_ruler is None:
            for_ruler = self.restocking

        return can_gather(world, x, y, item) and (may_gather(world, self, x, y, for_ruler) or self._defies_at(world, x, y))

    def _gather_path(self, item, world):
        return find_path(world, self.tile, lambda x, y: self._may_gather_at(world, x, y, item))

    def _go_gather(self, item, world, path=None):
        if path is None:
            path = self._gather_path(item, world)

        if path is None:
            return False

        self.goal = Goal.GATHER
        self.target_item = item
        self.path = path

        # Already there.
        if not path:
            self._arrive(world)

        return True

    def _wander(self, world):
        rng = world.rng
        target = (
            self.tile[0] + rng.randint(-WANDER_DISTANCE, WANDER_DISTANCE),
            self.tile[1] + rng.randint(-WANDER_DISTANCE, WANDER_DISTANCE)
        )
        path = find_path(world, self.tile, lambda x, y: (x, y) == target, WANDER_DISTANCE * 2)

        if path:
            self.goal = Goal.WANDER
            self.target_item = None
            self.path = path
        else:
            self._rest(world)

    def _rest(self, world):
        self.deposit_to = None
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

        if self.goal is Goal.GATHER and self._may_gather_at(world, x, y, self.target_item):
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

        if self.goal is Goal.HOME and self.fetch_payment is not None:
            self._fetch_payment(world)

        if self.goal is Goal.CLAIM and self.expanding and may_extend(world, self):
            self._grow(world, x, y)
        elif self.goal is Goal.CLAIM and not self.expanding and claimable_source(world, x, y, self.target_item, self.id):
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
        gained = gather(world, x, y, item) if allowed or defying else 0

        if self.restocking:
            territory = world.territories.get(self.deposit_to)

            # A defiant worker keeps one stone or wood for itself.
            if self.defiant and item in ARMS and gained and self.inventory.space > 0:
                self.inventory.add(item, 1)
                gained -= 1
                world.record(Kind.RULE_BROKEN, human=self.id, rule='hidden')
                self._risk(world)

            # Lost if the territory ended meanwhile.
            if territory is not None:
                territory.store.add(item, gained)

                # A debtor's work pays its debt.
                if creditor(world, territory, self) is territory:
                    settle(world, territory, self, gained * value(world, item))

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
        wants_more = item is Item.WATER and self.inventory.count(item) < RESERVE['hydration']

        if added and wants_more and self.inventory.space > 0 and self._may_gather_at(world, x, y, item):
            self.work_time = GATHER_SECONDS[item]
            return

        self._rest(world)

    def _fetch_payment(self, world):
        price, exclude = self.fetch_payment
        self.fetch_payment = None
        territory = self._own_territory(world)

        if territory is None or not self._at_home(world):
            return

        payment = choose_payment(world, territory.store, price, exclude=exclude)

        if payment is None:
            return

        for good, units in payment.items():
            moved = self.inventory.add(good, units)
            territory.store.remove(good, moved)

    def _join(self, world):
        territory = world.territories.get(self.trade_with)
        self.trade_with = None

        if territory is None or self.tile != territory.center or self.armed:
            return

        # The ruler accepts anyone: workers add to their wealth.
        self.employer = territory.owner
        self.hardship = 0.0
        self._take_from(territory.store)
        self._consume()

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


def _facing(dx, dy):
    if abs(dx) >= abs(dy):
        return Facing.LEFT if dx < 0 else Facing.RIGHT

    return Facing.UP if dy < 0 else Facing.DOWN


def spawn_humans(world, count):
    '''
    Places humans on random walkable tiles, with satiety and hydration
    already partly spent so they do not all get hungry at the same
    moment.
    '''
    rng = world.rng
    humans = []

    while len(humans) < count:
        x, y = rng.randrange(world.width), rng.randrange(world.height)

        if not world.terrain_at(x, y).walkable:
            continue

        human = Human(len(world.humans) + len(humans), x, y)
        human.satiety = rng.uniform(SEEK_THRESHOLD, FULL)
        human.hydration = rng.uniform(SEEK_THRESHOLD, FULL)
        human.rest_time = rng.uniform(*REST_SECONDS)

        # Squared: most humans have little ambition, a few have a lot.
        human.ambition = rng.random() ** 2
        human.strength = rng.uniform(*STRENGTH_RANGE)
        human.sex = rng.choice((Sex.MALE, Sex.FEMALE))

        humans.append(human)

    world.humans.extend(humans)

    return humans


def stock_target(world, item):
    '''
    How much of their resource a ruler keeps in store. Under the
    institution, a dearer resource is worth stocking more of.
    '''
    if world.institution is None:
        return STOCK_TARGET

    return min(STOCK_CAP, STOCK_TARGET * value(world, item))


def offers_keep(store):
    '''
    A store that can keep a worker: it has food and water.
    '''
    return all(any(store.has(good) for good in goods) for goods in FOODS.values())


def richer_than(food):
    '''
    Foods that restore the same need as the given one, and more of it,
    the most nourishing first.
    '''
    attribute, amount = NOURISHMENT[food]

    return sorted(
        (item for item, (restores, more) in NOURISHMENT.items() if restores == attribute and more > amount),
        key=lambda item: -NOURISHMENT[item][1]
    )
