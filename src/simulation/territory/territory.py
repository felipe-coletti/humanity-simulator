from dataclasses import dataclass, field

from simulation.economy.inventory import UNLIMITED, Inventory
from simulation.economy.items import Item


# Side of the square claimed around a source, in tiles.
CLAIM_SIZE = 10


@dataclass
class Territory:
    id: int

    # Id of the human who rules it.
    owner: int

    # The resource it was claimed for.
    item: Item

    # Tile it was claimed around. The store stands there.
    center: tuple

    tiles: set = field(default_factory=set)

    # Goods of the ruler that others can buy, and what they paid. It
    # has no limit: wealth piles up.
    store: Inventory = field(default_factory=lambda: Inventory(UNLIMITED))


class Territories:
    '''
    Every territory in the world. A tile belongs to at most one.
    '''

    def __init__(self, width, height):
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
        return next((t for t in self._territories if t.id == id), None)

    def at(self, x, y):
        return self._by_tile.get((x, y))

    def of(self, owner):
        return next((t for t in self._territories if t.owner == owner), None)

    def ruled(self, item):
        '''
        Number of territories claimed for the item.
        '''
        return sum(t.item is item for t in self._territories)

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
            tile not in self._by_tile or self._by_tile[tile].owner == owner
            for tile in self._square(center, size)
        )

    def _free_square(self, center, size):
        return {tile for tile in self._square(center, size) if tile not in self._by_tile}

    def _take(self, territory, tiles):
        territory.tiles |= tiles

        for tile in tiles:
            self._by_tile[tile] = territory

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

    def release(self, territory):
        '''
        The territory stops existing: its tiles are free again.
        '''
        self._territories.remove(territory)

        for tile in territory.tiles:
            del self._by_tile[tile]

    def transfer(self, territory, new_owner):
        territory.owner = new_owner
