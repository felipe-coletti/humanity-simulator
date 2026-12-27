'''
How a human looks: a skin tone and a hair tone, each one of TONES, from
the lightest (0) to the darkest. The first humans draw theirs; a child
draws each between its parents'. The draws are their own, from the
world's seed and the human's number, so looks never change a story.
'''

import random


TONES = 6


def give_looks(world, human, parents=()):
    rng = random.Random(f'looks {world.seed} {human.id}')

    for trait in ('skin', 'hair'):
        tones = [getattr(parent, trait) for parent in parents if getattr(parent, trait) is not None]
        low, high = (min(tones), max(tones)) if tones else (0, TONES - 1)
        setattr(human, trait, rng.randint(low, high))
