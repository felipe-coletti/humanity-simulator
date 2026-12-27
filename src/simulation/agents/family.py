'''
Births, childhood and heirs. A well-fed adult female near a well-fed
adult male becomes pregnant; the child is born some minutes later and
follows whoever raises it, eating from what they carry, until it grows
up into their position. Strength and ambition come from the parents,
with some chance.

A ruler's heir is its eldest living son or, with no son, its eldest
living daughter, who loses the place when a son is born. The heir and
its mother are brought to the ruler's land: the mother works for the
ruler and raises the child there. Grown, the heir is armed as a guard.
When the ruler dies, the heir takes the territory only if it is an
adult and armed: land still depends on force.

None of this is a bond: a pregnant female cannot fight, so a son
defends better; an heir is the one ally whose interest is the ruler's
land.
'''

from simulation.christmas import holds
from simulation.agents.appearance import give_looks
from simulation.humanity.economy.barter import choose_payment
from simulation.humanity.economy.credit import DEBT_TERM, WORK_RATE
from simulation.humanity.economy.prices import value
from simulation.humanity.territory.alliance import allied
from simulation.humanity.territory.conflict import guards_of, odds, order
from simulation.world.events import Kind
from simulation.agents.human import Human
from simulation.agents.common import FOODS, FULL, Sex, STRENGTH_RANGE

# Seconds a pregnancy lasts, a childhood lasts, and a mother waits
# before she can become pregnant again.
PREGNANCY = 120
CHILDHOOD = 300
BIRTH_GAP = 300

# Satiety and hydration both parents need, and tiles between them.
WELL_FED = 70
MATE_REACH = 2

# Chance per second that a well-fed pair near each other conceives.
CONCEPTION_RATE = 0.02

# Seconds after a child grows up before the chance of conception is
# drawn between it and its parents or whoever raised it. Nobody keeps
# away from anyone: only the draw waits.
KIN_WAIT = 100

# Chance a child of kin is born weaker, with strength and ambition
# halved.
WEAKER_CHANCE = 0.25
WEAKER_FACTOR = 0.5

# Of a ruler's refusals of kin, the share of anyone else's.
COMMON_REFUSAL = 0.5

# Ambition from which a female's mate is drawn by strength times
# ambition; below it, she mates with the first male nearby.
AMBITIOUS_CHOICE = 0.5

# A ruler takes another lover only with more than this chance of
# beating its first, armed.
RISK = 0.5

# How far a child's strength and ambition may stray from its parents'.
TRAIT_SPREAD = 0.1


def _get(world, id):
    return next((human for human in world.humans if human.id == id), None) if id is not None else None


def _near(a, b, reach):
    return abs(a.tile[0] - b.tile[0]) <= reach and abs(a.tile[1] - b.tile[1]) <= reach


def _fed(human):
    return human.satiety >= WELL_FED and human.hydration >= WELL_FED


def update(world, dt):
    _grow(world)
    _give_birth(world)
    _mate(world, dt)
    appoint_heirs(world)


def _mate(world, dt):
    adults = [human for human in world.humans if human.alive and not human.child and _fed(human)]
    males = [human for human in adults if human.sex is Sex.MALE]

    for female in adults:
        if female.sex is not Sex.FEMALE or female.pregnant or world.time < female.fertile_at:
            continue

        nearby = [
            male for male in males
            if _near(male, female, MATE_REACH) and not _waiting(world, male, female) and _thinkable(world, female, male)
        ]

        if nearby and world.rng.random() < CONCEPTION_RATE * dt:
            father = _choose_father(world, nearby, female)

            if _refuses(world, female, father) or _strained(world, female, father):
                continue

            if _fears(world, female, father) or _fears(world, father, female):
                continue

            female.pregnant_by = father.id
            female.due_at = world.time + PREGNANCY
            world.record(Kind.PREGNANCY, mother=female.id, father=father.id)


def kin(a, b):
    '''
    One is the other's mother or father, or they share a mother or a
    father.
    '''
    parent = any(younger.mother == older.id or younger.father == older.id for younger, older in ((a, b), (b, a)))
    sibling = any(x is not None and x == y for x, y in ((a.mother, b.mother), (a.father, b.father)))

    return parent or sibling


def raised(a, b):
    return a.raiser == b.id or b.raiser == a.id


def _waiting(world, a, b):
    '''
    Kin, and whoever raised a child and that child, are not drawn for
    conception until KIN_WAIT seconds after the younger grew up.
    '''
    if not kin(a, b) and not raised(a, b):
        return False

    younger = a if a.born_at > b.born_at else b

    return younger.grew_at is None or world.time < younger.grew_at + KIN_WAIT


def _refuses(world, female, male):
    '''
    Kin may refuse each other: a ruler with no heir always does, a ruler
    with one as often as such a child is born weaker, anyone else half
    as often.
    '''
    if not kin(female, male):
        return False

    rulers = [h for h in (female, male) if world.territories.of(h.id) is not None]

    if any(_get(world, ruler.heir) is None or not _get(world, ruler.heir).alive for ruler in rulers):
        return True

    chance = WEAKER_CHANCE if rulers else WEAKER_CHANCE * COMMON_REFUSAL

    return world.rng.random() < chance


def _strained(world, female, male):
    '''
    Each may refuse a child for how hard it is to get by: with a chance
    equal to its hardship. Nothing is drawn for one without hardship, so
    those who do not struggle conceive as before.
    '''
    for parent in (female, male):
        if parent.hardship > 0 and world.rng.random() < parent.hardship:
            return True

    return False


def _ancestors(world, human):
    '''
    Its parents, their parents and so on, by id.
    '''
    found = set()
    queue = [human]

    while queue:
        current = queue.pop()

        for id in (current.mother, current.father):
            if id is not None and id not in found:
                found.add(id)
                parent = _get(world, id)

                if parent is not None:
                    queue.append(parent)

    return found


def _parents(human):
    return {id for id in (human.mother, human.father) if id is not None}


def _aunts_and_uncles(world, human):
    '''
    Siblings and half siblings of its parents, by id.
    '''
    found = set()

    for id in _parents(human):
        parent = _get(world, id)

        if parent is None or not _parents(parent):
            continue

        found |= {
            other.id for other in world.humans
            if other.id != parent.id and _parents(other) & _parents(parent)
        }

    return found


def close_kin(world, a, b):
    '''
    One descends from the other at any depth, they are siblings or half
    siblings, one is the other's aunt or uncle, or one raised the other.
    '''
    if raised(a, b):
        return True

    if a.id in _ancestors(world, b) or b.id in _ancestors(world, a):
        return True

    if _parents(a) & _parents(b):
        return True

    return a.id in _aunts_and_uncles(world, b) or b.id in _aunts_and_uncles(world, a)


def _thinkable(world, female, male):
    '''
    On Christmas a pair is not so much as drawn for conception when they
    are close kin, or when either keeps to a living lover who is not the
    other. Any other day, every pair is.
    '''
    if holds(world, 'no incest') and close_kin(world, female, male):
        return False

    if holds(world, 'one lover') and (_taken(world, female, male) or _taken(world, male, female)):
        return False

    return True


def _taken(world, human, partner):
    lover = first_lover(world, human)

    return lover is not None and lover is not partner


def first_lover(world, human):
    '''
    The other parent of its eldest child, a child on the way last; when
    that one is dead, the other parent of the next, and so on. None with
    no one left alive.
    '''
    children = sorted(
        (child for child in world.humans if human.id in (child.mother, child.father)),
        key=lambda child: child.born_at,
    )
    others = [child.father if child.mother == human.id else child.mother for child in children]

    # A child on the way counts after those born, for both parents.
    if human.pregnant_by is not None:
        others.append(human.pregnant_by)

    others += [mother.id for mother in world.humans if mother.pregnant_by == human.id]

    for id in others:
        other = _get(world, id)

        if other is not None and other.alive:
            return other

    return None


def _fears(world, ruler, partner):
    '''
    A ruler takes someone other than its first lover, while that lover
    lives, only if it would beat the lover armed, with its guards
    beside it. A female ruler counts herself pregnant, at half strength:
    the lover could turn on her before the other's child is born. Her
    first lover's own child she has without fear: he would wait for the
    birth.
    '''
    if world.territories.of(ruler.id) is None:
        return False

    lover = first_lover(world, ruler)

    if lover is None or lover is partner:
        return False

    guards = [guard for guard in guards_of(world, ruler) if guard is not lover]
    strength = ruler.fighting_strength() / (2 if ruler.sex is Sex.FEMALE and not ruler.pregnant else 1)
    side = order([strength] + [guard.fighting_strength() for guard in guards])
    chance, _ = odds(side, [lover.fighting_strength(armed=True)])

    return chance <= RISK


def _choose_father(world, nearby, female=None):
    '''
    A female of low ambition mates with the first male nearby, in the
    order humans came into the world. Otherwise, the chance of each is
    its strength times its ambition; with no ambition among them, any of
    them.
    '''
    if female is not None and female.ambition < AMBITIOUS_CHOICE:
        return nearby[0]

    weights = [male.strength * male.ambition for male in nearby]

    if sum(weights) <= 0:
        return world.rng.choice(nearby)

    return world.rng.choices(nearby, weights)[0]


def _give_birth(world):
    rng = world.rng

    for mother in list(world.humans):
        if not mother.alive or not mother.pregnant or world.time < mother.due_at:
            continue

        father = _get(world, mother.pregnant_by)
        parents = [mother] + ([father] if father is not None else [])
        child = Human(world.next_human_id, *mother.tile)
        child.sex = rng.choice((Sex.MALE, Sex.FEMALE))
        child.strength = min(STRENGTH_RANGE[1] * 1.5, max(
            STRENGTH_RANGE[0] / 2,
            sum(p.strength for p in parents) / len(parents) + rng.gauss(0, TRAIT_SPREAD),
        ))
        child.ambition = min(1.0, max(0.0, sum(p.ambition for p in parents) / len(parents) + rng.gauss(0, TRAIT_SPREAD)))
        # A child of kin may be born weaker.
        weaker = father is not None and kin(mother, father) and rng.random() < WEAKER_CHANCE

        if weaker:
            child.strength *= WEAKER_FACTOR
            child.ambition *= WEAKER_FACTOR

        child.satiety = child.hydration = FULL / 2
        child.mother, child.father = mother.id, mother.pregnant_by
        child.born_at = world.time
        child.grows_at = world.time + CHILDHOOD
        child.raised_by = mother.id
        give_looks(world, child, parents)
        world.humans.append(child)
        world.record(Kind.BIRTH, child=child.id, mother=mother.id, father=child.father, weaker=weaker)

        mother.pregnant_by = None
        mother.due_at = None
        mother.fertile_at = world.time + BIRTH_GAP


def _grow(world):
    '''
    Grown, a child takes the position of whoever raised it.
    '''
    for child in world.humans:
        if not child.alive or not child.child or world.time < child.grows_at:
            continue

        child.grows_at = None
        child.grew_at = world.time
        child.raiser = child.raised_by
        raiser = _get(world, child.raised_by)
        child.raised_by = None

        if raiser is None or not raiser.alive:
            continue

        if world.territories.of(raiser.id) is not None:
            child.employer = raiser.id
        else:
            child.employer = raiser.employer


def heir_of(world, ruler):
    children = [
        human for human in world.humans
        if human.alive and ruler.id in (human.mother, human.father)
    ]
    sons = [child for child in children if child.sex is Sex.MALE]

    return min(sons or children, key=lambda child: child.born_at, default=None)


def appoint_heirs(world):
    for territory in world.territories:
        ruler = _get(world, territory.owner)

        if ruler is None or not ruler.alive:
            continue

        heir = heir_of(world, ruler)

        if heir is None:
            ruler.heir = None
            continue

        # Brought again whenever it is elsewhere: its mother may have
        # been expelled or changed rulers.
        ruler.heir = heir.id
        _bring(world, ruler, heir)


def _bring(world, ruler, heir):
    '''
    The heir comes to the ruler's land: a child with its mother, who
    works for the ruler and raises it there; an adult to work for the
    ruler. Either is taken from another ruler by force or paid for (see
    _acquire).
    '''
    if heir.child:
        mother = _get(world, heir.mother)

        if mother is not None and mother.alive and mother is not ruler:
            if world.territories.of(mother.id) is None and mother.employer != ruler.id and _acquire(world, ruler, mother):
                mother.employer = ruler.id
                mother.bound = False
                mother.defiant = False
                mother.rival = None
        elif mother is None or not mother.alive:
            heir.raised_by = ruler.id

        return

    if world.territories.of(heir.id) is None and heir.employer != ruler.id and _acquire(world, ruler, heir):
        heir.employer = ruler.id
        heir.bound = False
        heir.defiant = False
        heir.rival = None


def worker_price(world, territory):
    '''
    What a worker is worth to its ruler: what it would gather for the
    store in the time a debt takes to fall due.
    '''
    return WORK_RATE * DEBT_TERM * max(value(world, item) for item in territory.items)


def _acquire(world, ruler, worker):
    '''
    A ruler gets another ruler's worker by force if it would beat that
    ruler and its guards, and otherwise pays what the worker is worth
    from its store. A free worker costs nothing. Returns True if the
    worker may come.
    '''
    owner = _get(world, worker.employer)
    territory = world.territories.of(owner.id) if owner is not None and owner.alive else None

    if territory is None:
        return True

    # An ally keeps the heir they share where it is.
    if allied(world, ruler, owner):
        return False

    # On Christmas force is not so much as weighed: the worker is paid
    # for.
    if not holds(world, 'no attacks'):
        mine = [human.fighting_strength() for human in order([ruler] + guards_of(world, ruler))]
        theirs = [human.fighting_strength() for human in order([owner] + guards_of(world, owner))]

        if odds(mine, theirs)[0] > 0.5:
            world.record(Kind.WORKER_TAKEN, worker=worker.id, by=ruler.id, owner=owner.id)
            return True

    own = world.territories.of(ruler.id)
    price = worker_price(world, territory)
    payment = choose_payment(world, own.store, price) if own is not None else None

    if payment is None:
        return False

    for good, units in payment.items():
        own.store.remove(good, units)
        territory.store.add(good, units)

    world.record(Kind.WORKER_BOUGHT, worker=worker.id, by=ruler.id, owner=owner.id, price=price)

    return True


def inherit(world, territory, ruler):
    '''
    The territory passes to the dead ruler's heir only if it is an adult
    and armed, even if it already rules land of its own, inherited from
    its other parent. Returns True if it did.
    '''
    heir = _get(world, ruler.heir)

    if heir is None or not heir.alive or heir.child or not heir.armed:
        return False

    own = world.territories.of(heir.id)
    world.territories.transfer(territory, heir.id)
    heir.employer = None

    # A founder's part of the institution's wood passes with its land.
    from simulation.humanity.institutions.building import inherit_part
    inherit_part(world, ruler.id, heir.id)
    world.record(Kind.INHERITANCE, territory=territory.id, ruler=ruler.id, heir=heir.id)

    # Land inherited from both parents becomes one territory.
    if own is not None:
        world.territories.unify(own, territory)

        for human, owed_to in world.creditors.items():
            if owed_to == territory.id:
                world.creditors[human] = own.id

        world.record(Kind.UNIFIED, territory=own.id, joined=territory.id, ruler=heir.id)

    for human in world.humans:
        if human.employer == ruler.id and human is not heir:
            human.employer = heir.id

    return True


def feed(world, child):
    '''
    A child eats and drinks from what whoever raises it carries.
    '''
    raiser = _get(world, child.raised_by)

    if raiser is None or not raiser.alive:
        child.raised_by = None
        return

    if not _near(child, raiser, 2):
        return

    for attribute, goods in FOODS.items():
        if getattr(child, attribute) > FULL / 2:
            continue

        for good in goods:
            if raiser.inventory.remove(good):
                child._restore(good)
                break
