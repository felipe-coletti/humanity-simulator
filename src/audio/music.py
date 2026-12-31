'''
Music: a fixed track for the menus, and for each world a calm, slow
music composed from its seed, phrase after phrase. The composition has
draws of its own, from the seed, and never touches the world's.

A note is (start, length, midi, instrument), start and length in beats.
'''

import random


# The menu's track: four bars of each chord of C, A minor, F and G, 72
# beats a minute, 32 beats long, then again.
MENU_TEMPO = 72

_MENU_CHORDS = ((48, 52, 55), (45, 48, 52), (41, 45, 48), (43, 47, 50))
_MENU_MELODY = (
    (0, 2, 72),
    (2, 1, 74),
    (3, 1, 76),
    (4, 3, 79),
    (7, 1, 76),
    (8, 2, 76),
    (10, 1, 74),
    (11, 1, 72),
    (12, 4, 69),
    (16, 2, 69),
    (18, 1, 72),
    (19, 1, 74),
    (20, 3, 72),
    (23, 1, 69),
    (24, 2, 67),
    (26, 1, 69),
    (27, 1, 71),
    (28, 4, 74),
)


def menu_phrase():
    '''
    The notes of the menu track.
    '''
    notes = []

    for bar, chord in enumerate(_MENU_CHORDS):
        for half in range(4):
            start = bar * 8 + half * 2
            notes.append((start, 2, chord[0] - 12 if half % 2 == 0 else chord[2] - 12, 'bass'))

        notes.append((bar * 8, 8, chord[1] + 12, 'pad'))

    notes.extend((start, length, midi, 'lead') for start, length, midi in _MENU_MELODY)

    return 32, notes


# Pentatonic scales, in semitones above the root.
SCALES = {'major': (0, 2, 4, 7, 9), 'minor': (0, 3, 5, 7, 10)}

# Chords as scale degrees of the root, by mode.
PROGRESSIONS = {
    'major': ((0, 5, 3, 4), (0, 3, 0, 4), (0, 5, 0, 3), (3, 0, 4, 0)),
    'minor': ((0, 5, 3, 0), (0, 3, 5, 4), (0, 0, 5, 3), (5, 3, 0, 4)),
}

# Semitones of each degree of a major or minor scale, for the chords.
DEGREES = {'major': (0, 2, 4, 5, 7, 9, 11), 'minor': (0, 2, 3, 5, 7, 8, 10)}

# Bars a phrase lasts, and beats a bar.
PHRASE_BARS = 8
BAR = 4


class SeedMusic:
    '''
    The music of a world: its key, mode and tempo come from the seed, and
    so does each phrase, one after another.
    '''

    def __init__(self, seed):
        self.rng = random.Random(f'music {seed}')
        rng = self.rng
        self.mode = rng.choice(('major', 'minor'))
        self.root = rng.randint(45, 52)
        self.tempo = rng.randint(54, 68)
        self.last = 2

    def phrase(self):
        '''
        The next phrase: its length in beats and its notes.
        '''
        rng = self.rng
        scale = SCALES[self.mode]
        progression = rng.choice(PROGRESSIONS[self.mode])
        notes = []

        for bar in range(PHRASE_BARS):
            degree = progression[bar % len(progression)]
            root = self.root + DEGREES[self.mode][degree]
            start = bar * BAR

            notes.append((start, 2, root - 12, 'bass'))
            notes.append((start + 2, 2, root - 5, 'bass'))
            notes.append((start, BAR, root + 12 + (4 if self.mode == 'major' else 3), 'pad'))

            beat = 0

            while beat < BAR:
                if rng.random() < 0.45:
                    self.last = max(0, min(9, self.last + rng.choice((-2, -1, -1, 0, 1, 1, 2))))
                    octave, step = divmod(self.last, len(scale))
                    length = rng.choice((1, 1, 2)) if beat < BAR - 1 else 1
                    notes.append((start + beat, length, self.root + 12 * (2 + octave) + scale[step], 'lead'))
                    beat += length
                else:
                    beat += 1

        return PHRASE_BARS * BAR, notes
