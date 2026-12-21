import pygame

from settings import TEXT_COLOR


SHADOW_COLOR = (0, 0, 0)
MARGIN = 8
LINE_HEIGHT = 18

CONTROLS = 'WASD move · Shift fast · wheel/+- zoom · Space pause · R rain · N new world · Esc quit'


class HUD:
    def __init__(self):
        self.font = pygame.font.Font(None, 22)

    def draw(self, screen, world, camera, paused, rain, mouse_pos):
        lines = [
            f'seed {world.seed}   time {world.time:.0f}s{"   PAUSED" if paused else ""}'
            f'{"   rain" if rain else ""}   zoom {camera.zoom}x'
            f'   alive {sum(h.alive for h in world.humans)}/{len(world.humans)}',
            *self._describe_tile(world, *camera.screen_to_tile(*mouse_pos))
        ]

        for i, line in enumerate(lines):
            self._text(screen, line, (MARGIN, MARGIN + i * LINE_HEIGHT))

        self._text(screen, CONTROLS, (MARGIN, screen.get_height() - MARGIN - LINE_HEIGHT))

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

        lines = [text]

        for human in world.humans_at(x, y):
            if human.alive:
                carrying = ', '.join(f'{item.value} {count}' for item, count in human.inventory.items())
                lines.append(
                    f'human {human.id} · satiety {human.satiety:.0f} · '
                    f'hydration {human.hydration:.0f} · {human.activity}'
                    f' · carrying {carrying or "nothing"}'
                )
            else:
                lines.append(f'human {human.id} · dead')

        return lines

    def _text(self, screen, text, position):
        if not text:
            return

        x, y = position
        screen.blit(self.font.render(text, True, SHADOW_COLOR), (x + 1, y + 1))
        screen.blit(self.font.render(text, True, TEXT_COLOR), (x, y))
