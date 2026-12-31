'''
How a human looks: a skin tone and a hair tone, each one of TONES, from
the lightest (0) to the darkest, and the hand it holds a spear in. The
first humans draw theirs, left-handed with a chance of LEFT_HANDED; a
child draws each between its parents': their hand if they share it,
either if not. The draws are their own, from the
world's seed and the human's number, so looks never change a story.
'''

import random


TONES = 6

# Chance of a first human being left-handed, and of a child whose
# parents differ in it.
LEFT_HANDED = 0.5


def give_looks(world, human, parents=()):
    '''
    Draws its skin and hair tones, between its parents', from its own seed.
    '''
    rng = random.Random(f'looks {world.seed} {human.id}')

    for trait in ('skin', 'hair'):
        tones = [getattr(parent, trait) for parent in parents if getattr(parent, trait) is not None]
        low, high = (min(tones), max(tones)) if tones else (0, TONES - 1)
        setattr(human, trait, rng.randint(low, high))

    hands = {parent.left_handed for parent in parents}
    human.left_handed = hands.pop() if len(hands) == 1 else rng.random() < LEFT_HANDED
