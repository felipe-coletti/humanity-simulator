'''
A human: needs (hunger, thirst), movement and decisions. Its behavior is
split by subject into the classes it inherits from.
'''

from dataclasses import dataclass, field

from i18n import _, she
from simulation.agents.actions import Actions
from simulation.agents.appearance import give_looks
from simulation.agents.caring import Caring
from simulation.agents.common import (
    FULL,
    HARDSHIP_WINDOW,
    HYDRATION_DECAY,
    PREGNANCY_DEMAND,
    RESERVE,
    REST_SECONDS,
    SATIETY_DECAY,
    SEEK_THRESHOLD,
    SPEAR_BONUS,
    STRENGTH_RANGE,
    Facing,
    Goal,
    Sex,
)
from simulation.agents.defiance import Defiance
from simulation.agents.graves import Graves
from simulation.agents.knowledge import Knowledge
from simulation.agents.labor import Labor
from simulation.agents.needs import Needs
from simulation.agents.power import Power
from simulation.agents.ruling import Ruling
from simulation.agents.trading import Trading
from simulation.humanity.economy import Inventory, Item
from simulation.world.crafting import can_craft


# Goals for which what was set aside to pay with is kept.
PAYING_GOALS = (Goal.TRADE, Goal.SEEDS, Goal.ARM, Goal.SMUGGLE)


@dataclass
class Human(Needs, Trading, Labor, Ruling, Power, Defiance, Graves, Actions, Knowledge, Caring):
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

    # What it gathered for a store and carries there, apart from its own
    # goods but in the same hands: while it carries it, its own goods
    # have that much less room. And the territory it is for.
    load: Inventory = field(default_factory=Inventory)
    load_for: int | None = None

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

    # Checking that a new walk's needs last it (see needs).
    checking_trip: bool = False

    # What it knows of the world (see knowledge): the tiles it ever saw,
    # what it remembers of those out of sight, and where it last looked.
    seen: bytearray | None = None
    memory: dict = field(default_factory=dict)
    # Graves it saw with goods, and which, as they were when last seen.
    grave_memory: dict = field(default_factory=dict)
    # Whether what it sets out to gather lies in a grave.
    from_grave: bool = False
    looked_from: tuple | None = None
    home: tuple | None = None
    # Where it was last well fed, since when it is away from home, where
    # what it went to gather for food or water lies, and how scarce they
    # are at home (see knowledge._settle and _leave_home).
    fed_at: tuple | None = None
    away_since: float | None = None
    gather_from: tuple | None = None
    scarcity: float = 0.0

    # A worker who accepted keep knew the store could run short: the
    # first time it has to pay for its own food or water, until the
    # store keeps it again, adds no hardship. grace is the ruler it
    # accepted, while that first shortage has not passed; in_grace,
    # whether the shortage has begun.
    grace: int | None = None
    in_grace: bool = False

    # A ruler going home to take from their store what pays for a good
    # they want to buy: (price, goods not to pay with).
    fetch_payment: tuple | None = None
    # Goods taken from its store to pay with, until it decides on
    # something other than paying.
    set_aside: dict = field(default_factory=dict)

    # Territory whose store the human is baking bread for, from the
    # store's wheat and water.
    bake_for: int | None = None

    # Wheat bought to plant, not to eat.
    seeds: int = 0

    # A worker who has started breaking the rules: hiding stone and wood,
    # trading in secret, gathering for itself, arming itself.
    defiant: bool = False

    # The ruler a pregnant guard decided to turn on, once the child is
    # born (see defiance).
    revolt_against: int | None = None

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
    # pregnant again, and a ruler's heir. Grown, it keeps who raised it
    # and when it grew up.
    sex: Sex = Sex.FEMALE
    mother: int | None = None

    # The name the editor gave it, shown instead of its number.
    display_name: str | None = None

    # Tones of its skin and hair, from 0, the lightest (see appearance).
    skin: int | None = None
    hair: int | None = None
    left_handed: bool = False
    father: int | None = None
    born_at: float = 0.0
    grows_at: float | None = None
    raised_by: int | None = None
    pregnant_by: int | None = None
    due_at: float | None = None
    fertile_at: float = 0.0
    heir: int | None = None
    raiser: int | None = None

    # On Christmas (see caring): how long it has waited for a child left
    # behind, kin it means to give to, and the needs of kin it has
    # already weighed sharing with.
    waited_for_child: float = 0.0
    share_with: int | None = None
    share_drawn: set = field(default_factory=set)
    grew_at: float | None = None

    @property
    def forgiven(self):
        '''
        Whether paying for its own keep is still forgiven: a worker whose
        first shortage in its ruler's store has not passed.
        '''
        return self.employer is not None and self.grace == self.employer

    @property
    def tile(self):
        '''
        The tile it stands on.
        '''
        return round(self.x), round(self.y)

    @property
    def restocking(self):
        '''
        Whether it is gathering for a store.
        '''
        return self.deposit_to is not None

    @property
    def working(self):
        '''
        Whether it is in the middle of gathering or making something.
        '''
        return self.work_time > 0

    @property
    def activity(self):
        '''
        What it is doing, in words.
        '''
        return self.doing()

    def doing(self, world=None):
        '''
        What it is doing, in words; with the world, the humans it names
        are shown as the world shows them.
        '''

        def who(id):
            return world.label(id) if world is not None else id

        if not self.alive:
            return _('dead', she(self))

        if self.goal is Goal.GATHER and self.restocking and self.employer is not None:
            text = 'working ({item})' if self.working else 'going to work ({item})'

            return _(text, item=self.target_item.value)

        if self.goal is Goal.DELIVER:
            return _('carrying {item} to the store', item=self.target_item.value)

        if self.goal is Goal.GATHER and self.from_grave:
            text = 'taking {item} from a grave' if self.working else 'going to take {item} from a grave'

            return _(text, item=self.target_item.value)

        if self.goal is Goal.GATHER:
            text = 'gathering {item}' if self.working else 'going to gather {item}'

            return _(text, item=self.target_item.value)

        if self.goal is Goal.CRAFT and self.bake_for is not None:
            return _('baking bread for the store')

        if self.goal is Goal.CRAFT:
            return _('making {item}', item=self.target_item.value)

        if self.goal is Goal.PLANT:
            return _('going to plant wheat')

        if self.goal is Goal.WAIT:
            return _('waiting for {item} to ripen', item=self.target_item.value)

        if self.goal is Goal.SEEDS:
            return _('going to buy seeds from human {id}', id=who(self.trade_with))

        if self.goal is Goal.SECRET:
            return _('going to trade in secret with human {id}', id=who(self.trade_with))

        if self.goal is Goal.COLLECT:
            return _('going to collect a debt from human {id}', id=who(self.collect_from))

        if self.goal is Goal.SMUGGLE:
            return _('going to buy {item} in secret', item=self.target_item.value)

        if self.goal is Goal.ARM:
            return _('going to buy {item} for a spear', item=self.target_item.value)

        if self.goal is Goal.GATHER and self.stealing:
            return _('going to steal {item}', item=self.target_item.value)

        if self.goal is Goal.ESCORT:
            return _('escorting human {id}', id=who(self.employer))

        if self.goal is Goal.CHALLENGE:
            return _('going to challenge human {id}', id=who(self.rival))

        if self.goal is Goal.CLAIM:
            text = 'going to extend over {item}' if self.expanding else 'going to claim {item}'

            return _(text, item=self.target_item.value)

        if self.goal is Goal.TRADE:
            return _('going to buy {item}', item=self.target_item.value)

        if self.goal is Goal.HOME:
            if self.fetch_payment is not None:
                return _('going home for goods to trade')

            ruler = next((h for h in world.humans if h.id == self.employer), None) if world is not None else None

            return _('going home') if self.employer is None else _("going to the ruler's store", she(ruler))

        if self.goal is Goal.JOIN:
            return _('going to offer work')

        if self.goal is Goal.SHARE:
            return _(
                'going to give {item} to {human}',
                item=self.target_item.value,
                human=world.label(self.share_with) if world is not None else self.share_with,
            )

        return _(self.goal.value)

    @property
    def armed(self):
        '''
        Whether it carries a spear.
        '''
        return self.inventory.has(Item.SPEAR)

    @property
    def child(self):
        '''
        Whether it is still a child.
        '''
        return self.grows_at is not None

    @property
    def pregnant(self):
        '''
        Whether it is pregnant.
        '''
        return self.pregnant_by is not None

    @property
    def guard(self):
        '''
        An armed human who serves a ruler.
        '''
        return self.employer is not None and self.armed

    def fighting_strength(self, armed=None):
        '''
        Its strength in a fight: its own, its spear and how fed it is.
        '''
        armed = self.armed if armed is None else armed
        condition = 0.5 + 0.5 * min(self.satiety, self.hydration) / FULL

        # A pregnant female, or a child, fights at half strength.
        if self.child or self.pregnant:
            condition /= 2

        return self.strength * (SPEAR_BONUS if armed else 1) * condition

    def update(self, dt, world):
        '''
        Lives dt seconds: needs fall, it eats, works and decides.
        '''
        if not self.alive:
            return

        # Pregnant, a female feeds two.
        demand = PREGNANCY_DEMAND if self.pregnant else 1
        self.satiety = max(0.0, self.satiety - SATIETY_DECAY * demand * dt)
        self.hydration = max(0.0, self.hydration - HYDRATION_DECAY * demand * dt)
        forgiven = self.paying and self.forgiven

        if forgiven:
            self.in_grace = True

        self.hardship += (float(self.paying and not forgiven) - self.hardship) * min(1.0, dt / HARDSHIP_WINDOW)

        if self.satiety <= 0 or self.hydration <= 0:
            self.die()
            return

        self._look(world)
        self._leave_home(dt, world)
        self._settle(world)

        if self.child:
            from simulation.agents.family import feed

            feed(world, self)

        self._tend_store(world)
        self._feed_children(world)
        self._consume(world)

        if self.working:
            self.work_time -= dt

            if not self.working:
                if self.goal is Goal.CRAFT:
                    self._finish_crafting(world)
                else:
                    self._finish_gathering(world)

            return

        if self.path:
            if self._waits_for_child(dt, world):
                return

            self._walk(dt)

            if not self.path:
                self._arrive(world)
                self._check_trip(world)

            return

        self.rest_time -= dt

        # An urgent need interrupts the rest.
        if self.rest_time <= 0 or self._missing_needs():
            self._decide(world)
            self._check_trip(world)

            if self.goal not in PAYING_GOALS and self.fetch_payment is None:
                self.set_aside = {}

    def die(self):
        '''
        Dies where it is.
        '''
        self.alive = False
        self.path.clear()
        self.goal = Goal.REST
        self.target_item = None
        self.work_time = 0.0

    def _decide(self, world):
        '''
        Takes the first step of DECISIONS that it sets out on; with none,
        it wanders. A child only follows whoever raises it.
        '''
        self.paying = False
        self.stealing = False
        self.from_grave = False

        if self.child:
            self._be_child(world)
            return

        for _name, step in DECISIONS:
            if step(self, world):
                return

        self._wander(world)

    def _provide_urgent(self, world):
        return any(self._provide(attribute, world, urgent=True) for attribute in self._missing_needs())

    def _keep_reserve(self, world):
        if self.inventory.space <= 0:
            return False

        return any(
            self._supply(attribute) < self._reserve(attribute, world) and self._provide(attribute, world)
            for attribute in RESERVE
        )

    def _make_bread(self, world):
        # Bread feeds more than raw wheat, so wheat becomes bread as long
        # as at least one water is left afterwards.
        if can_craft(self.inventory, Item.BREAD) and self.inventory.count(Item.WATER) > 1:
            self.start_crafting(Item.BREAD)
            return True

        return False


# What a grown human weighs when it decides, in order: the first it sets
# out on is what it does. Each step is (what it is, the step), the step
# returning whether it set out.
DECISIONS = (
    ('accept an offer of work', lambda human, world: human._accept_offer(world)),
    # Hands full with a store's goods among them: those go first, to make
    # room.
    (
        'make room: carry a full load to its store',
        lambda human, world: bool(human.load.total) and human.inventory.space == 0 and human._haul(world, now=True),
    ),
    ('provide for an urgent need', Human._provide_urgent),
    ('keep the reserve of food and water', Human._keep_reserve),
    ('go back to a hungry child', lambda human, world: human._go_to_hungry_child(world)),
    ('give to someone in need', lambda human, world: human._share(world)),
    ('defy its ruler', lambda human, world: human._defy(world)),
    ('rise as a guard', lambda human, world: human._raise_as_guard(world)),
    ('escort its ruler', lambda human, world: human._escort(world)),
    ('collect a debt', lambda human, world: human._go_collect(world)),
    ('arm a guard', lambda human, world: human._arm_guard(world)),
    ('bake bread for its store', lambda human, world: human._bake_for_store(world)),
    # What it carries for a store goes there once it is enough.
    ('carry a load to its store', lambda human, world: human._haul(world)),
    ('work for its ruler', lambda human, world: human._work(world)),
    ('raise the institution', lambda human, world: human._raise_institution(world)),
    ('gather the keep its store lacks', lambda human, world: human._gather_keep(human._own_territory(world), world)),
    ('restock its store', lambda human, world: human._restock(world)),
    ('build its store', lambda human, world: human._build(world)),
    # Nothing more to gather for it: what it carries goes now.
    ('carry what it has to its store', lambda human, world: human._haul(world, now=True)),
    ('plant wheat', lambda human, world: human._plant(world)),
    ('make bread', Human._make_bread),
    ('pursue its ambition', lambda human, world: human._pursue_ambition(world)),
)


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

        human = Human(world.next_human_id + len(humans), x, y)
        human.satiety = rng.uniform(SEEK_THRESHOLD, FULL)
        human.hydration = rng.uniform(SEEK_THRESHOLD, FULL)
        human.rest_time = rng.uniform(*REST_SECONDS)

        # Squared: most humans have little ambition, a few have a lot.
        human.ambition = rng.random() ** 2
        human.strength = rng.uniform(*STRENGTH_RANGE)
        human.sex = rng.choice((Sex.MALE, Sex.FEMALE))
        give_looks(world, human)

        humans.append(human)

    world.humans.extend(humans)

    return humans
