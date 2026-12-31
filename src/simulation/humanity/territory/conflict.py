'''
Conflict over territory. Hand-to-hand, strength is individual: fighters
face each other one on one, each duel won with one's share of the two
strengths, until one side has no one left. The loser of each duel dies.

Anyone near a fight may take a side, the one that gives them the most
they can expect to gain: what the winner would give them, if they win
and live, against the risk of dying. The rules of society do not stop
any of it, only the balance of power does.
'''

from simulation.humanity.territory.alliance import allied
from simulation.world.events import Kind


# Tiles from the ruler within which humans may take a side.
ALLY_REACH = 5

# What dying costs, in the same unit as a place to work: 1.
DEATH_COST = 1

# What a ruler's land is worth to its heir, in the same unit.
HEIR_STAKE = 3


def odds(side, other, member=-1):
    '''
    For two lists of strengths, in fighting order: the chance that the
    side wins with the member at that index alive, and the chance that
    the member dies. With no member, the first is the chance to win.
    '''
    memo = {}

    def go(i, j):
        if j == len(other):
            return 1.0, 0.0

        if i == len(side):
            return 0.0, 0.0

        if (i, j) not in memo:
            p = side[i] / (side[i] + other[j])
            won, lost = go(i, j + 1), go(i + 1, j)
            fell = i == member
            memo[i, j] = (
                p * won[0] + (1 - p) * (0.0 if fell else lost[0]),
                p * won[1] + (1 - p) * (1.0 if fell else lost[1]),
            )

        return memo[i, j]

    return go(0, 0)


def guards_of(world, leader):
    '''
    The armed workers of a ruler.
    '''
    return [human for human in world.humans if human.alive and human.employer == leader.id and human.armed]


def keeps(leader, guards):
    '''
    A leader keeps armed guards only while it would beat all of them
    together.
    '''
    if not guards:
        return True

    chance, _ = odds([leader.fighting_strength()], [guard.fighting_strength(armed=True) for guard in guards])

    return chance > 0.5


def order(side):
    '''
    Allies fight first; the leader last.
    '''
    return side[1:] + side[:1]


def stake(world, human, leader, ruler, side):
    '''
    What winning on the leader's side is worth to the human, in places
    to work. Workers keep theirs whoever wins; a ruler's guard keeps
    theirs only by defending, and loses it by standing aside.
    '''
    # An ally defends the land its heir will have; other rulers stay
    # out.
    if world.territories.of(human.id) is not None:
        return HEIR_STAKE if leader is ruler and allied(world, human, ruler) else 0

    # The heir defends the land it will inherit.
    if leader is ruler and human.id == ruler.heir:
        return HEIR_STAKE

    if human.employer is not None:
        if human.employer != ruler.id or not human.armed:
            return 0

        if leader is ruler:
            return 1

    if not human.armed:
        return 1

    allies = [ally for ally in side[1:] if ally.armed]

    return 1 if keeps(leader, allies + [human]) else 0


def take_sides(world, challenger, ruler):
    '''
    Who fights with the challenger and who with the ruler.
    '''
    attack, defense = [challenger], [ruler]
    rx, ry = ruler.tile

    def distance(human):
        return max(abs(human.tile[0] - rx), abs(human.tile[1] - ry))

    near = sorted(
        (
            human
            for human in world.humans
            if human.alive
            and human is not challenger
            and human is not ruler
            and not human.child
            and not human.pregnant
            and distance(human) <= ALLY_REACH
        ),
        key=distance,
    )

    for human in near:
        best, chosen = 0.0, None

        for leader, own, enemy in ((challenger, attack, defense), (ruler, defense, attack)):
            value = stake(world, human, leader, ruler, own)

            if not value:
                continue

            fighters = own[1:] + [human] + own[:1]
            alive, dies = odds(
                [fighter.fighting_strength() for fighter in fighters],
                [fighter.fighting_strength() for fighter in order(enemy)],
                member=len(own) - 1,
            )
            gain = alive * value - dies * DEATH_COST

            if gain > best:
                best, chosen = gain, own

        if chosen is not None:
            chosen.append(human)

    return attack, defense


def fight(world, challenger, ruler):
    '''
    The challenger against the ruler, with whoever takes a side. A
    winning challenger takes the whole territory, store and workers
    included. Guards who stood aside are sent away; surviving allies
    serve the winner, if it keeps them. Returns the winner.
    '''
    territory = world.territories.of(ruler.id)
    attack, defense = take_sides(world, challenger, ruler)
    deserters = [guard for guard in guards_of(world, ruler) if guard not in attack and guard not in defense]
    world.record(Kind.CONFLICT, challenger=challenger.id, ruler=ruler.id)

    a, d = order(attack), order(defense)
    i = j = 0

    while i < len(a) and j < len(d):
        mine, theirs = a[i].fighting_strength(), d[j].fighting_strength()

        if world.rng.random() < mine / (mine + theirs):
            d[j].die()
            j += 1
        else:
            a[i].die()
            i += 1

    winner, allies = (challenger, attack[1:]) if j == len(d) else (ruler, defense[1:])

    for guard in deserters:
        guard.employer = None
        guard.aspiring = True

    if winner is challenger and territory is not None and world.territories.of(challenger.id) is None:
        world.territories.transfer(territory, challenger.id)
        world.record(Kind.OWNER_CHANGED, territory=territory.id, before=ruler.id, after=challenger.id)

        for human in world.humans:
            if human.employer == ruler.id and not human.armed:
                human.employer = challenger.id

    for ally in allies:
        if not ally.alive or ally.employer == winner.id:
            continue

        kept = world.territories.of(winner.id) is not None and (
            not ally.armed or keeps(winner, guards_of(world, winner) + [ally])
        )
        ally.employer = winner.id if kept else None

        if not kept and ally.armed:
            ally.aspiring = True

    return winner
