'''
What every part of a human shares: the numbers that tune it, its goals
and a few rules about stores and food.
'''

from enum import Enum

from simulation.humanity.economy import Item
from simulation.humanity.economy.prices import regulated, value


# Satiety and hydration go from FULL down to 0. Reaching 0 kills.
FULL = 100

# Points lost per second.
SATIETY_DECAY = 0.8
HYDRATION_DECAY = 1.4

# Seconds a need must still last after arriving where it is met, past
# the time it takes to gather what meets it.
ARRIVAL_SPARE = 1.0

# At or below this, the human eats or drinks from the inventory, or goes
# gather food or water if it has none.
SEEK_THRESHOLD = 55

# What consuming one unit restores, in order of preference: bread is
# eaten before raw wheat.
NOURISHMENT = {Item.BREAD: ('satiety', 50), Item.WHEAT: ('satiety', 30), Item.WATER: ('hydration', 40)}

# Goods that restore each need, best first.
FOODS = {'satiety': (Item.BREAD, Item.WHEAT), 'hydration': (Item.WATER,)}

# What a human gathers when a need is low and it has nothing to consume.
SOURCES = {'satiety': Item.WHEAT, 'hydration': Item.WATER}

# Units a human keeps in reserve when nothing is urgent, for each need.
RESERVE = {'satiety': 2, 'hydration': 2}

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

# How much faster a pregnant female gets hungry and thirsty.
PREGNANCY_DEMAND = 1.5

# Tiles per second.
WALK_SPEED = 2.5

# How far a wandering human goes, in tiles, and how long it rests
# between walks, in seconds.
WANDER_DISTANCE = 6
REST_SECONDS = (0.5, 2.5)


class Goal(Enum):
    '''
    What a human is doing or on its way to do.
    '''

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
    RAISE = 'raise'
    DELIVER = 'deliver'
    WAIT = 'wait'
    SHARE = 'share'


class Sex(Enum):
    '''
    A human's sex.
    '''

    FEMALE = 'female'
    MALE = 'male'


class Facing(Enum):
    '''
    The direction a human faces, its sprite's row.
    '''

    DOWN = 0
    LEFT = 1
    RIGHT = 2
    UP = 3


def stock_target(world, item):
    '''
    How much of their resource a ruler keeps in store. Under the
    institution, a dearer resource is worth stocking more of.
    '''
    if not regulated(world):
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
        key=lambda item: -NOURISHMENT[item][1],
    )
