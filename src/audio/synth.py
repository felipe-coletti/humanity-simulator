'''
Sounds made in code, like old games: square, triangle and sine waves
and noise, with a short attack and release, as lists of samples from -1
to 1 at RATE samples per second, mono.
'''

import math
import random
from array import array


RATE = 22050


def note_frequency(midi):
    '''
    The frequency of a MIDI note, in hertz.
    '''
    return 440.0 * 2 ** ((midi - 69) / 12)


def _envelope(n, i, attack, release):
    a = max(1, int(attack * RATE))
    r = max(1, int(release * RATE))

    if i < a:
        return i / a

    if i > n - r:
        return max(0.0, (n - i) / r)

    return 1.0


def tone(frequency, seconds, wave='square', volume=0.5, attack=0.005, release=0.05, duty=0.5, slide=0.0, decay=0.0):
    '''
    A tone. slide changes the frequency by that many times over the tone
    (2 ends an octave up, 0.5 an octave down); decay fades it out
    exponentially, by that much per second.
    '''
    n = max(1, int(seconds * RATE))
    samples = []
    phase = 0.0

    for i in range(n):
        progress = i / n
        f = frequency * (slide**progress if slide else 1.0)
        phase = (phase + f / RATE) % 1.0

        if wave == 'square':
            value = 1.0 if phase < duty else -1.0
        elif wave == 'triangle':
            value = 4 * abs(phase - 0.5) - 1
        else:
            value = math.sin(2 * math.pi * phase)

        level = volume * _envelope(n, i, attack, release)

        if decay:
            level *= math.exp(-decay * i / RATE)

        samples.append(value * level)

    return samples


def noise(seconds, volume=0.5, attack=0.002, release=0.05, smooth=0.0, decay=0.0, seed=0):
    '''
    White noise; smooth, from 0 to below 1, softens it toward a rumble.
    Its own draws, from the seed, never the world's.
    '''
    rng = random.Random(seed)
    n = max(1, int(seconds * RATE))
    samples = []
    last = 0.0

    for i in range(n):
        last = last * smooth + rng.uniform(-1, 1) * (1 - smooth)
        level = volume * _envelope(n, i, attack, release)

        if decay:
            level *= math.exp(-decay * i / RATE)

        samples.append(last * level)

    # Smoothing makes it quieter: bring it back up.
    gain = 1 / max(0.05, (1 - smooth) ** 0.5)

    return [s * gain for s in samples]


def mix(*parts):
    '''
    Plays the parts together, each a (start in seconds, samples) pair or
    just samples starting at 0.
    '''
    placed = [(0.0, part) if isinstance(part, list) else part for part in parts]
    length = max(int(start * RATE) + len(samples) for start, samples in placed)
    out = [0.0] * length

    for start, samples in placed:
        offset = int(start * RATE)

        for i, value in enumerate(samples):
            out[offset + i] += value

    return out


def to_bytes(samples):
    '''
    16-bit signed samples, clipped.
    '''
    return array('h', (int(max(-1.0, min(1.0, s)) * 32767) for s in samples)).tobytes()
