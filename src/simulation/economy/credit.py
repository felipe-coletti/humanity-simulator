'''
Credit at a store, enforced by force. Each store keeps a ledger: what
it owes a human (credit, from paying more than the price) or what a
human owes it (debt). A store sells on credit only to whom its ruler,
or one of its guards, would beat; a guard, only if the ruler would beat
them. A debt not paid in time is collected: the ruler takes what the
debtor carries and the rest is paid in work.
'''

# Seconds a debtor has to pay before the ruler collects.
DEBT_TERM = 180


def beats(stronger, weaker, armed=None):
    mine, theirs = stronger.fighting_strength(), weaker.fighting_strength(armed)

    return mine / (mine + theirs) > 0.5


def enforceable(world, territory, human):
    '''
    Whether the ruler of the territory could make the human pay.
    '''
    # Imported here: conflict and credit both depend on humans only.
    from simulation.territory.conflict import guards_of

    ruler = next((h for h in world.humans if h.id == territory.owner), None)

    if ruler is None or not ruler.alive:
        return False

    if human.employer == ruler.id and human.armed:
        return beats(ruler, human)

    return any(beats(enforcer, human) for enforcer in [ruler] + guards_of(world, ruler))


def balance(territory, human):
    return territory.ledger.get(human.id, 0.0)


def may_owe(world, territory, human):
    '''
    Credit goes to those without debt here and without land of their
    own, whom the ruler can make pay.
    '''
    return (
        balance(territory, human) >= 0
        and world.territories.of(human.id) is None
        and enforceable(world, territory, human)
    )


def settle(world, territory, human, amount):
    '''
    Adds the amount to the human's balance at the store. A new debt is
    due DEBT_TERM seconds later; a paid debt frees a debtor who was
    working it off.
    '''
    owed_before = balance(territory, human) < 0
    total = balance(territory, human) + amount

    if abs(total) < 1e-9:
        territory.ledger.pop(human.id, None)
    else:
        territory.ledger[human.id] = total

    if total < 0:
        if not owed_before:
            territory.due[human.id] = world.time + DEBT_TERM

        return

    territory.due.pop(human.id, None)

    if owed_before and human.bound and human.employer == territory.owner:
        human.employer = None
        human.bound = False


def forget(world, human):
    '''
    A debt dies with its debtor, and so does a credit.
    '''
    for territory in world.territories:
        territory.ledger.pop(human.id, None)
        territory.due.pop(human.id, None)
