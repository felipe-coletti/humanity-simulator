'''
Measures the simulation, to see what a change does to it.

Usage: python3 scripts/measure.py COMMAND [options]

    worlds      Runs generated worlds (seeds 1 to 16, an hour each, by
                default; --seeds for more) and prints the totals and how
                they spread between seeds; with --christmas, on
                Christmas. --save FILE keeps the totals and each seed's.
    story       Prints the story of the lake (two hours by default), as
                the history panel tells it.
    fingerprint Prints the number of lines and a hash of the first 30
                minutes of seed 966467917's story: the same as long as
                nothing changes the stories.
    compare     Prints two saved measurements side by side.
    activities  Prints how the grown humans of seeds 1 to 16 spent the
                hour, each goal as a share of their time, walking to it
                apart from doing it; with --christmas, on Christmas.
    reference   Measures all of it and writes it to scripts/reference/,
                to compare against later.
    check       Measures all of it again and prints what differs from
                scripts/reference/.

Worlds run in parallel, one process each (--jobs, 4 by default). Nothing
here changes the simulation: the counts come from its events, and the
takings from graves from a counter put around the function that takes.
'''

import argparse
import hashlib
import json
import os
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / 'scripts' / 'reference'
STEP = 0.1

# Seed and minutes of the fingerprint's story.
FINGERPRINT_SEED = 966467917
FINGERPRINT_MINUTES = 30

COUNTED = (
    'alive',
    'humans',
    'births',
    'deaths',
    'claims',
    'built',
    'conflicts',
    'owners',
    'trades',
    'credit',
    'store_goods',
    'grave_takes',
)
FIRSTS = ('institution', 'institution_built', 'bread_monopoly')


def _setup():
    os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
    os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

    if str(ROOT / 'src') not in sys.path:
        sys.path.insert(0, str(ROOT / 'src'))


def _world(seed, christmas):
    _setup()
    from settings import HUMAN_COUNT, WORLD_HEIGHT, WORLD_WIDTH
    from simulation.world import generate_world
    from simulation.world.scenario import generate_scenario

    if seed == 'lake':
        world = generate_scenario(str(ROOT / 'scenarios' / 'lake.json'))
    else:
        world = generate_world(WORLD_WIDTH, WORLD_HEIGHT, int(seed), HUMAN_COUNT)

    if christmas:
        from simulation.mindsets.christmas import CHRISTMAS

        world.mindset = CHRISTMAS

    return world


def measure_world(seed, minutes=60, christmas=False):
    '''
    What happened in one world: counts of its events, the first time of
    some, and what it holds at the end.
    '''
    world = _world(seed, christmas)
    import simulation.agents.actions as actions
    from simulation.world.events import Kind

    takings = Counter()
    take = getattr(actions, 'take', None)

    if take is not None:

        def counted(*args):
            taken = take(*args)
            takings['units'] += taken
            takings['times'] += bool(taken)

            return taken

        actions.take = counted

    activities = Counter()
    deaths = []
    alive = {human.id for human in world.humans if human.alive}

    for _ in range(round(minutes * 60 / STEP)):
        world.advance(STEP)

        for human in world.humans:
            if human.alive and not human.child:
                activities[activity(human)] += STEP
            elif not human.alive and human.id in alive:
                alive.discard(human.id)
                deaths.append(death(world, human))

        alive.update(human.id for human in world.humans if human.alive)

    if take is not None:
        actions.take = take

    kinds = Counter(event.kind for event in world.events)

    def first(kind):
        times = [event.time for event in world.events if event.kind is kind]

        return round(times[0]) if times else None

    return {
        'seed': seed,
        'alive': sum(human.alive for human in world.humans),
        'humans': len(world.humans),
        'births': kinds[Kind.BIRTH],
        'deaths': kinds[Kind.DEATH],
        'claims': kinds[Kind.CLAIM],
        'built': kinds[Kind.BUILT],
        'conflicts': kinds[Kind.CONFLICT],
        'owners': kinds[Kind.OWNER_CHANGED],
        'trades': kinds[Kind.TRADE],
        'credit': kinds[Kind.CREDIT_SALE],
        'store_goods': sum(territory.store.total for territory in world.territories),
        'grave_takes': takings['times'],
        'institution': first(Kind.INSTITUTION),
        'institution_built': first(Kind.INSTITUTION_BUILT),
        'bread_monopoly': first(Kind.BREAD_MONOPOLY),
        'activities': {name: round(seconds, 1) for name, seconds in sorted(activities.items())},
        'death_list': deaths,
    }


def death(world, human):
    '''
    What a death was: of hunger or thirst when it ran out, otherwise in
    a conflict; when, whether it was a child, and whether the human was
    free and without a home.
    '''
    if human.hydration <= 0:
        cause = 'thirst'
    elif human.satiety <= 0:
        cause = 'hunger'
    else:
        cause = 'conflict'

    return {
        'time': round(world.time),
        'cause': cause,
        'child': human.child,
        'free': human.employer is None and world.territories.of(human.id) is None,
        'homeless': human.home is None,
    }


def death_table(columns):
    '''
    Deaths side by side by cause, children apart from grown humans, and
    of the grown, how many were free and how many had no home.
    '''
    width = max(len(name) for name, _ in columns) + 2
    rows = [' ' * 26 + ''.join(f'{name:>{width}}' for name, _ in columns)]
    kinds = [
        ('children, ' + cause, lambda d, c=cause: d['child'] and d['cause'] == c)
        for cause in ('hunger', 'thirst', 'conflict')
    ]
    kinds += [
        ('grown, ' + cause, lambda d, c=cause: not d['child'] and d['cause'] == c)
        for cause in ('hunger', 'thirst', 'conflict')
    ]
    kinds += [
        ('grown, free', lambda d: not d['child'] and d['free']),
        ('grown, free and homeless', lambda d: not d['child'] and d['free'] and d['homeless']),
    ]

    for name, matches in kinds:
        rows.append(f'{name:26}' + ''.join(f'{sum(map(matches, deaths)):>{width}}' for _, deaths in columns))

    return '\n'.join(rows)


def activity(human):
    '''
    What a human is at, by its goal, walking to it or not.
    '''
    return human.goal.value + (' (walking)' if human.path else '')


def _measure_job(job):
    return measure_world(*job)


def measure_worlds(seeds, minutes=60, christmas=False, jobs=4):
    '''
    Measures the seeds in parallel, with their totals and shares.
    '''
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        worlds = list(pool.map(_measure_job, [(seed, minutes, christmas) for seed in seeds]))

    return {
        'seeds': [world['seed'] for world in worlds],
        'minutes': minutes,
        'christmas': christmas,
        'totals': totals(worlds),
        'shares': shares(worlds),
        'worlds': worlds,
    }


def shares(worlds):
    '''
    Each activity's share of the time of all grown humans, in percent.
    '''
    seconds = Counter()

    for world in worlds:
        seconds.update(world.get('activities', {}))

    whole = sum(seconds.values()) or 1

    return {name: round(100 * time / whole, 1) for name, time in sorted(seconds.items(), key=lambda entry: -entry[1])}


def totals(worlds):
    '''
    What the worlds add up to, and in how many each first happened.
    '''
    result = {key: sum(world[key] for world in worlds) for key in COUNTED}

    for key in FIRSTS:
        result[key] = sum(world[key] is not None for world in worlds)

    return result


def story(minutes=120, christmas=False, scenario='lake'):
    '''
    The story as the history panel tells it, a line each, and who is
    alive at the end.
    '''
    world = _world(scenario, christmas)
    from simulation.world.history import History, clock

    history = History()

    for _ in range(round(minutes * 60 / STEP)):
        world.advance(STEP)
        history.follow(world)

    lines = [f'{clock(line.time)} {line.text}' for line in history.lines]
    lines.append('alive ' + ' '.join(f'#{human.id}' for human in world.humans if human.alive))

    return lines


def fingerprint():
    '''
    The number of lines and a hash of the first minutes of a story.
    '''
    lines = story(FINGERPRINT_MINUTES, scenario=FINGERPRINT_SEED)[:-1]

    return f'{len(lines)} {hashlib.md5(chr(10).join(lines).encode()).hexdigest()}'


def _story_job(christmas):
    return story(christmas=christmas)


def everything(jobs=4):
    '''
    Everything the reference keeps: the stories and the worlds.
    '''
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        stories = pool.map(_story_job, (False, True))
        ordinary = measure_worlds(range(1, 17), jobs=jobs)
        christmas = measure_worlds(range(1, 17), christmas=True, jobs=jobs)
        stories = list(stories)

    return {
        'fingerprint': fingerprint(),
        'ordinary': ordinary,
        'christmas': christmas,
        'lake': stories[0],
        'lake_christmas': stories[1],
    }


def table(columns):
    '''
    Totals side by side: columns is [(name, totals)].
    '''
    keys = list(COUNTED) + list(FIRSTS)
    width = max(len(name) for name, _ in columns) + 2
    rows = [' ' * 18 + ''.join(f'{name:>{width}}' for name, _ in columns)]

    for key in keys:
        rows.append(f'{key:18}' + ''.join(f'{str(values.get(key, "-")):>{width}}' for _, values in columns))

    return '\n'.join(rows)


def share_table(columns):
    '''
    Shares side by side, the activities of the first column first, with
    how much each moved.
    '''
    names = list(dict.fromkeys(name for _, values in columns for name in values))
    width = max(len(name) for name, _ in columns) + 2
    rows = [
        ' ' * 22
        + ''.join(f'{name:>{width}}' for name, _ in columns)
        + (f'{"change":>{width}}' if len(columns) == 2 else '')
    ]

    for name in names:
        values = [shares.get(name, 0.0) for _, shares in columns]
        change = f'{values[1] - values[0]:>+{width}.1f}' if len(columns) == 2 else ''
        rows.append(f'{name:22}' + ''.join(f'{value:>{width}.1f}' for value in values) + change)

    return '\n'.join(rows)


def spread(worlds):
    '''
    For each count, its lowest, middle and highest value between the
    worlds, and how many worlds had none.
    '''
    rows = [f'{"":18}{"lowest":>8}{"middle":>8}{"highest":>8}{"none":>6}']

    for key in COUNTED:
        values = sorted(world[key] for world in worlds)
        middle = values[len(values) // 2]
        rows.append(f'{key:18}{values[0]:>8}{middle:>8}{values[-1]:>8}{values.count(0):>6}')

    return '\n'.join(rows)


def _write_reference(result):
    REFERENCE.mkdir(exist_ok=True)
    (REFERENCE / 'fingerprint.txt').write_text(result['fingerprint'] + '\n')

    for name in ('ordinary', 'christmas'):
        (REFERENCE / f'{name}.json').write_text(json.dumps(result[name], indent=1) + '\n')

    for name in ('lake', 'lake_christmas'):
        (REFERENCE / f'{name}.txt').write_text('\n'.join(result[name]) + '\n')


def _read_reference():
    return {
        'fingerprint': (REFERENCE / 'fingerprint.txt').read_text().strip(),
        'ordinary': json.loads((REFERENCE / 'ordinary.json').read_text()),
        'christmas': json.loads((REFERENCE / 'christmas.json').read_text()),
        'lake': (REFERENCE / 'lake.txt').read_text().splitlines(),
        'lake_christmas': (REFERENCE / 'lake_christmas.txt').read_text().splitlines(),
    }


def check(jobs=4):
    '''
    Prints what differs from the reference; returns whether anything
    does.
    '''
    before, now = _read_reference(), everything(jobs)
    differs = False

    if before['fingerprint'] != now['fingerprint']:
        differs = True
        print(f'fingerprint: {before["fingerprint"]} -> {now["fingerprint"]}')
    else:
        print(f'fingerprint: unchanged ({now["fingerprint"]})')

    for name in ('ordinary', 'christmas'):
        if before[name]['totals'] != now[name]['totals']:
            differs = True
            print(f'\n{name}, 16 seeds, an hour each:')
            print(table([('reference', before[name]['totals']), ('now', now[name]['totals'])]))
        else:
            print(f'{name}: unchanged')

        if before[name].get('shares') != now[name]['shares']:
            differs = True
            print(f'\n{name}, share of time, in percent:')
            print(share_table([('reference', before[name].get('shares', {})), ('now', now[name]['shares'])]))

    for name in ('lake', 'lake_christmas'):
        if before[name] != now[name]:
            differs = True
            print(f'\n{name}, two hours, now:')
            print('\n'.join(now[name]))
        else:
            print(f'{name}: unchanged')

    return differs


def main(argv=None):
    '''
    Runs the command given.
    '''
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    commands = parser.add_subparsers(dest='command', required=True)

    worlds = commands.add_parser('worlds')
    worlds.add_argument('--seeds', type=int, default=16)
    worlds.add_argument('--minutes', type=float, default=60)
    worlds.add_argument('--christmas', action='store_true')
    worlds.add_argument('--jobs', type=int, default=4)
    worlds.add_argument('--save')

    lake = commands.add_parser('story')
    lake.add_argument('--minutes', type=float, default=120)
    lake.add_argument('--christmas', action='store_true')
    lake.add_argument('--scenario', default='lake')

    commands.add_parser('fingerprint')

    activities = commands.add_parser('activities')
    activities.add_argument('--seeds', type=int, default=16)
    activities.add_argument('--christmas', action='store_true')
    activities.add_argument('--jobs', type=int, default=4)

    compare = commands.add_parser('compare')
    compare.add_argument('files', nargs='+')

    for name in ('reference', 'check'):
        command = commands.add_parser(name)
        command.add_argument('--jobs', type=int, default=4)

    args = parser.parse_args(argv)

    if args.command == 'worlds':
        result = measure_worlds(range(1, args.seeds + 1), args.minutes, args.christmas, args.jobs)
        print(table([('christmas' if args.christmas else 'ordinary', result['totals'])]))
        print()
        print(spread(result['worlds']))
        print()
        print(death_table([('deaths', [d for world in result['worlds'] for d in world['death_list']])]))

        if args.save:
            Path(args.save).write_text(json.dumps(result, indent=1) + '\n')
    elif args.command == 'story':
        print('\n'.join(story(args.minutes, args.christmas, args.scenario)))
    elif args.command == 'fingerprint':
        print(fingerprint())
    elif args.command == 'activities':
        result = measure_worlds(range(1, args.seeds + 1), christmas=args.christmas, jobs=args.jobs)
        print(share_table([('christmas' if args.christmas else 'ordinary', result['shares'])]))
    elif args.command == 'compare':
        print(table([(Path(name).stem, json.loads(Path(name).read_text())['totals']) for name in args.files]))
    elif args.command == 'reference':
        _write_reference(everything(args.jobs))
        print(f'written to {REFERENCE.relative_to(ROOT)}')
    elif args.command == 'check':
        return 1 if check(args.jobs) else 0

    return 0


if __name__ == '__main__':
    sys.exit(main())
