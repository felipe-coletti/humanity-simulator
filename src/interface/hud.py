import pygame

from simulation.humanity.economy.credit import accounts_at, debtors
from simulation.humanity.economy.prices import price_list

from settings import TEXT_COLOR


SHADOW_COLOR = (0, 0, 0)
MARGIN = 8
LINE_HEIGHT = 18

PAUSED = 'Paused'

CONTROLS = 'WASD move · Shift fast · wheel/+- zoom · Space pause · H history · R rain · N new world · Esc quit'


class HUD:
    def __init__(self):
        self.font = pygame.font.Font(None, 22)

    def draw(self, screen, world, camera, paused, rain, mouse_pos):
        lines = [
            f'seed {world.seed}   time {world.time:.0f}s'
            f'{"   rain" if rain else ""}   zoom {camera.zoom}x'
            f'   alive {sum(h.alive for h in world.humans)}/{len(world.humans)}'
            f'   territories {len(world.territories)}'
            f'   workers {sum(h.alive and h.employer is not None for h in world.humans)}'
            f'   trades {world.trades}'
            f'   births {world.births}',
            self._prices(world),
            self._society(world),
            self._disobedience(world),
            self._credit(world),
            *self._describe_tile(world, *camera.screen_to_tile(*mouse_pos))
        ]

        for i, line in enumerate(lines):
            self._text(screen, line, (MARGIN, MARGIN + i * LINE_HEIGHT))

        self._text(screen, CONTROLS, (MARGIN, screen.get_height() - MARGIN - LINE_HEIGHT))

        if paused:
            width = self.font.size(PAUSED)[0]
            self._text(screen, PAUSED, (screen.get_width() - MARGIN - width, MARGIN))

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
            text += f' · territory of human {territory.owner} ({", ".join(item.value for item in territory.items)})'

        lines = [text]

        if territory is not None:
            stock = ', '.join(f'{item.value} {count}' for item, count in territory.store.items())
            lines.append(f'    store: {stock or "empty"}')

            shown = accounts_at(world, territory)

            if shown:
                accounts = ', '.join(f'human {id} {owed:+.1f}' for id, owed in shown)
                lines.append(f'    accounts: {accounts}')

        for human in world.humans_at(x, y):
            if human.alive:
                carrying = ', '.join(f'{item.value} {count}' for item, count in human.inventory.items())
                lines.append(
                    f'human {human.id} ({HUD._family(human)}) · satiety {human.satiety:.0f} · '
                    f'hydration {human.hydration:.0f} · {human.activity}'
                    f'{HUD._rank(world, human)}'
                )
                lines.append(f'    carrying {carrying or "nothing"} · ambition {human.ambition:.2f} · hardship {human.hardship:.2f} · strength {human.fighting_strength():.2f}')
            else:
                lines.append(f'human {human.id} · dead')

        return lines

    @staticmethod
    def _prices(world):
        if world.institution is None:
            source = 'prices by force'
        else:
            source = f'prices by scarcity (institution since {world.institution.founded_at:.0f}s)'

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
        keeper = 'per store' if world.financial is None else f'by the institution since {world.financial:.0f}s'

        return f'credit {keeper} · debtors {debtors(world)} · defaults {world.defaults}'

    @staticmethod
    def _society(world):
        monopoly = 'no bread monopoly' if world.bread_monopoly is None else f'bread monopoly since {world.bread_monopoly:.0f}s'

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
            return f' · guards human {human.employer}'

        if human.employer is not None:
            defiant = ', defiant' if human.defiant else ''

            return f' · works for human {human.employer}{defiant}'

        if human.aspiring:
            return ' · aspiring'

        return ''

    def _text(self, screen, text, position):
        if not text:
            return

        x, y = position

        # Converted to the screen's format with per-pixel alpha: on some
        # systems the rendered text otherwise comes with an opaque
        # background.
        for color, offset in ((SHADOW_COLOR, 1), (TEXT_COLOR, 0)):
            surface = self.font.render(text, True, color).convert_alpha()
            screen.blit(surface, (x + offset, y + offset))
