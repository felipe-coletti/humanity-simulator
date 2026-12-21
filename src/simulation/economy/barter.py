'''
Barter: goods for goods, with no change given back.
'''

from simulation.economy.items import Item
from simulation.economy.prices import value


def tradable(world, item):
    '''
    Spears are never traded. Once the bread monopoly begins, neither is
    wheat: only bread, so nobody else can plant.
    '''
    if item is Item.SPEAR:
        return False

    return not (item is Item.WHEAT and world.bread_monopoly is not None)


def choose_payment(world, inventory, price, exclude=()):
    '''
    The goods from the inventory that pay at least the price with the
    least overpayment, then with the fewest units. Only tradable goods
    are offered. Returns {item: units}, or None if the inventory cannot
    pay.
    '''
    offer = [
        (item, count, value(world, item))
        for item, count in inventory.items()
        if tradable(world, item) and item not in exclude
    ]
    best = None

    def search(index, chosen, total, units):
        nonlocal best

        if total >= price:
            key = (total, units)

            if best is None or key < best[0]:
                best = (key, {item: n for item, n in chosen.items() if n})

            return

        if index == len(offer):
            return

        item, count, unit_value = offer[index]

        for n in range(count + 1):
            chosen[item] = n
            search(index + 1, chosen, total + n * unit_value, units + n)

            # More of this item only overpays more.
            if total + n * unit_value >= price:
                break

        del chosen[item]

    search(0, {}, 0, 0)

    return best[1] if best else None


def trade(world, buyer, store, item, exclude=()):
    '''
    The buyer takes one unit of the item from the store and pays its
    price from its own inventory, never with the item itself nor with
    anything in exclude. Returns False, and changes nothing, if the
    store has none or the buyer cannot pay.
    '''
    if not store.has(item) or not tradable(world, item):
        return False

    payment = choose_payment(world, buyer, value(world, item), exclude=(item, *exclude))

    if payment is None:
        return False

    for good, units in payment.items():
        buyer.remove(good, units)
        store.add(good, units)

    store.remove(item)
    buyer.add(item, 1)
    world.trades += 1

    return True
