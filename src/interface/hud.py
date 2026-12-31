import pygame

from i18n import _ as tr
from i18n import she
from rendering.territories import COLORS
from settings import TEXT_COLOR
from simulation.humanity.economy.credit import accounts_at, debtors
from simulation.humanity.economy.prices import price_list
from simulation.humanity.territory.buildings import INSTITUTION_COST, STORE_COST, STORE_LIMIT
from simulation.mindsets import bread_monopoly
from simulation.world.history import clock


SHADOW_COLOR = (0, 0, 0)
MARGIN = 8
LINE_HEIGHT = 18

PAUSED = 'Paused'

CONTROLS = (
    'WASD move · Shift fast · wheel/+- zoom · click focus · Space pause · I info · H history · R rain · '
    'Tab decoration · Esc menu'
)

BACKING_COLOR = (0, 0, 0, 120)
TOOLTIP_LINE = 17
BLOCK_GAP = 6

# Darker than the panels: it often lies over their text.
TOOLTIP_COLOR = (0, 0, 0, 215)


class HUD:
    '''
    Always on screen: the seed, the living and the territories at the
    top, the time gone by at the top right, with Paused beside it while
    the world is paused, the controls at the bottom, and a box by the
    mouse describing what is under it.
    '''

    def __init__(self):
        self.font = pygame.font.Font(None, 22)
        self.small = pygame.font.Font(None, 20)

    def draw(self, screen, world, paused, mouse_pos, tile):
        '''
        Draws the top and bottom lines.
        '''
        scenario = f' + {world.scenario}' if world.scenario else ''
        top = tr(
            'seed {seed}{scenario}   alive {alive}/{all}   territories {territories}',
            seed=world.seed,
            scenario=scenario,
            alive=sum(h.alive for h in world.humans),
            all=len(world.humans),
            territories=len(world.territories),
        )
        self._text(screen, top, (MARGIN, MARGIN))
        self._text(screen, tr(CONTROLS), (MARGIN, screen.get_height() - MARGIN - LINE_HEIGHT))

        time = clock(world.time)
        right = screen.get_width() - MARGIN - self.font.size(time)[0]
        self._text(screen, time, (right, MARGIN))

        if paused:
            width = self.font.size(tr(PAUSED) + '   ')[0]
            self._text(screen, tr(PAUSED), (right - width, MARGIN))

        self._tooltip(screen, world, mouse_pos, tile)

    def _tooltip(self, screen, world, mouse_pos, tile):
        '''
        Shown only over something besides bare ground: a resource, a
        territory or a human.
        '''
        x, y = tile

        if not world.in_bounds(x, y):
            return

        if world.resource_at(x, y) is None and world.territories.at(x, y) is None and not world.humans_at(x, y):
            return

        rows = self._describe_tile(world, x, y)
        widths = [sum(self.small.size(text)[0] for text, _ in row) for row in rows]
        width = max(widths) + 2 * MARGIN

        # A little space before each block but the first.
        offsets, y = [], 0

        for i, row in enumerate(rows):
            if i and row[0][1] == TITLE_COLOR and not row[0][0].startswith(' '):
                y += BLOCK_GAP

            offsets.append(y)
            y += TOOLTIP_LINE

        height = y + 2 * MARGIN - (TOOLTIP_LINE - self.small.get_height())

        # Beside the cursor, kept on screen.
        left = max(MARGIN, min(mouse_pos[0] + 16, screen.get_width() - width - MARGIN))
        top = max(MARGIN, min(mouse_pos[1] + 16, screen.get_height() - height - MARGIN))

        backing = pygame.Surface((width, height), pygame.SRCALPHA)
        backing.fill(TOOLTIP_COLOR)
        screen.blit(backing, (left, top))

        for i, row in enumerate(rows):
            px = left + MARGIN

            for text, color in row:
                self._text(screen, text, (px, top + MARGIN + offsets[i]), self.small, color)
                px += self.small.size(text)[0]

    @staticmethod
    def _describe_tile(world, x, y):
        '''
        Rows of colored pieces, in blocks: the tile, its resource, its
        territory and each human on it. A block starts with a title;
        a human's number takes its territory's color.
        '''
        rows = [_title(tr('Tile ({x}, {y})', x=x, y=y), (' ' + tr(world.terrain_at(x, y).value), TEXT_COLOR))]
        node = world.resource_at(x, y)

        if node is not None:
            name = tr(node.kind.value)
            rows.append(_title(name[0].upper() + name[1:]))

            if node.growth:
                rows.append(_row(tr('stage {stage} of {stages}', stage=node.stage + 1, stages=node.growth.stages)))

            if node.remaining is not None:
                rows.append(_row(tr('{count} left', count=node.remaining)))

        territory = world.territories.at(x, y)

        if territory is not None:
            rows.append(
                _title(tr('Territory of ruler ', _she(world, territory.owner)), _number(world, territory.owner))
            )
            rows.append(_row(tr('produces {items}', items=', '.join(tr(item.value) for item in territory.items))))

            if territory.site is None:
                rows.append(
                    _row(
                        tr(
                            'store unbuilt: wood {wood} of {cost}, keeps {limit} gathered',
                            wood=territory.wood,
                            cost=STORE_COST,
                            limit=STORE_LIMIT,
                        )
                    )
                )
            else:
                rows.append(_row(tr('store built')))
            stock = [f'{tr(item.value)} {count}' for item, count in territory.store.items()]
            rows += _listed(tr('store'), stock or [tr('empty')])
            shown = accounts_at(world, territory)

            if shown:
                rows += _listed(tr('accounts'), [f'{world.label(id)} {owed:+.1f}' for id, owed in shown])

        for human in world.humans_at(x, y):
            if not human.alive:
                rows.append(_title(tr('Human '), _number(world, human.id), (tr(' dead', she(human)), TEXT_COLOR)))
                continue

            rows.append(_title(tr('Human '), _number(world, human.id), *HUD._family(world, human)))
            parents = HUD._parents(world, human)

            if parents:
                rows.append(parents)
            rows.append(HUD._rank(world, human))
            rows.append(_row(human.doing(world)))
            rows.append(
                _row(
                    tr(
                        'satiety {satiety} · hydration {hydration}',
                        satiety=f'{human.satiety:.0f}',
                        hydration=f'{human.hydration:.0f}',
                    )
                )
            )
            carrying = [f'{tr(item.value)} {count}' for item, count in human.inventory.items()]
            rows += _listed(tr('carrying'), carrying or [tr('nothing')])
            rows.append(
                _row(
                    tr(
                        'strength {strength} · ambition {ambition} · hardship {hardship}',
                        strength=f'{human.fighting_strength():.2f}',
                        ambition=f'{human.ambition:.2f}',
                        hardship=f'{human.hardship:.2f}',
                    )
                )
            )

        return rows

    @staticmethod
    def _prices(world):
        if world.institution is None:
            source = tr('prices by force')
        elif not world.institution.built:
            source = tr('prices by force, institution unbuilt')
        else:
            source = tr('prices by scarcity, institution since {time}', time=clock(world.institution.founded_at))

        prices = ' · '.join(
            f'{tr(item.value)} {price:.2f}'.rstrip('0').rstrip('.') for item, price in price_list(world).items()
        )

        return f'{source}: {prices}'

    @staticmethod
    def _family(world, human):
        '''
        Sex, childhood, pregnancy and heir, beside the human's number,
        as colored pieces.
        '''
        pieces = [(f' ({tr(human.sex.value)})', TEXT_COLOR)]

        if human.child:
            pieces.append((tr(', child'), TEXT_COLOR))

        if human.pregnant:
            pieces.append((tr(', pregnant'), TEXT_COLOR))

        if human.heir is not None:
            pieces += [(tr(', heir ', _she(world, human.heir)), TEXT_COLOR), _number(world, human.heir)]

        return pieces

    @staticmethod
    def _parents(world, human):
        '''
        Those born in the world keep their parents, on a row of their
        own.
        '''
        if human.mother is None:
            return None

        relation = tr('son of ') if human.sex.value == 'male' else tr('daughter of ')
        pieces = [(INDENT + relation, TEXT_COLOR), *_parent(world, human.mother)]

        if human.father is not None:
            pieces += [(tr(' and '), TEXT_COLOR), *_parent(world, human.father)]

        return tuple(pieces)

    @staticmethod
    def _disobedience(world):
        return tr(
            'rules broken {broken} · workers caught {caught} · secret trades {trades} · secret buys {buys} · '
            'thefts {thefts} (caught {thieves})',
            broken=world.broken_rules,
            caught=world.caught,
            trades=world.secret_trades,
            buys=world.secret_buys,
            thefts=world.thefts,
            thieves=world.thieves_caught,
        )

    @staticmethod
    def _credit(world):
        keeper = (
            tr('per store')
            if world.financial is None
            else tr('by the institution since {time}', time=clock(world.financial))
        )

        return tr(
            'credit {keeper} · debtors {debtors} · defaults {defaults}',
            keeper=keeper,
            debtors=debtors(world),
            defaults=world.defaults,
        )

    @staticmethod
    def _society(world):
        if world.bread_monopoly is None:
            monopoly = tr('no bread monopoly')
        elif not bread_monopoly(world):
            monopoly = tr('bread monopoly held off for Christmas')
        else:
            monopoly = tr('bread monopoly since {time}', time=clock(world.bread_monopoly))

        return tr(
            '{monopoly} · conflicts {conflicts} · owners changed {owners} · guards {guards}',
            monopoly=monopoly,
            conflicts=world.conflicts,
            owners=world.owners_changed,
            guards=sum(1 for human in world.humans if human.alive and human.guard),
        )

    @staticmethod
    def _rank(world, human):
        territory = world.territories.of(human.id)

        if territory is not None:
            return _row(tr('ruler'))

        if human.guard:
            return _row(tr('guard of ruler ', _she(world, human.employer)), _number(world, human.employer))

        if human.employer is not None:
            defiant = tr(', defiant', she(human)) if human.defiant else ''

            return _row(
                tr('works for ruler ', _she(world, human.employer)),
                _number(world, human.employer),
                (defiant, TEXT_COLOR),
            )

        if human.aspiring:
            return _row(tr('free, aspiring'))

        return _row(tr('free'))

    def _text(self, screen, text, position, font=None, color=TEXT_COLOR):
        if not text:
            return

        font = font or self.font

        x, y = position

        # Converted to the screen's format with per-pixel alpha: on some
        # systems the rendered text otherwise comes with an opaque
        # background.
        for shade, offset in ((SHADOW_COLOR, 1), (color, 0)):
            surface = font.render(text, True, shade).convert_alpha()
            screen.blit(surface, (x + offset, y + offset))


def info_sections(world, camera, rain):
    '''
    What the info panel shows, as (title, rows).
    '''
    alive = [h for h in world.humans if h.alive]
    items = HUD._prices(world).split(': ', 1)[1]

    institution = world.institution

    if institution is None:
        source = [tr('by force')]
    elif not institution.built:
        owed = ', '.join(f'{world.label(id)} {units}' for id, units in sorted(institution.owed.items()) if units)
        source = [
            tr('by force'),
            tr('institution founded {time}', time=clock(institution.founded_at)),
            tr('building: wood {wood} of {cost}', wood=institution.wood, cost=INSTITUTION_COST),
            tr('owed: {owed}', owed=owed or tr('none')),
        ]
    else:
        source = [tr('by scarcity'), tr('institution since {time}', time=clock(institution.founded_at))]

    return [
        (
            tr('World'),
            [
                tr('zoom {zoom}x', zoom=camera.zoom) + (' · ' + tr('rain') if rain else ''),
                tr('workers {count}', count=sum(h.employer is not None for h in alive)),
                tr('trades {trades} · births {births}', trades=world.trades, births=world.births),
            ],
        ),
        (tr('Prices'), [*source, *(' · '.join(group) for group in _groups(items.split(' · '), 3))]),
        (tr('Society'), HUD._society(world).split(' · ')),
        (tr('Disobedience'), HUD._disobedience(world).split(' · ')),
        (tr('Credit'), HUD._credit(world).split(' · ')),
    ]


def _groups(items, size):
    return [items[i : i + size] for i in range(0, len(items), size)]


TITLE_COLOR = (200, 200, 200)
INDENT = '    '


def _title(text, *more):
    return ((text, TITLE_COLOR), *more)


def _row(text, *more):
    return ((INDENT + text, TEXT_COLOR), *more)


def _listed(label, items, per_row=3):
    '''
    A label and its items, a few per row, the rest aligned below.
    '''
    rows = []

    for i, group in enumerate(_groups(items, per_row)):
        head = f'{label}: ' if i == 0 else ' ' * (len(label) + 2)
        rows.append(((INDENT + head, TITLE_COLOR), (', '.join(group), TEXT_COLOR)))

    return rows


def _number(world, id):
    '''
    A human's number in the color of the territory it belongs to.
    '''
    territory = world.territories.of(id)
    human = next((h for h in world.humans if h.id == id), None)

    if territory is None and human is not None and human.employer is not None:
        territory = world.territories.of(human.employer)

    color = COLORS[territory.id % len(COLORS)] if territory is not None else TEXT_COLOR

    return (world.label(id), color)


def _she(world, id):
    return she(next((h for h in world.humans if h.id == id), None))


def _parent(world, id):
    parent = next((h for h in world.humans if h.id == id), None)
    sex = f' ({tr(parent.sex.value)})' if parent is not None else ''

    return _number(world, id), (sex, TEXT_COLOR)
