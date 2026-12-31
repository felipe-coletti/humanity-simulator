'''
Prices, as barter ratios, not a currency.

At first they are imposed by force: a resource with a ruler is worth
FORCE_MULTIPLIER units of a resource without one, and between rulers
their resources are worth the same.

Once the economic institution exists, they come from scarcity: the
most abundant resource is worth 1, and each other one is worth as many
units of it as it is rarer. Only quantities count, never owners.
'''

from simulation.humanity.economy.items import Item


FORCE_MULTIPLIER = 5

RAW = (Item.STONE, Item.WOOD, Item.WHEAT, Item.WATER, Item.FLOWER)

# Products are worth what goes into them.
PRODUCTS = {
    Item.BREAD: (Item.WHEAT, Item.WATER),
    Item.SPEAR: (Item.STONE, Item.WOOD),
    Item.FERTILIZER: (Item.FLOWER, Item.FLOWER),
}


def regulated(world):
    '''
    Prices come from scarcity once the institution's building stands.
    '''
    return world.institution is not None and world.institution.built


def value(world, item):
    '''
    What the item is worth today: by force, or by scarcity once regulated.
    '''
    if regulated(world):
        return scarcity_value(world, item)

    return force_value(world, item)


def base_value(item):
    '''
    What the item is worth when nothing makes it dear: a raw resource 1,
    as one without a ruler or the most abundant, a product its inputs.
    '''
    if item in PRODUCTS:
        return sum(base_value(input) for input in PRODUCTS[item])

    return 1


def dear(world, item):
    '''
    Whether today's price is above the item's base.
    '''
    return value(world, item) > base_value(item)


def force_value(world, item):
    '''
    The item's price imposed by force.
    '''
    if item in PRODUCTS:
        return sum(force_value(world, input) for input in PRODUCTS[item])

    return FORCE_MULTIPLIER if world.territories.ruled(item) else 1


def scarcity_value(world, item):
    '''
    The item's price by scarcity.
    '''
    if item in PRODUCTS:
        return sum(scarcity_value(world, input) for input in PRODUCTS[item])

    return scarcity_prices(world)[item]


def existing_units(world):
    '''
    Units of each resource in society: every store and every living
    human's inventory, bread counted as the wheat and water in it.
    '''
    units = dict.fromkeys(RAW, 0)
    inventories = [t.store for t in world.territories]
    inventories += [h.inventory for h in world.humans if h.alive]

    for inventory in inventories:
        for item in RAW:
            units[item] += inventory.count(item)

        # Baked wheat still exists: each bread counts as its wheat and
        # water, so the monopoly does not make wheat look rare.
        for item in PRODUCTS[Item.BREAD]:
            units[item] += inventory.count(Item.BREAD)

    return units


def scarcity_prices(world):
    '''
    Computed once per update of the world.
    '''
    cache = world.price_cache

    if cache.get('time') != world.time:
        # A resource nobody has counts as one unit, the rarest possible.
        units = {item: max(1, count) for item, count in existing_units(world).items()}
        most = max(units.values())
        cache['time'] = world.time
        cache['prices'] = {item: most / count for item, count in units.items()}

    return cache['prices']


def price_list(world):
    '''
    Today's price of every item.
    '''
    return {item: value(world, item) for item in Item}
