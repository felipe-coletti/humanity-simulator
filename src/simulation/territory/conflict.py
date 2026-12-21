'''
Conflict over territory: an armed human without land against a ruler.
Force decides, with chance; the loser dies. The rules of society do not
stop it, only the balance of power does.
'''


def strength(world, human):
    '''
    The fighter's spear, plus every armed worker who serves them.
    '''
    supporters = sum(
        1 for other in world.humans
        if other.alive and other.employer == human.id and other.armed
    )

    return int(human.armed) + supporters


def fight(world, challenger, ruler):
    '''
    Each side wins with its share of the total strength. A winning
    challenger takes the whole territory: store and workers included.
    Returns the winner.
    '''
    territory = world.territories.of(ruler.id)
    attack, defense = strength(world, challenger), strength(world, ruler)
    world.conflicts += 1

    if world.rng.random() >= attack / (attack + defense):
        challenger.die()
        return ruler

    ruler.die()

    if territory is not None and world.territories.of(challenger.id) is None:
        world.territories.transfer(territory, challenger.id)
        world.owners_changed += 1

        for human in world.humans:
            if human.employer == ruler.id:
                human.employer = challenger.id

    return challenger
