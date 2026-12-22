import pygame

from simulation.world.history import clock

from settings import TEXT_COLOR


SHADOW_COLOR = (0, 0, 0)
BACKING_COLOR = (0, 0, 0, 120)
MARGIN = 8
LINE_HEIGHT = 18
WIDTH = 380

# Below the HUD's five fixed lines; above its line of controls.
TOP = MARGIN + 5 * LINE_HEIGHT + MARGIN
BOTTOM = MARGIN + LINE_HEIGHT + MARGIN

TITLE = 'History (H to close, wheel to scroll)'


class HistoryPanel:
    '''
    A column on the right with the world's history, the latest at the
    bottom.
    '''

    def __init__(self):
        self.font = pygame.font.Font(None, 20)
        self.open = False

        # Rows scrolled back from the latest.
        self.scroll = 0

    def toggle(self):
        self.open = not self.open
        self.scroll = 0

    def scroll_by(self, rows):
        self.scroll = max(0, self.scroll + rows)

    def draw(self, screen, history):
        if not self.open:
            return

        x = screen.get_width() - MARGIN - WIDTH
        height = screen.get_height() - TOP - BOTTOM
        backing = pygame.Surface((WIDTH, height), pygame.SRCALPHA)
        backing.fill(BACKING_COLOR)
        screen.blit(backing, (x, TOP))

        self._text(screen, TITLE, (x + MARGIN, TOP + MARGIN))

        rows = []

        for time, text in history.lines:
            rows += self._wrap(f'{clock(time)}  {text}', WIDTH - 2 * MARGIN)

        fits = (height - 3 * MARGIN - LINE_HEIGHT) // LINE_HEIGHT
        self.scroll = min(self.scroll, max(0, len(rows) - fits))
        end = len(rows) - self.scroll
        shown = rows[max(0, end - fits):end]

        if not shown:
            shown = ['Nothing has happened yet.']

        top = TOP + 2 * MARGIN + LINE_HEIGHT

        for i, row in enumerate(shown):
            self._text(screen, row, (x + MARGIN, top + i * LINE_HEIGHT))

    def _wrap(self, text, width):
        '''
        Splits the text into rows that fit the width; continuation rows
        are indented.
        '''
        rows, row = [], ''

        for word in text.split(' '):
            candidate = f'{row} {word}' if row else word

            if row and self.font.size(candidate)[0] > width:
                rows.append(row)
                row = f'      {word}'
            else:
                row = candidate

        rows.append(row)

        return rows

    def _text(self, screen, text, position):
        x, y = position

        for color, offset in ((SHADOW_COLOR, 1), (TEXT_COLOR, 0)):
            surface = self.font.render(text, True, color).convert_alpha()
            screen.blit(surface, (x + offset, y + offset))
