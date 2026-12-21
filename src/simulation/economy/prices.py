'''
Prices imposed by force: a resource with a ruler is worth
FORCE_MULTIPLIER units of a resource without one. Between rulers, their
resources are worth the same. These are barter ratios, not a currency.
'''

from simulation.economy.items import Item


FORCE_MULTIPLIER = 5

RAW = (Item.STONE, Item.WOOD, Item.WHEAT, Item.WATER)

# Products are worth what goes into them.
PRODUCTS = {
    Item.BREAD: (Item.WHEAT, Item.WATER),
    Item.SPEAR: (Item.STONE, Item.WOOD)
}


def value(world, item):
    if item in PRODUCTS:
        return sum(value(world, input) for input in PRODUCTS[item])

    return FORCE_MULTIPLIER if world.territories.ruled(item) else 1


def price_list(world):
    return {item: value(world, item) for item in Item}
