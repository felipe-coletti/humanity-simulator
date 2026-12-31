'''
The shape of what a saved game holds: for each class of object reached
from a world and its history, the names of its attributes, and for each
enumeration, its members. A save opens right only into the shape it was
written from, so when the shape changes SAVE_VERSION must rise.

Usage: python3 scripts/save_shape.py

Records the shape of this version of the game in
scripts/save_shapes.json, under the current SAVE_VERSION. It refuses to
record a different shape under a version already recorded: raise
SAVE_VERSION in src/storage.py first. tests/test_save_shape.py fails
while the shape and the record of the current version differ.
'''

import json
import os
import sys
from enum import Enum
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SHAPES = ROOT / 'scripts' / 'save_shapes.json'
STEP = 0.1

# Worlds whose state is walked, and for how many minutes each runs.
# Whatever their stories, a world with a territory and an institution
# made directly is walked too (see made), so every class a save holds is
# reached.
WORLDS = (('lake', 5), (6, 25))

PLAIN = (str, int, float, bool, bytes, bytearray, type(None))


def _setup():
    os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
    os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

    if str(ROOT / 'src') not in sys.path:
        sys.path.insert(0, str(ROOT / 'src'))


def _name(cls):
    return f'{cls.__module__}.{cls.__qualname__}'


def walk(roots):
    '''
    {class name: sorted attribute names} for objects, and {enum name:
    sorted member names} for enumerations, reached from the roots.
    '''
    classes, enums, seen = {}, {}, set()
    stack = list(roots)

    while stack:
        thing = stack.pop()

        if isinstance(thing, PLAIN) or id(thing) in seen:
            continue

        seen.add(id(thing))

        if isinstance(thing, Enum):
            enums[_name(type(thing))] = sorted(type(thing).__members__)
            continue

        if isinstance(thing, dict):
            stack.extend(thing.keys())
            stack.extend(thing.values())
            continue

        if isinstance(thing, (list, tuple, set, frozenset)):
            stack.extend(thing)
            continue

        attributes = getattr(thing, '__dict__', None)

        if attributes is None:
            continue

        names = classes.setdefault(_name(type(thing)), set())
        names.update(attributes)
        stack.extend(attributes.values())

    return {
        'classes': {name: sorted(names) for name, names in sorted(classes.items())},
        'enums': dict(sorted(enums.items())),
    }


def shape():
    '''
    The shape of what this version saves, from a few worlds run for a
    while, as a saved game holds them: the world and its history.
    '''
    _setup()
    from settings import HUMAN_COUNT, WORLD_HEIGHT, WORLD_WIDTH
    from simulation.world import generate_world
    from simulation.world.history import History
    from simulation.world.scenario import generate_scenario

    roots = []

    for seed, minutes in WORLDS:
        if seed == 'lake':
            world = generate_scenario(str(ROOT / 'scenarios' / 'lake.json'))
        else:
            world = generate_world(WORLD_WIDTH, WORLD_HEIGHT, seed, HUMAN_COUNT)

        history = History()

        for _ in range(round(minutes * 60 / STEP)):
            world.advance(STEP)
            history.follow(world)

        roots += [world, history]

    return walk(roots + [made()])


def made():
    '''
    A small world with a claimed territory and a founded institution,
    made by the game's own functions rather than reached by a story.
    '''
    from simulation.humanity.economy import Item
    from simulation.humanity.institutions.institution import Institution
    from simulation.world import World

    world = World(20, 20, seed=1)
    world.territories.claim(0, Item.WOOD, (10, 10))
    world.institution = Institution(0.0, (0,))

    return world


def recorded():
    '''
    The shapes recorded for each save version.
    '''
    return json.loads(SHAPES.read_text()) if SHAPES.exists() else {}


def main():
    '''
    Records the shape of the current save version, or fails if it changed.
    '''
    _setup()
    from storage import SAVE_VERSION

    shapes = recorded()
    now = shape()
    version = str(SAVE_VERSION)

    if version in shapes and shapes[version] != now:
        print(f'SAVE_VERSION {version} is recorded with another shape: raise SAVE_VERSION in src/storage.py first.')
        return 1

    shapes[version] = now
    SHAPES.write_text(json.dumps(shapes, indent=1, sort_keys=True) + '\n')
    print(f'shape of SAVE_VERSION {version} recorded')

    return 0


if __name__ == '__main__':
    sys.exit(main())
