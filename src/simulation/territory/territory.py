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

    def claim(self, owner, item, center, size=CLAIM_SIZE):
        '''
        Claims a square around the center, minus tiles that already
        belong to someone. Returns the territory, or None if the center
        itself is taken.
        '''
        if center in self._by_tile:
            return None

        cx, cy = center
        low = size // 2
        tiles = {
            (x, y)
            for x in range(max(0, cx - low), min(self.width, cx - low + size))
            for y in range(max(0, cy - low), min(self.height, cy - low + size))
            if (x, y) not in self._by_tile
        }

        territory = Territory(self._next_id, owner, item, center, tiles)
        self._next_id += 1
        self._territories.append(territory)

        for tile in tiles:
            self._by_tile[tile] = territory

        return territory

    def release(self, territory):
        '''
        The territory stops existing: its tiles are free again.
        '''
        self._territories.remove(territory)

        for tile in territory.tiles:
            del self._by_tile[tile]

    def transfer(self, territory, new_owner):
        territory.owner = new_owner
