'''
Two rulers whose heirs are of one line are allies: the same heir, or one
heir the mother or father of the other. Whoever inherits, the line will
hold both lands, so the fall of either is a loss to the other. The
alliance lasts while both heirs live.
'''


def allied(world, a, b):
    if a is None or b is None or a is b or not a.alive or not b.alive:
        return False

    if a.heir is None or b.heir is None:
        return False

    if world.territories.of(a.id) is None or world.territories.of(b.id) is None:
        return False

    first, second = world.human(a.heir), world.human(b.heir)

    if first is None or second is None or not first.alive or not second.alive:
        return False

    return first is second or one_line(first, second) or one_line(second, first)


def one_line(parent, child):
    return parent.id in (child.mother, child.father)
