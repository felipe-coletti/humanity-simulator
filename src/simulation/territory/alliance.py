'''
Two rulers with the same heir are allies: the heir will have both lands,
so the fall of either is a loss to the other. The alliance lasts while
the heir lives.
'''


def allied(world, a, b):
    if a is None or b is None or a is b or not a.alive or not b.alive:
        return False

    if a.heir is None or a.heir != b.heir:
        return False

    if world.territories.of(a.id) is None or world.territories.of(b.id) is None:
        return False

    heir = next((h for h in world.humans if h.id == a.heir), None)

    return heir is not None and heir.alive
