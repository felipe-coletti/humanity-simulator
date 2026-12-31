'''
The institution's building. Its founders split its cost in wood by how
much each gains from prices by scarcity; their stores give the wood and
a worker of each, or the founder itself with none, carries it to the
work, on free land between their stores. Until it is built, prices are
still imposed by force, and credit does not pass to it.
'''

from simulation.humanity.territory.buildings import INSTITUTION_COST, INSTITUTION_DOOR, INSTITUTION_TILES, footprint
from simulation.world.events import Kind


def found(world, institution):
    '''
    Splits the cost among the founders and chooses where the wood is
    piled.
    '''
    from simulation.humanity.institutions.institution import gains_of

    institution.gains = gains_of(world, institution.founders)
    institution.owed = split(INSTITUTION_COST, institution.gains)
    institution.pile = pile_for(world, institution.founders)


def split(units, weights):
    '''
    Whole units in proportion to the weights, the remainders going to
    the largest fractions; with no weight, as evenly as possible.
    '''
    ids = sorted(weights)

    if not ids:
        return {}

    total = sum(weights.values())
    exact = {id: units * (weights[id] / total if total > 0 else 1 / len(ids)) for id in ids}
    parts = {id: int(exact[id]) for id in ids}
    left = units - sum(parts.values())

    for id in sorted(ids, key=lambda id: (parts[id] - exact[id], id))[:left]:
        parts[id] += 1

    return parts


def pile_for(world, founders):
    '''
    The free tile, outside every territory, nearest the middle of the
    founders' stores.
    '''
    doors = [world.territories.of(id).door for id in founders if world.territories.of(id) is not None]

    if not doors:
        return None

    mx = sum(x for x, _ in doors) / len(doors)
    my = sum(y for _, y in doors) / len(doors)
    tiles = [(x, y) for y in range(world.height) for x in range(world.width) if free(world, (x, y))]

    return min(tiles, key=lambda tile: (abs(tile[0] - mx) + abs(tile[1] - my), tile), default=None)


def free(world, tile):
    '''
    A tile owned by no one, walkable, with nothing on it.
    '''
    return (
        world.in_bounds(*tile)
        and world.territories.at(*tile) is None
        and world.terrain_at(*tile).walkable
        and world.resource_at(*tile) is None
        and tile not in world.territories.built
        and tile not in world.graves
    )


def owes(world, ruler_id):
    '''
    What the ruler still owes toward the building.
    '''
    institution = world.institution

    if institution is None or institution.built:
        return 0

    return institution.owed.get(ruler_id, 0)


def deliver(world, ruler_id, units):
    '''
    Wood brought to the work for a founder. Returns the units used.
    '''
    used = min(units, owes(world, ruler_id))

    if used > 0:
        world.institution.owed[ruler_id] -= used
        world.institution.wood += used

    return used


def inherit_part(world, ruler_id, heir_id):
    '''
    Passes the ruler's part in the building to its heir.
    '''
    institution = world.institution

    if institution is None or ruler_id not in institution.owed:
        return

    institution.owed[heir_id] = institution.owed.get(heir_id, 0) + institution.owed.pop(ruler_id)
    institution.gains[heir_id] = institution.gains.get(heir_id, 0.0) + institution.gains.pop(ruler_id, 0.0)


def settle(world):
    '''
    Once a second: the part of a founder who no longer rules goes to the
    others still ruling, by what they gain; then, with all the wood
    brought, the institution is built.
    '''
    institution = world.institution

    if institution is None or institution.built:
        return

    ruling = {id for id in institution.owed if world.territories.of(id) is not None}
    gone = [id for id in institution.owed if id not in ruling]

    for id in gone:
        units = institution.owed.pop(id)
        institution.gains.pop(id, None)

        for other, part in split(units, {other: institution.gains.get(other, 0.0) for other in ruling}).items():
            institution.owed[other] += part

    if institution.wood >= INSTITUTION_COST:
        build(world)


def build(world):
    '''
    Raises the building on a site near its pile.
    '''
    institution = world.institution
    site = find_site(world, institution.pile)

    if site is None:
        return False

    institution.site = site
    world.territories.raise_institution(site)
    world.record(Kind.INSTITUTION_BUILT, founders=institution.founders)

    return True


def find_site(world, near):
    '''
    The nearest place to build it, or None.
    '''
    if near is None:
        return None

    nx, ny = near
    sites = sorted(
        ((x, y) for y in range(world.height) for x in range(world.width)),
        key=lambda tile: (abs(tile[0] + 1 - nx) + abs(tile[1] + 1 - ny), tile),
    )

    for site in sites:
        tiles = footprint(site, INSTITUTION_TILES) | {(site[0] + INSTITUTION_DOOR[0], site[1] + INSTITUTION_DOOR[1])}

        if all(free(world, tile) for tile in tiles):
            return site

    return None
