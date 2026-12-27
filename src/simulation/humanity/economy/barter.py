'''
Barter: goods for goods. Without an account at the store no change is
given back; with one, overpaying leaves credit and, for whom the store
trusts by force, underpaying leaves debt (see credit).
'''

from simulation.christmas import bread_monopoly
from simulation.humanity.economy.items import Item
from simulation.world.events import Kind
from simulation.humanity.economy.prices import force_value, scarcity_value, value


def tradable(world, item, free=False):
    '''
    Spears are never traded. Once the bread monopoly begins, rulers and
    their workers stop trading wheat: stores sell only bread, so nobody
    else can plant. The monopoly is the rulers' decision, not a law of
    the world: a free human, with no territory and no employer, still
    pays with wheat to survive.
    '''
    if item is Item.SPEAR:
        return False

    if item is Item.WHEAT and bread_monopoly(world):
        return free

    return True


def choose_payment(world, inventory, price, exclude=(), free=False):
    '''
    The goods from the inventory that pay at least the price with the
    least overpayment, then with the fewest units. Only tradable goods
    are offered. Returns {item: units}, or None if the inventory cannot
    pay.
    '''
    offer = [
        (item, count, value(world, item))
        for item, count in inventory.items()
        if tradable(world, item, free) and item not in exclude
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


def trade(world, buyer, store, item, exclude=(), free=False, account=None, ruler=False):
    '''
    The buyer takes one unit of the item from the store and pays its
    price from its own inventory, never with the item itself nor with
    anything in exclude; free says whether the buyer is a free human,
    ruler whether it is a ruler, the only buyer a store sells a spear
    to.
    With an account, (territory, human), credit at the store pays
    first, overpaying adds to it and, if the buyer cannot pay and may
    owe, it pays what it has and owes the rest. Returns False, and
    changes nothing, if the store has none or the buyer cannot pay.
    '''
    from simulation.humanity.economy.credit import balance, may_owe, settle

    if not store.has(item) or not (tradable(world, item) or (ruler and item is Item.SPEAR)):
        return False

    price = value(world, item)
    exclude = (item, *exclude)
    credit = max(0.0, balance(world, *account)) if account else 0.0
    payment = choose_payment(world, buyer, max(0.0, price - credit), exclude=exclude, free=free)

    if payment is None:
        if account is None:
            return False

        payment = {
            good: units for good, units in buyer.items()
            if tradable(world, good, free) and good not in exclude
        }
        owing = price - sum(value(world, good) * units for good, units in payment.items())

        if not may_owe(world, *account, owing=owing):
            return False

        world.record(Kind.CREDIT_SALE, territory=account[0].id, human=account[1].id, item=item, owing=owing)

    for good, units in payment.items():
        buyer.remove(good, units)
        store.add(good, units)

    store.remove(item)
    buyer.add(item, 1)
    seller = account[0].owner if account else None
    buyer_id = account[1].id if account else None
    between_rulers = account is not None and buyer_id != seller and world.territories.of(buyer_id) is not None
    world.record(Kind.TRADE, item=item, buyer=buyer_id, seller=seller, between_rulers=between_rulers)

    # Prices imposed by force fall on the rulers themselves: what the
    # buyer paid beyond the item's worth by scarcity is its loss (gain,
    # if negative).
    if between_rulers and world.institution is None:
        loss = force_value(world, item) - scarcity_value(world, item)
        world.ruler_losses[buyer_id] = world.ruler_losses.get(buyer_id, 0.0) + loss

    if account:
        paid = sum(value(world, good) * units for good, units in payment.items())
        settle(world, *account, paid - price)

    return True
