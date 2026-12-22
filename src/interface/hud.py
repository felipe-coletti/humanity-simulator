import pygame

from simulation.humanity.economy.credit import accounts_at, debtors
from simulation.humanity.economy.prices import price_list

from simulation.world.history import clock

from settings import TEXT_COLOR


SHADOW_COLOR = (0, 0, 0)
MARGIN = 8
LINE_HEIGHT = 18

PAUSED = 'Paused'

CONTROLS = 'WASD move · Shift fast · wheel/+- zoom · Space pause · I info · H history · R rain · N new world · Esc quit'

BACKING_COLOR = (0, 0, 0, 120)
TOOLTIP_LINE = 17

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
        top = (
            f'seed {world.seed}'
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

        lines = self._describe_tile(world, x, y)
        width = max(self.small.size(line)[0] for line in lines) + 2 * MARGIN
        height = len(lines) * TOOLTIP_LINE + 2 * MARGIN - (TOOLTIP_LINE - self.small.get_height())

        # Beside the cursor, kept on screen.
        left = min(mouse_pos[0] + 16, screen.get_width() - width - MARGIN)
        top = min(mouse_pos[1] + 16, screen.get_height() - height - MARGIN)

        if left < MARGIN:
            left = MARGIN

        backing = pygame.Surface((width, height), pygame.SRCALPHA)
        backing.fill(TOOLTIP_COLOR)
        screen.blit(backing, (left, top))

        for i, line in enumerate(lines):
            self._text(screen, line, (left + MARGIN, top + MARGIN + i * TOOLTIP_LINE), self.small)

    @staticmethod
    def _describe_tile(world, x, y):
        if not world.in_bounds(x, y):
            return []

        text = f'({x}, {y}) {world.terrain_at(x, y).value}'
        node = world.resource_at(x, y)

        if node is not None:
            text += f' · {node.kind.value}'

            if node.growth:
                text += f' stage {node.stage + 1}/{node.growth.stages}'

            if node.remaining is not None:
                text += f' · {node.remaining} left'

        territory = world.territories.at(x, y)

        if territory is not None:
            text += f' · territory of ruler #{territory.owner} ({", ".join(item.value for item in territory.items)})'

        lines = [text]

        if territory is not None:
            stock = ', '.join(f'{item.value} {count}' for item, count in territory.store.items())
            lines.append(f'    store: {stock or "empty"}')

            shown = accounts_at(world, territory)

            if shown:
                accounts = ', '.join(f'#{id} {owed:+.1f}' for id, owed in shown)
                lines.append(f'    accounts: {accounts}')

        for human in world.humans_at(x, y):
            if human.alive:
                carrying = ', '.join(f'{item.value} {count}' for item, count in human.inventory.items())
                lines.append(
                    f'#{human.id} ({HUD._family(human)}) · satiety {human.satiety:.0f} · '
                    f'hydration {human.hydration:.0f} · {human.activity}'
                    f'{HUD._rank(world, human)}'
                )
                lines.append(f'    carrying {carrying or "nothing"} · ambition {human.ambition:.2f} · hardship {human.hardship:.2f} · strength {human.fighting_strength():.2f}')
            else:
                lines.append(f'#{human.id} · dead')

        return lines

    @staticmethod
    def _prices(world):
        if world.institution is None:
            source = 'prices by force'
        else:
            source = f'prices by scarcity, institution since {clock(world.institution.founded_at)}'

        prices = ' · '.join(f'{item.value} {price:.2f}'.rstrip('0').rstrip('.') for item, price in price_list(world).items())

        return f'{source}: {prices}'

    @staticmethod
    def _family(human):
        parts = [human.sex.value]

        if human.child:
            parts.append(f'child of {human.mother}')

        if human.pregnant:
            parts.append('pregnant')

        if human.heir is not None:
            parts.append(f'heir {human.heir}')

        return ', '.join(parts)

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
            return f' · rules {", ".join(item.value for item in territory.items)}'

        if human.guard:
            return f' · guards ruler #{human.employer}'

        if human.employer is not None:
            defiant = ', defiant' if human.defiant else ''

            return f' · works for ruler #{human.employer}{defiant}'

        if human.aspiring:
            return ' · aspiring'

        return ''

    def _text(self, screen, text, position, font=None):
        if not text:
            return

        font = font or self.font

        x, y = position

        # Converted to the screen's format with per-pixel alpha: on some
        # systems the rendered text otherwise comes with an opaque
        # background.
        for color, offset in ((SHADOW_COLOR, 1), (TEXT_COLOR, 0)):
            surface = font.render(text, True, color).convert_alpha()
            screen.blit(surface, (x + offset, y + offset))


def info_sections(world, camera, rain):
    '''
    What the info panel shows, as (title, rows).
    '''
    alive = [h for h in world.humans if h.alive]
    items = HUD._prices(world).split(': ', 1)[1]

    if world.institution is None:
        source = ['by force']
    else:
        source = ['by scarcity', f'institution since {clock(world.institution.founded_at)}']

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
