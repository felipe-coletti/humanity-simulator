from collections import Counter


# Units a human can carry, whatever the item.
CARRY_CAPACITY = 10

# An inventory without limit, such as a territory's store.
UNLIMITED = float('inf')


class Inventory:
    '''
    Items carried or kept, up to a capacity.
    '''

    def __init__(self, capacity=CARRY_CAPACITY):
        self.capacity = capacity
        self._items = Counter()

    @property
    def total(self):
        '''
        Units held, of every item.
        '''
        return sum(self._items.values())

    @property
    def space(self):
        '''
        Units that still fit.
        '''
        return self.capacity - self.total

    def count(self, item):
        '''
        Units of the item held.
        '''
        return self._items[item]

    def has(self, item, amount=1):
        '''
        Whether at least that many units of the item are held.
        '''
        return self._items[item] >= amount

    def add(self, item, amount):
        '''
        Adds as much as fits and returns how much was added.
        '''
        added = max(0, min(amount, self.space))

        if added:
            self._items[item] += added

        return added

    def remove(self, item, amount=1):
        '''
        Removes the amount only if all of it is there.
        '''
        if not self.has(item, amount):
            return False

        self._items[item] -= amount

        if not self._items[item]:
            del self._items[item]

        return True

    def items(self):
        '''
        The items held and their units, in a fixed order.
        '''
        return sorted(self._items.items(), key=lambda entry: entry[0].value)

    def __eq__(self, other):
        return isinstance(other, Inventory) and (self.capacity, self._items) == (other.capacity, other._items)

    def __repr__(self):
        contents = ', '.join(f'{item.value} {count}' for item, count in self.items())

        return f'Inventory({contents})'
