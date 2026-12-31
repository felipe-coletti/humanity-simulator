import pygame

from i18n import _ as tr
from rendering.territories import COLORS
from settings import TEXT_COLOR
from simulation.world.history import LABEL, clock


SHADOW_COLOR = (0, 0, 0)
BACKING_COLOR = (0, 0, 0, 120)
MARGIN = 8
LINE_HEIGHT = 18
WIDTH = 380

# Below the HUD's top line; above its line of controls.
TOP = MARGIN + LINE_HEIGHT + MARGIN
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
        self._rows = {}

    def toggle(self):
        '''
        Opens or closes the panel.
        '''
        self.open = not self.open
        self.scroll = 0

    def scroll_by(self, rows):
        '''
        Scrolls the history by that many rows.
        '''
        self.scroll = max(0, self.scroll + rows)

    def draw(self, screen, history):
        '''
        Draws the history, the latest at the bottom.
        '''
        if not self.open:
            return

        x = screen.get_width() - MARGIN - WIDTH
        height = screen.get_height() - TOP - BOTTOM
        backing = pygame.Surface((WIDTH, height), pygame.SRCALPHA)
        backing.fill(BACKING_COLOR)
        screen.blit(backing, (x, TOP))

        self._text(screen, tr(TITLE), (x + MARGIN, TOP + MARGIN))

        rows = []

        for line in history.lines:
            rows += self._wrap(f'{clock(line.time)}  {line.text}', WIDTH - 2 * MARGIN, line.territories)

        fits = (height - 3 * MARGIN - LINE_HEIGHT) // LINE_HEIGHT
        self.scroll = min(self.scroll, max(0, len(rows) - fits))
        end = len(rows) - self.scroll
        shown = rows[max(0, end - fits) : end]

        if not shown:
            shown = [(((tr('Nothing has happened yet.'), TEXT_COLOR),),)]

        top = TOP + 2 * MARGIN + LINE_HEIGHT

        for i, row in enumerate(shown):
            screen.blit(self._row(row), (x + MARGIN, top + i * LINE_HEIGHT))

    def _wrap(self, text, width, territories):
        '''
        Splits the text into rows of words that fit the width, each word
        with its color: a human's number takes the color of the
        territory it belonged to. Continuation rows are indented.
        '''
        rows, row, used = [], [], 0
        space = self.font.size(' ')[0]

        for word in text.split(' '):
            size = self.font.size(word)[0]

            if row and used + space + size > width:
                rows.append(tuple(row))
                row, used = [(('     ', TEXT_COLOR),)], self.font.size('     ')[0]

            row.append(self._pieces(word, territories))
            used += (space if used else 0) + size

        rows.append(tuple(row))

        return rows

    @staticmethod
    def _pieces(word, territories):
        '''
        The word in colored pieces: only a human's number or name is
        colored, not the punctuation around it.
        '''
        match = LABEL.search(word)
        territory = territories.get(match.group(0)) if match else None

        if territory is None:
            return ((word, TEXT_COLOR),)

        start, end = match.span()
        pieces = (
            (word[:start], TEXT_COLOR),
            (word[start:end], COLORS[territory % len(COLORS)]),
            (word[end:], TEXT_COLOR),
        )

        return tuple(piece for piece in pieces if piece[0])

    def _row(self, row):
        '''
        The row drawn once and kept: the same rows come back every frame.
        '''
        if row not in self._rows:
            space = self.font.size(' ')[0]
            words = [''.join(piece for piece, _ in word) for word in row]
            width = sum(self.font.size(word)[0] for word in words) + space * len(row) + 1
            surface = pygame.Surface((width, LINE_HEIGHT), pygame.SRCALPHA)
            x = 0

            for word in row:
                for piece, color in word:
                    for shade, offset in ((SHADOW_COLOR, 1), (color, 0)):
                        surface.blit(self.font.render(piece, True, shade), (x + offset, offset))

                    x += self.font.size(piece)[0]

                x += space

            self._rows[row] = surface.convert_alpha()

        return self._rows[row]

    def _text(self, screen, text, position):
        x, y = position

        for color, offset in ((SHADOW_COLOR, 1), (TEXT_COLOR, 0)):
            surface = self.font.render(text, True, color).convert_alpha()
            screen.blit(surface, (x + offset, y + offset))
