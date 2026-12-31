'''
Scenarios: maps made in the editor, one JSON file each.

A scenario holds the whole map: its size, the terrain of every tile,
every resource and every human with its attributes, and the territories
it starts with, if any. It also holds the
seed every random choice made while the world runs comes from, so a
scenario tells the same story every time. A map started from a seed
keeps that seed and how many humans the seed placed: its draws pick up
where the seed's own world left them, so a seed's map saved unchanged
tells the seed's own story.
'''

import json
from pathlib import Path

from i18n import Phrase
from simulation.agents.appearance import give_looks
from simulation.humanity.economy.items import Item
from simulation.humanity.territory.territory import refresh_found
from simulation.world.generation import generate_world
from simulation.world.resources import ResourceKind
from simulation.world.terrain import Terrain
from simulation.world.world import World


# One character per tile in the terrain rows.
TERRAIN_CHARS = {Terrain.GRASS: '.', Terrain.DIRT: ':', Terrain.WATER: '~'}
TERRAIN_OF = {char: terrain for terrain, char in TERRAIN_CHARS.items()}

# Attributes kept for each human, besides its sex.
HUMAN_FIELDS = ('x', 'y', 'ambition', 'strength', 'satiety', 'hydration', 'rest_time')

# Kept only when a human has them: a number that is not its place in
# the list, its display name, its parents and what it carries.
HUMAN_EXTRAS = ('id', 'display_name', 'mother', 'father', 'inventory')

# Kept for every human: its looks.
LOOKS = ('skin', 'hair')


def _human(human, index):
    attributes = {'sex': human.sex.value, **{name: getattr(human, name) for name in HUMAN_FIELDS + LOOKS}}

    if human.id != index:
        attributes['id'] = human.id

    for name in ('display_name', 'mother', 'father'):
        if getattr(human, name) is not None:
            attributes[name] = getattr(human, name)

    if human.inventory.items():
        attributes['inventory'] = {item.value: count for item, count in human.inventory.items()}

    return attributes


def capture(world, generated=None):
    '''
    The scenario of a world before its first step. generated is how many
    humans its seed placed, when the map was started from a seed.
    '''
    data = {
        'seed': world.seed,
        'generated': generated,
        'width': world.width,
        'height': world.height,
        'terrain': [''.join(TERRAIN_CHARS[terrain] for terrain in row) for row in world.terrain],
        'resources': [
            [node.kind.value, x, y, node.stage]
            # In the world's own order, which its draws follow.
            for (x, y), node in world.resources.items()
        ],
        'humans': [_human(human, index) for index, human in enumerate(world.humans)],
    }

    # A territory whose ruler is no longer on the map goes with it.
    ids = {human.id for human in world.humans}
    territories = [
        {
            'owner': t.owner,
            'item': t.item.value,
            'center': list(t.center),
            'tiles': sorted(list(tile) for tile in t.tiles),
        }
        for t in world.territories
        if t.owner in ids
    ]

    if territories:
        data['territories'] = territories

    return data


def build(data):
    '''
    The world of a scenario.
    '''
    from simulation.agents import Human
    from simulation.agents.common import Sex

    width, height, seed = data['width'], data['height'], data['seed']
    world = World(width, height, seed)

    # Draws pick up where the seed's own world left them.
    if data.get('generated') is not None:
        world.rng.setstate(generate_world(width, height, seed, data['generated']).rng.getstate())

    for y, row in enumerate(data['terrain']):
        for x, char in enumerate(row):
            world.set_terrain(x, y, TERRAIN_OF[char])

    for kind, x, y, stage in data['resources']:
        world.add_resource(ResourceKind(kind), x, y, stage)

    for attributes in data['humans']:
        human = Human(attributes.get('id', len(world.humans)), attributes['x'], attributes['y'])
        human.sex = Sex(attributes['sex'])

        for name in HUMAN_FIELDS[2:]:
            setattr(human, name, attributes[name])

        human.display_name = attributes.get('display_name')
        human.skin, human.hair = attributes.get('skin'), attributes.get('hair')

        # A map from before looks draws them.
        if human.skin is None or human.hair is None:
            give_looks(world, human)

        human.mother = attributes.get('mother')
        human.father = attributes.get('father')

        for item, count in attributes.get('inventory', {}).items():
            human.inventory.add(Item(item), count)

        world.humans.append(human)

    for kept in data.get('territories', []):
        territory = world.territories.restore(
            kept['owner'], Item(kept['item']), tuple(kept['center']), [tuple(tile) for tile in kept['tiles']]
        )
        refresh_found(world, territory)

    return world


def dumps(data):
    '''
    The scenario as JSON, a terrain row, a resource or a human per line.
    '''
    lines = []

    for key, value in data.items():
        if isinstance(value, list):
            items = ',\n'.join(f'  {json.dumps(item)}' for item in value)
            lines.append(f' {json.dumps(key)}: [\n{items}\n ]' if value else f' {json.dumps(key)}: []')
        else:
            lines.append(f' {json.dumps(key)}: {json.dumps(value)}')

    return '{\n' + ',\n'.join(lines) + '\n}\n'


def save(world, path, generated=None):
    '''
    Writes the world as a scenario.
    '''
    Path(path).write_text(dumps(capture(world, generated)))


def load(path):
    '''
    Reads a scenario.
    '''
    return json.loads(Path(path).read_text())


def generate_scenario(path):
    '''
    The world of a scenario file, named after it.
    '''
    world = build(load(path))
    world.scenario = Path(path).stem

    return world


# Editing a map, in the editor.


def blank(width, height, seed):
    '''
    A map of grass only, with no resources and no humans.
    '''
    return World(width, height, seed)


def paint(world, x, y, terrain):
    '''
    Paints a tile. Water takes away the resource and the humans on it.
    '''
    if not world.in_bounds(x, y):
        return

    world.set_terrain(x, y, terrain)

    if not terrain.walkable:
        _remove_humans(world, x, y)


def place(world, kind, x, y, ripe=True):
    '''
    Places a resource, replacing whatever resource stood there: grown,
    unless a plant is placed green.
    '''
    if not world.in_bounds(x, y) or not world.terrain_at(x, y).walkable:
        return None

    world.remove_resource(x, y)
    node = world.add_resource(kind, x, y)
    node.stage = node.max_stage if ripe else 0

    return node


def place_human(world, x, y, rng):
    '''
    Places a human on a walkable tile, its attributes drawn as when a
    seed places humans, from the editor's own draws.
    '''
    from simulation.agents import Human
    from simulation.agents.common import FULL, REST_SECONDS, SEEK_THRESHOLD, STRENGTH_RANGE, Sex

    if not world.in_bounds(x, y) or not world.terrain_at(x, y).walkable:
        return None

    human = Human(world.next_human_id, x, y)
    human.satiety = rng.uniform(SEEK_THRESHOLD, FULL)
    human.hydration = rng.uniform(SEEK_THRESHOLD, FULL)
    human.rest_time = rng.uniform(*REST_SECONDS)
    human.ambition = rng.random() ** 2
    human.strength = rng.uniform(*STRENGTH_RANGE)
    human.sex = rng.choice((Sex.MALE, Sex.FEMALE))
    give_looks(world, human)
    world.humans.append(human)

    return human


def erase(world, x, y):
    '''
    Takes away the humans on a tile or, with none, its resource.
    '''
    if not _remove_humans(world, x, y):
        world.remove_resource(x, y)


NAME_LIMIT = 12


def name_human(world, human, name):
    '''
    Gives a human a display name, or takes it away with an empty one.
    Returns why the name cannot be given, or None. Letters, digits, #
    and -, unique on the map.
    '''
    name = name.strip()

    if not name:
        human.display_name = None
        _number(world)
        return None

    if len(name) > NAME_LIMIT or not all(char.isalnum() or char in '#-' for char in name):
        return Phrase('letters, digits, # and -, up to {limit}', limit=NAME_LIMIT)

    if any(world.label(other.id) == name for other in world.humans if other is not human):
        return Phrase('another human is shown as {name}', name=name)

    human.display_name = name

    # A name written as a number moves an unnamed human shown alike.
    _number(world)

    return None


def remove_human(world, human):
    '''
    Takes a human off the map.
    '''
    world.humans.remove(human)
    _number(world)


def _remove_humans(world, x, y):
    standing = [human for human in world.humans if human.tile == (x, y)]

    for human in standing:
        world.humans.remove(human)

    _number(world)

    return bool(standing)


def _number(world):
    # Ids follow the order of the humans, from 0, skipping the numbers
    # display names show, so no two humans are shown alike. A display
    # name stays as it is. Parents and rulers follow their new numbers;
    # a ruler taken away leaves its land.
    taken = world.named_numbers
    free = (id for id in range(len(world.humans) + len(taken) + 1) if id not in taken)
    new = {human.id: next(free) for human in world.humans}

    for human in world.humans:
        human.id = new[human.id]
        human.mother = new.get(human.mother)
        human.father = new.get(human.father)

    for territory in list(world.territories):
        if territory.owner in new:
            territory.owner = new[territory.owner]
        else:
            world.territories.release(territory)
