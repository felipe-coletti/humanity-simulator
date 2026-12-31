from dataclasses import dataclass, field

from simulation.humanity.economy.inventory import UNLIMITED, Inventory
from simulation.humanity.economy.items import Item


# Side of the square claimed around a source, in tiles.
CLAIM_SIZE = 10


@dataclass
class Territory:
    '''
    Land a ruler claimed, its store and what it produces.
    '''

    id: int

    # Id of the human who rules it.
    owner: int

    # The resource it was claimed for.
    item: Item

    # Tile it was claimed around. The store stands there until it is
    # built.
    center: tuple

    tiles: set = field(default_factory=set)

    # Goods of the ruler that others can buy, and what they paid. It
    # has no limit: wealth piles up.
    store: Inventory = field(default_factory=lambda: Inventory(UNLIMITED))

    # Balance of each human at the store, by id: positive is credit,
    # negative is debt. Debts fall due at the time in due. Both pass
    # with the store to a new ruler.
    ledger: dict = field(default_factory=dict)
    due: dict = field(default_factory=dict)

    # Resources of land joined to it by inheritance, besides its own.
    more_items: tuple = ()

    # Other resources with a source inside it (see refresh_found).
    found: tuple = ()

    # Wood brought for the store's building, and the top-left tile of
    # the building once built (see buildings).
    wood: int = 0
    site: tuple = None

    @property
    def door(self):
        '''
        Where the store is used: the flag at the center, or the door of
        its building.
        '''
        if self.site is None:
            return self.center

        return self.site[0], self.site[1] + 2

    @property
    def claimed(self):
        '''
        The resources it was claimed for, its own and inherited: it grows
        over more of the first (see power).
        '''
        return (self.item, *self.more_items)

    @property
    def items(self):
        '''
        Everything it produces: what it was claimed for and any other
        source inside it. Its ruler rules all of it, for prices and the
        bread monopoly.
        '''
        return self.claimed + tuple(item for item in self.found if item not in self.claimed)


class Territories:
    '''
    Every territory in the world. A tile belongs to at most one.
    '''

    def __init__(self, width, height):
        # Tiles under buildings, and those of them that block the way.
        self.built = set()
        self.blocked = set()

        self.width = width
        self.height = height
        self._territories = []
        self._by_tile = {}
        self._next_id = 0

    def __iter__(self):
        return iter(self._territories)

    def __len__(self):
        return len(self._territories)

    def get(self, id):
        '''
        The territory with that id, or None.
        '''
        return next((t for t in self._territories if t.id == id), None)

    def at(self, x, y):
        '''
        The territory a tile belongs to, or None.
        '''
        return self._by_tile.get((x, y))

    def of(self, owner):
        '''
        The territory a human rules, or None.
        '''
        return next((t for t in self._territories if t.owner == owner), None)

    def ruled(self, item):
        '''
        Number of territories whose land produces the item.
        '''
        return sum(item in t.items for t in self._territories)

    def _square(self, center, size):
        cx, cy = center
        low = size // 2

        return {
            (x, y)
            for x in range(max(0, cx - low), min(self.width, cx - low + size))
            for y in range(max(0, cy - low), min(self.height, cy - low + size))
        }

    def free_for(self, owner, center, size=CLAIM_SIZE):
        '''
        Whether the square around the center holds no tile of anyone
        else. Claiming over another ruler's land would mean armed
        conflict, which does not exist yet.
        '''
        return all(
            tile not in self._by_tile or self._by_tile[tile].owner == owner for tile in self._square(center, size)
        )

    def attached_extension(self, territory, source, size=CLAIM_SIZE):
        '''
        The largest rectangle, within the square around the source, that
        holds the source, no one else's land, and touches or overlaps
        the territory. Where there is no room for a whole square, a
        ruler can still grow from their own border by what fits. Returns
        its new tiles, or None if there is no such rectangle.
        '''
        sx, sy = source
        low = size // 2
        x0, y0 = max(0, sx - low), max(0, sy - low)
        x1, y1 = min(self.width, sx - low + size), min(self.height, sy - low + size)
        owner = territory.owner

        def foreign(x, y):
            other = self._by_tile.get((x, y))
            return other is not None and other.owner != owner

        def own(x, y):
            other = self._by_tile.get((x, y))
            return other is not None and other.owner == owner

        if foreign(sx, sy) or own(sx, sy):
            return None

        # Prefix sums over the square plus a one-tile ring, so a
        # rectangle's foreign, own and neighboring own tiles are counted
        # in constant time.
        ox, oy = x0 - 1, y0 - 1
        w, h = x1 - x0 + 2, y1 - y0 + 2
        sums = {}

        for name, test in (('foreign', foreign), ('own', own)):
            table = [[0] * (w + 1) for _ in range(h + 1)]

            for j in range(h):
                for i in range(w):
                    x, y = ox + i, oy + j
                    inside = 0 <= x < self.width and 0 <= y < self.height
                    table[j + 1][i + 1] = (
                        (1 if inside and test(x, y) else 0) + table[j][i + 1] + table[j + 1][i] - table[j][i]
                    )

            sums[name] = table

        def count(name, left, top, right, bottom):
            # Tiles in [left, right) x [top, bottom), in world coordinates.
            table = sums[name]
            lt, rt = left - ox, right - ox
            tp, bt = top - oy, bottom - oy

            return table[bt][rt] - table[tp][rt] - table[bt][lt] + table[tp][lt]

        # Nothing of the territory near: no rectangle can touch it.
        if not count('own', ox, oy, ox + w, oy + h):
            return None

        best, best_area = None, 0

        for left in range(x0, sx + 1):
            for right in range(sx + 1, x1 + 1):
                for top in range(y0, sy + 1):
                    for bottom in range(sy + 1, y1 + 1):
                        if count('foreign', left, top, right, bottom):
                            continue

                        touches = (
                            count('own', left, top, right, bottom)
                            or count('own', left, top - 1, right, top)
                            or count('own', left, bottom, right, bottom + 1)
                            or count('own', left - 1, top, left, bottom)
                            or count('own', right, top, right + 1, bottom)
                        )

                        if not touches:
                            continue

                        area = (right - left) * (bottom - top) - count('own', left, top, right, bottom)

                        if area > best_area:
                            best, best_area = (left, top, right, bottom), area

        if best is None:
            return None

        left, top, right, bottom = best

        return {(x, y) for x in range(left, right) for y in range(top, bottom) if (x, y) not in self._by_tile}

    def annex(self, territory, tiles):
        '''
        Adds free tiles to a territory. Returns False, adding nothing,
        if any of them belongs to someone.
        '''
        if any(tile in self._by_tile or tile in self.built for tile in tiles):
            return False

        self._take(territory, set(tiles))

        return True

    def _free_square(self, center, size):
        return {tile for tile in self._square(center, size) if tile not in self._by_tile and tile not in self.built}

    def _take(self, territory, tiles):
        territory.tiles |= tiles

        for tile in tiles:
            self._by_tile[tile] = territory

    def restore(self, owner, item, center, tiles):
        '''
        A territory as a map keeps it, on tiles of its own.
        '''
        territory = Territory(self._next_id, owner, item, center)
        self._next_id += 1
        self._territories.append(territory)
        self._take(territory, set(tiles))

        return territory

    def claim(self, owner, item, center, size=CLAIM_SIZE):
        '''
        Claims a square around the center. Returns the territory, or
        None if any tile of the square belongs to someone else.
        '''
        if not self.free_for(owner, center, size):
            return None

        territory = Territory(self._next_id, owner, item, center)
        self._next_id += 1
        self._territories.append(territory)
        self._take(territory, self._free_square(center, size))

        return territory

    def extend(self, territory, center, size=CLAIM_SIZE):
        '''
        Adds to a territory a square around a new center, minus the
        tiles it already has. The square may overlap the territory but
        no one else's. The territory may end up in separate pieces; its
        store stays where it was. Returns the tiles added, or None if
        the square touches someone else's tiles.
        '''
        if not self.free_for(territory.owner, center, size):
            return None

        tiles = self._free_square(center, size)
        self._take(territory, tiles)

        return tiles

    def raise_building(self, territory):
        '''
        Marks the store's building as standing.
        '''
        from simulation.humanity.territory.buildings import STORE_BLOCKED, footprint

        self.built |= footprint(territory.site)
        self.blocked |= footprint(territory.site, STORE_BLOCKED)

    def raise_institution(self, site):
        '''
        The institution's tiles stand outside every territory and can no
        longer be claimed.
        '''
        from simulation.humanity.territory.buildings import INSTITUTION_BLOCKED, INSTITUTION_TILES, footprint

        self.built |= footprint(site, INSTITUTION_TILES)
        self.blocked |= footprint(site, INSTITUTION_BLOCKED)

    def pull_down(self, territory):
        '''
        A building falls with its territory, and its tiles are free.
        '''
        from simulation.humanity.territory.buildings import STORE_BLOCKED, footprint

        if territory.site is not None:
            self.built -= footprint(territory.site)
            self.blocked -= footprint(territory.site, STORE_BLOCKED)
            territory.site = None

    def release(self, territory):
        '''
        The territory stops existing: its tiles are free again.
        '''
        self.pull_down(territory)
        self._territories.remove(territory)

        for tile in territory.tiles:
            del self._by_tile[tile]

    def unify(self, keep, joined):
        '''
        Joins the second territory into the first, which keeps its
        center and store: the tiles, even apart, the resources, what the
        store holds and the accounts. Returns the first.
        '''
        self.pull_down(joined)
        self._territories.remove(joined)
        keep.tiles |= joined.tiles

        for tile in joined.tiles:
            self._by_tile[tile] = keep

        keep.more_items += tuple(item for item in joined.claimed if item not in keep.claimed)

        for item, units in joined.store.items():
            keep.store.add(item, units)

        for human, balance in joined.ledger.items():
            keep.ledger[human] = keep.ledger.get(human, 0.0) + balance

        for human, time in joined.due.items():
            keep.due[human] = min(time, keep.due.get(human, time))

        return keep

    def transfer(self, territory, new_owner):
        '''
        Gives the territory to another ruler.
        '''
        territory.owner = new_owner


# Order in which found resources are listed.
FOUND_ORDER = (Item.STONE, Item.WOOD, Item.WHEAT, Item.WATER, Item.FLOWER)
KIND_ITEMS = {}


def refresh_found(world, territory):
    '''
    Notes which resources have a source inside the territory: a stone,
    a tree, wheat, or a tile by the water.
    '''
    from simulation.world.gathering import SOURCES

    kinds = {kind: item for item, kind in SOURCES.items() if item is not Item.WATER}
    present = set()

    for x, y in territory.tiles:
        node = world.resource_at(x, y)

        if node is not None and node.kind in kinds:
            present.add(kinds[node.kind])

        if Item.WATER not in present and world.terrain_at(x, y).walkable and world.next_to_water(x, y):
            present.add(Item.WATER)

    # Flowers are worth gathering only where wheat is planted: for
    # fertilizer.
    if Item.WHEAT in territory.claimed or Item.WHEAT in present or not world.territories.ruled(Item.WHEAT):
        present.discard(Item.FLOWER)

    territory.found = tuple(item for item in FOUND_ORDER if item in present)
