'''
Credit, enforced by force. Each store keeps accounts: what it owes a
human (credit, from paying more than the price) or what a human owes
it (debt). A store sells on credit only to whom its ruler, or one of
its guards, would beat; a guard, only if the ruler would beat them. A
debt not paid in time is collected: the ruler takes what the debtor
carries and the rest is paid in work.

At the first default, a debt fallen due that its ruler can no longer
collect, the economic institution takes over credit: each human has a
single account, valid at every store, and no one owes more than they
could pay working until the debt falls due. The store that sold on
credit still collects.
'''

from simulation.humanity.economy.prices import regulated, value
from simulation.world.events import Kind


# Seconds a debtor has to pay before the ruler collects.
DEBT_TERM = 180

# Units a worker gathers for its ruler per second, as measured over
# several worlds (about 8.5 a minute).
WORK_RATE = 8 / 60


def beats(stronger, weaker, armed=None):
    '''
    Whether the first wins a fight against the second more often than not.
    '''
    mine, theirs = stronger.fighting_strength(), weaker.fighting_strength(armed)

    return mine / (mine + theirs) > 0.5


def enforceable(world, territory, human):
    '''
    Whether the ruler of the territory could make the human pay.
    '''
    # Imported here: conflict and credit both depend on humans only.
    from simulation.humanity.territory.conflict import guards_of

    ruler = next((h for h in world.humans if h.id == territory.owner), None)

    if ruler is None or not ruler.alive:
        return False

    if human.employer == ruler.id and human.armed:
        return beats(ruler, human)

    return any(beats(enforcer, human) for enforcer in [ruler] + guards_of(world, ruler))


def _books(world, territory):
    '''
    The accounts and due times in use: the store's own, or the
    institution's, valid at every store.
    '''
    if world.financial is not None:
        return world.accounts, world.due

    return territory.ledger, territory.due


def balance(world, territory, human):
    '''
    What the human has with the store: owed when below zero.
    '''
    return _books(world, territory)[0].get(human.id, 0.0)


def creditor(world, territory, human):
    '''
    The territory a human's debt is owed to, or None.
    '''
    if balance(world, territory, human) >= 0:
        return None

    if world.financial is None:
        return territory

    return world.territories.get(world.creditors.get(human.id))


def limit(world, territory):
    '''
    Under the institution, the most one may owe a store: what a worker
    would pay gathering its resource until the debt falls due.
    '''
    if world.financial is None:
        return float('inf')

    return WORK_RATE * DEBT_TERM * max(value(world, item) for item in territory.items)


def may_owe(world, territory, human, owing=0.0):
    '''
    Credit goes to those without debt and without land of their own,
    whom the ruler can make pay, within the limit; and to an allied
    ruler, whom force does not make pay.
    '''
    from simulation.humanity.territory.alliance import allied

    if human.child or balance(world, territory, human) < 0:
        return False

    if owing - max(0.0, balance(world, territory, human)) > limit(world, territory):
        return False

    if allied(world, _owner(world, territory), human):
        return True

    return world.territories.of(human.id) is None and enforceable(world, territory, human)


def _owner(world, territory):
    return next((h for h in world.humans if h.id == territory.owner), None)


def ally_of(world, territory, human):
    '''
    Whether the human is an ally of the territory's ruler: its debts are
    not collected by force and are no default.
    '''
    from simulation.humanity.territory.alliance import allied

    return allied(world, _owner(world, territory), human)


def settle(world, territory, human, amount):
    '''
    Adds the amount to the human's balance. A new debt is owed to the
    territory and due DEBT_TERM seconds later; a paid debt frees a
    debtor who was working it off.
    '''
    accounts, due = _books(world, territory)
    owed_to = creditor(world, territory, human)
    total = accounts.get(human.id, 0.0) + amount

    if abs(total) < 1e-9:
        accounts.pop(human.id, None)
    else:
        accounts[human.id] = total

    if total < 0:
        if owed_to is None:
            due[human.id] = world.time + DEBT_TERM
            world.creditors[human.id] = territory.id

        return

    due.pop(human.id, None)
    world.creditors.pop(human.id, None)

    if owed_to is not None and human.bound and human.employer == owed_to.owner:
        human.employer = None
        human.bound = False


def postpone(world, territory, human):
    '''
    Gives the human another term to pay.
    '''
    _books(world, territory)[1][human.id] = world.time + DEBT_TERM


def overdue(world, territory):
    '''
    Living debtors of the territory whose debt has fallen due.
    '''
    due = _books(world, territory)[1]

    return [
        human
        for human in world.humans
        if human.alive
        and creditor(world, territory, human) is territory
        and due.get(human.id, float('inf')) <= world.time
    ]


def accounts_at(world, territory):
    '''
    The accounts a store shows: its own, or under the institution the
    debts owed to it.
    '''
    if world.financial is None:
        return sorted(territory.ledger.items())

    return sorted(
        (id, owed) for id, owed in world.accounts.items() if owed < 0 and world.creditors.get(id) == territory.id
    )


def debtors(world):
    '''
    The number of humans who owe.
    '''
    if world.financial is not None:
        return sum(1 for owed in world.accounts.values() if owed < 0)

    return sum(1 for territory in world.territories for owed in territory.ledger.values() if owed < 0)


def watch_defaults(world):
    '''
    Counts debts fallen due that their ruler can no longer collect. The
    first one, once the institution exists, makes it take over credit.
    '''
    for territory in world.territories:
        for human in overdue(world, territory):
            if (
                human.id not in world.defaulted
                and not ally_of(world, territory, human)
                and not enforceable(world, territory, human)
            ):
                world.defaulted.add(human.id)
                world.record(Kind.DEFAULT, territory=territory.id, debtor=human.id)

                if regulated(world) and world.financial is None:
                    take_over(world)

    # A debtor who pays may default again on a later debt.
    world.defaulted &= {
        id for territory in world.territories for id, owed in _books(world, territory)[0].items() if owed < 0
    }


def take_over(world):
    '''
    The institution merges every store's accounts into one per human.
    '''
    world.financial = world.time
    world.record(Kind.FINANCIAL)

    for territory in world.territories:
        for id, owed in territory.ledger.items():
            world.accounts[id] = world.accounts.get(id, 0.0) + owed

            if owed < 0:
                world.creditors.setdefault(id, territory.id)
                world.due[id] = min(world.due.get(id, float('inf')), territory.due.get(id, world.time))

        territory.ledger.clear()
        territory.due.clear()

    for id in [id for id, owed in world.accounts.items() if owed >= 0]:
        world.due.pop(id, None)
        world.creditors.pop(id, None)


def close(world, territory):
    '''
    Debts owed to a territory end with it.
    '''
    for id in [id for id, owed_to in world.creditors.items() if owed_to == territory.id]:
        world.creditors.pop(id)

        if world.accounts.get(id, 0.0) < 0:
            world.accounts.pop(id)
            world.due.pop(id, None)


def forget(world, human):
    '''
    A debt dies with its debtor, and so does a credit.
    '''
    for territory in world.territories:
        territory.ledger.pop(human.id, None)
        territory.due.pop(human.id, None)

    world.accounts.pop(human.id, None)
    world.due.pop(human.id, None)
    world.creditors.pop(human.id, None)
