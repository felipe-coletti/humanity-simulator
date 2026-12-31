'''
Buildings. A store starts as a flag at the territory's center; its
ruler and workers bring wood until it can be built. Built, it stands
over 2x2 tiles: the two below block the way, the two above can be
walked through, and the store is used at its door, the tile below.
'''

# Wood a store costs.
STORE_COST = 20

# Units a store without a building keeps of what is gathered for it.
# Payments, collections and stolen goods taken back still go in.
STORE_LIMIT = 20

# Tiles of a store, from its top-left tile.
STORE_TILES = ((0, 0), (1, 0), (0, 1), (1, 1))
STORE_BLOCKED = ((0, 1), (1, 1))
STORE_DOOR = (0, 2)

# Wood the institution's building costs, in proportion to its area
# against a store's: 20 x 9 / 4.
INSTITUTION_COST = 45

# Its 3x3 tiles: the two rows below block the way, the one above can be
# walked through, and its door is below the middle.
INSTITUTION_TILES = tuple((x, y) for y in range(3) for x in range(3))
INSTITUTION_BLOCKED = tuple((x, y) for y in (1, 2) for x in range(3))
INSTITUTION_DOOR = (1, 3)


def room(territory):
    '''
    Units the store can still take of what is gathered for it.
    '''
    if territory.site is not None:
        return float('inf')

    return max(0, STORE_LIMIT - territory.store.total)


def wants_wood(territory):
    '''
    Whether the store still needs wood before it is built.
    '''
    return territory.site is None and territory.wood < STORE_COST


def footprint(site, offsets=STORE_TILES):
    '''
    The tiles a building takes on a site.
    '''
    x, y = site

    return {(x + dx, y + dy) for dx, dy in offsets}


def door(site):
    '''
    The tile in front of a store's door.
    '''
    return site[0] + STORE_DOOR[0], site[1] + STORE_DOOR[1]


def bring_wood(world, territory, units):
    '''
    Adds wood to the building's pile and builds once there is enough.
    Returns the units used; the rest is left to the store.
    '''
    used = min(units, STORE_COST - territory.wood) if wants_wood(territory) else 0
    territory.wood += used

    if territory.site is None and territory.wood >= STORE_COST:
        build(world, territory)

    return used


def build(world, territory):
    '''
    Builds the store on the free site nearest the center, inside the
    territory: its tiles and door walkable and with nothing on them,
    and none of them under another building. Waits if there is none.
    '''
    from simulation.world.events import Kind

    site = find_site(world, territory)

    if site is None:
        return False

    territory.site = site
    world.territories.raise_building(territory)
    world.record(Kind.BUILT, territory=territory.id, ruler=territory.owner)

    return True


def find_site(world, territory):
    '''
    The tile nearest the center where the store fits, or None.
    '''
    cx, cy = territory.center
    sites = sorted(territory.tiles, key=lambda tile: (abs(tile[0] - cx) + abs(tile[1] - cy), tile))

    for site in sites:
        tiles = footprint(site) | {door(site)}

        if all(fits(world, territory, tile) for tile in tiles):
            return site

    return None


def fits(world, territory, tile):
    '''
    Whether the store fits with its corner on the tile.
    '''
    return (
        tile in territory.tiles
        and world.terrain_at(*tile).walkable
        and world.resource_at(*tile) is None
        and tile not in world.territories.built
        and tile not in world.graves
    )
