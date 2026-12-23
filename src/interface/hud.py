import pygame

from simulation.humanity.economy.credit import accounts_at, debtors
from simulation.humanity.economy.prices import price_list

from rendering.territories import COLORS
from simulation.humanity.territory.buildings import INSTITUTION_COST, STORE_COST, STORE_LIMIT
from simulation.world.history import clock

from settings import TEXT_COLOR


SHADOW_COLOR = (0, 0, 0)
MARGIN = 8
LINE_HEIGHT = 18

PAUSED = 'Paused'

CONTROLS = 'WASD move · Shift fast · wheel/+- zoom · click focus · Space pause · I info · H history · R rain · N new world · Esc quit'

BACKING_COLOR = (0, 0, 0, 120)
TOOLTIP_LINE = 17
BLOCK_GAP = 6

# Darker than the panels: it often lies over their text.
TOOLTIP_COLOR = (0, 0, 0, 215)


class HUD:
    '''
    Always on screen: the seed, the living and the territories at the
    top, the controls at the bottom, Paused at the top right, and a box
    by the mouse describing what is under it.
    '''

    def __init__(self):
        self.font = pygame.font.Font(None, 22)
        self.small = pygame.font.Font(None, 20)

    def draw(self, screen, world, paused, mouse_pos, tile):
        scenario = f' + {world.scenario}' if world.scenario else ''
        top = (
            f'seed {world.seed}{scenario}'
            f'   alive {sum(h.alive for h in world.humans)}/{len(world.humans)}'
            f'   territories {len(world.territories)}'
        )
        self._text(screen, top, (MARGIN, MARGIN))
        self._text(screen, CONTROLS, (MARGIN, screen.get_height() - MARGIN - LINE_HEIGHT))

        if paused:
            width = self.font.size(PAUSED)[0]
            self._text(screen, PAUSED, (screen.get_width() - MARGIN - width, MARGIN))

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
        rows = [_title(f'Tile ({x}, {y})', (f' {world.terrain_at(x, y).value}', TEXT_COLOR))]
        node = world.resource_at(x, y)

        if node is not None:
            rows.append(_title(node.kind.value.capitalize()))

            if node.growth:
                rows.append(_row(f'stage {node.stage + 1} of {node.growth.stages}'))

            if node.remaining is not None:
                rows.append(_row(f'{node.remaining} left'))

        territory = world.territories.at(x, y)

        if territory is not None:
            rows.append(_title('Territory of ruler ', _number(world, territory.owner)))
            rows.append(_row(f'produces {", ".join(item.value for item in territory.items)}'))

            if territory.site is None:
                rows.append(_row(f'store unbuilt: wood {territory.wood} of {STORE_COST}, keeps {STORE_LIMIT} gathered'))
            else:
                rows.append(_row('store built'))
            stock = [f'{item.value} {count}' for item, count in territory.store.items()]
            rows += _listed('store', stock or ['empty'])
            shown = accounts_at(world, territory)

            if shown:
                rows += _listed('accounts', [f'#{id} {owed:+.1f}' for id, owed in shown])

        for human in world.humans_at(x, y):
            if not human.alive:
                rows.append(_title('Human ', _number(world, human.id), (' dead', TEXT_COLOR)))
                continue

            rows.append(_title('Human ', _number(world, human.id), *HUD._family(world, human)))
            parents = HUD._parents(world, human)

            if parents:
                rows.append(parents)
            rows.append(HUD._rank(world, human))
            rows.append(_row(human.activity))
            rows.append(_row(f'satiety {human.satiety:.0f} · hydration {human.hydration:.0f}'))
            carrying = [f'{item.value} {count}' for item, count in human.inventory.items()]
            rows += _listed('carrying', carrying or ['nothing'])
            rows.append(_row(f'strength {human.fighting_strength():.2f} · ambition {human.ambition:.2f} · hardship {human.hardship:.2f}'))

        return rows

    @staticmethod
    def _prices(world):
        if world.institution is None:
            source = 'prices by force'
        elif not world.institution.built:
            source = 'prices by force, institution unbuilt'
        else:
            source = f'prices by scarcity, institution since {clock(world.institution.founded_at)}'

        prices = ' · '.join(f'{item.value} {price:.2f}'.rstrip('0').rstrip('.') for item, price in price_list(world).items())

        return f'{source}: {prices}'

    @staticmethod
    def _family(world, human):
        '''
        Sex, childhood, pregnancy and heir, beside the human's number,
        as colored pieces.
        '''
        pieces = [(f' ({human.sex.value})', TEXT_COLOR)]

        if human.child:
            pieces.append((', child', TEXT_COLOR))

        if human.pregnant:
            pieces.append((', pregnant', TEXT_COLOR))

        if human.heir is not None:
            pieces += [(', heir ', TEXT_COLOR), _number(world, human.heir)]

        return pieces

    @staticmethod
    def _parents(world, human):
        '''
        Those born in the world keep their parents, on a row of their
        own.
        '''
        if human.mother is None:
            return None

        relation = 'son' if human.sex.value == 'male' else 'daughter'
        pieces = [(f'{INDENT}{relation} of ', TEXT_COLOR), *_parent(world, human.mother)]

        if human.father is not None:
            pieces += [(' and ', TEXT_COLOR), *_parent(world, human.father)]

        return tuple(pieces)

    @staticmethod
    def _disobedience(world):
        return (
            f'rules broken {world.broken_rules} · workers caught {world.caught}'
            f' · secret trades {world.secret_trades} · secret buys {world.secret_buys}'
            f' · thefts {world.thefts} (caught {world.thieves_caught})'
        )

    @staticmethod
    def _credit(world):
        keeper = 'per store' if world.financial is None else f'by the institution since {clock(world.financial)}'

        return f'credit {keeper} · debtors {debtors(world)} · defaults {world.defaults}'

    @staticmethod
    def _society(world):
        monopoly = 'no bread monopoly' if world.bread_monopoly is None else f'bread monopoly since {clock(world.bread_monopoly)}'

        return (
            f'{monopoly} · conflicts {world.conflicts} · owners changed {world.owners_changed}'
            f' · guards {sum(1 for human in world.humans if human.alive and human.guard)}'
        )

    @staticmethod
    def _rank(world, human):
        territory = world.territories.of(human.id)

        if territory is not None:
            return _row('ruler')

        if human.guard:
            return _row('guard of ruler ', _number(world, human.employer))

        if human.employer is not None:
            defiant = ', defiant' if human.defiant else ''

            return _row('works for ruler ', _number(world, human.employer), (defiant, TEXT_COLOR))

        if human.aspiring:
            return _row('free, aspiring')

        return _row('free')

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
        source = ['by force']
    elif not institution.built:
        owed = ', '.join(f'#{id} {units}' for id, units in sorted(institution.owed.items()) if units)
        source = [
            'by force', f'institution founded {clock(institution.founded_at)}',
            f'building: wood {institution.wood} of {INSTITUTION_COST}', f'owed: {owed or "none"}'
        ]
    else:
        source = ['by scarcity', f'institution since {clock(institution.founded_at)}']

    return [
        ('World', [
            f'time {clock(world.time)}',
            f'zoom {camera.zoom}x{" · rain" if rain else ""}',
            f'workers {sum(h.employer is not None for h in alive)}',
            f'trades {world.trades} · births {world.births}'
        ]),
        ('Prices', [*source, *(' · '.join(group) for group in _groups(items.split(' · '), 3))]),
        ('Society', HUD._society(world).split(' · ')),
        ('Disobedience', HUD._disobedience(world).split(' · ')),
        ('Credit', HUD._credit(world).split(' · '))
    ]


def _groups(items, size):
    return [items[i:i + size] for i in range(0, len(items), size)]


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

    return (f'#{id}', color)


def _parent(world, id):
    parent = next((h for h in world.humans if h.id == id), None)
    sex = f' ({parent.sex.value})' if parent is not None else ''

    return _number(world, id), (sex, TEXT_COLOR)
