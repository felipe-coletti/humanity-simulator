'''
Scenarios: a seed and changes to the map it generates.

A scenario is a JSON file with the seed and a list of edits. The world is
generated from the seed, the edits are applied before the first step,
and then it runs by the same rules, its draws still coming from the
seed: a scenario tells the same story every time.

The one edit so far moves every resource of a kind inside a rectangle,
its corners included, by an offset. A resource that cannot stand where
it would land (water, another resource, outside the map) is left out.
'''

import json
from pathlib import Path

from simulation.world.generation import generate_world
from simulation.world.resources import ResourceKind


def load(path):
    '''
    Returns (seed, edits) from a scenario file.
    '''
    data = json.loads(Path(path).read_text())

    return data['seed'], data.get('edits', [])


def apply(world, edits):
    for edit in edits:
        if 'move' in edit:
            _move(world, ResourceKind(edit['move']), edit['from'], edit['to'], edit['by'])
        else:
            raise ValueError(f'unknown scenario edit: {edit}')


def _move(world, kind, start, end, by):
    (x0, y0), (x1, y1), (dx, dy) = start, end, by
    moved = [
        node for (x, y), node in world.resources.items()
        if node.kind is kind and x0 <= x <= x1 and y0 <= y <= y1
    ]

    for node in moved:
        world.remove_resource(node.x, node.y)

    for node in moved:
        x, y = node.x + dx, node.y + dy

        if world.in_bounds(x, y) and world.can_place_resource(x, y):
            world.add_resource(kind, x, y, node.stage)


def generate_scenario(path, width, height, humans):
    '''
    The world of a scenario file, named after it.
    '''
    seed, edits = load(path)
    world = generate_world(width, height, seed, humans)
    apply(world, edits)
    world.scenario = Path(path).stem

    return world
