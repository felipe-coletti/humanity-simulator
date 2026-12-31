import pygame

from i18n import _ as tr
from interface.hud import info_sections
from settings import TEXT_COLOR


SHADOW_COLOR = (0, 0, 0)
TITLE_COLOR = (200, 200, 200)
BACKING_COLOR = (0, 0, 0, 120)
MARGIN = 8
LINE_HEIGHT = 18
WIDTH = 300

# Below the HUD's top line; above its line of controls.
TOP = MARGIN + LINE_HEIGHT + MARGIN
BOTTOM = MARGIN + LINE_HEIGHT + MARGIN

TITLE = 'Info (I to close)'


class InfoPanel:
    '''
    A column on the left with the state of the world, in sections.
    '''

    def __init__(self):
        self.font = pygame.font.Font(None, 20)
        self.open = False

    def toggle(self):
        '''
        Opens or closes the panel.
        '''
        self.open = not self.open

    def draw(self, screen, world, camera, rain):
        '''
        Draws what is known of the human in focus or of the world.
        '''
        if not self.open:
            return

        height = screen.get_height() - TOP - BOTTOM
        backing = pygame.Surface((WIDTH, height), pygame.SRCALPHA)
        backing.fill(BACKING_COLOR)
        screen.blit(backing, (MARGIN, TOP))

        x = 2 * MARGIN
        y = TOP + MARGIN
        self._text(screen, tr(TITLE), (x, y))

        for title, rows in info_sections(world, camera, rain):
            y += LINE_HEIGHT + MARGIN // 2
            self._text(screen, title, (x, y), TITLE_COLOR)

            for row in rows:
                y += LINE_HEIGHT
                self._text(screen, row, (x + MARGIN, y))

    def _text(self, screen, text, position, color=TEXT_COLOR):
        x, y = position

        for shade, offset in ((SHADOW_COLOR, 1), (color, 0)):
            surface = self.font.render(text, True, shade).convert_alpha()
            screen.blit(surface, (x + offset, y + offset))
