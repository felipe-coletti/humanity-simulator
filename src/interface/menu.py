from pathlib import Path

import pygame

from settings import SCREEN_TITLE


# White and black, like the observer.
MENU_BACKGROUND = (255, 255, 255)
MENU_TEXT_COLOR = (0, 0, 0)
HINT_COLOR = (110, 110, 110)
ERROR_COLOR = (170, 40, 40)
SELECTED_COLOR = (225, 225, 225)

# Digits a seed may have.
SEED_DIGITS = 9

# Saved maps listed at once; the list scrolls with the selection.
MAP_ROWS = 8

ROW_HEIGHT = 30


class Item:
    '''
    A line of a menu screen: a button, the seed field, or a saved map.
    '''

    def __init__(self, label, action, field=False, map=None):
        self.label = label
        self.action = action
        self.field = field
        self.map = map


class Menu:
    '''
    The menus before a world: the main menu (Play, Create a custom map,
    Quit); Play, with a seed, typed in or left empty for a random one, and
    the maps saved in the editor; and Create, starting the editor on a map
    of grass, on a seed's map or on a saved map. Mouse or keyboard: arrows
    and Enter, Esc going back.

    handle_event returns what was chosen, or None:
      ('play', seed, map) and ('edit', seed, map), map a saved map's
      path, and both seed and map None for a random seed or, editing, a
      map of grass; or ('quit',).
    '''

    def __init__(self, scenarios_dir):
        self.title_font = pygame.font.Font(None, 56)
        self.heading_font = pygame.font.Font(None, 26)
        self.font = pygame.font.Font(None, 30)
        self.small_font = pygame.font.Font(None, 22)
        self.scenarios_dir = Path(scenarios_dir)
        self.page = 'main'
        self.seed = ''
        self.error = ''
        self.selected = 0
        self.top = 0
        self.rects = []

    @property
    def maps(self):
        return sorted(self.scenarios_dir.glob('*.json'), key=lambda path: path.stem)

    @property
    def items(self):
        if self.page == 'main':
            return [
                Item('Play', 'play page'),
                Item('Create a custom map', 'create page'),
                Item('Quit', 'quit')
            ]

        if self.page == 'play':
            return [Item('Seed', 'play seed', field=True)] + [Item(path.stem, 'play map', map=path) for path in self.maps]

        return [
            Item('Map of grass', 'edit grass'),
            Item('Map of a seed', 'edit seed', field=True)
        ] + [Item(path.stem, 'edit map', map=path) for path in self.maps]

    def open(self, page):
        self.page = page
        self.selected = 0
        self.top = 0
        self.error = ''

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            hovered = self._item_at(event.pos)

            if hovered is not None:
                self.selected = hovered

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            clicked = self._item_at(event.pos)

            if clicked is not None:
                self.selected = clicked
                return self._activate()

        elif event.type == pygame.MOUSEWHEEL:
            self._move(-event.y)

        elif event.type == pygame.KEYDOWN:
            return self._key(event)

        return None

    def _key(self, event):
        if event.key == pygame.K_ESCAPE:
            if self.page == 'main':
                return ('quit',)

            self.open('main')
            return None

        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            return self._activate()

        if event.key in (pygame.K_UP, pygame.K_DOWN):
            self._move(1 if event.key == pygame.K_DOWN else -1)
            return None

        # Typing a seed goes to the seed field from anywhere on the page.
        fields = [i for i, item in enumerate(self.items) if item.field]

        if not fields:
            return None

        if event.key == pygame.K_BACKSPACE:
            self.seed = self.seed[:-1]
            self.selected = fields[0]
        elif event.unicode.isdigit() and len(self.seed) < SEED_DIGITS:
            self.seed += event.unicode
            self.selected = fields[0]

        self.error = ''

        return None

    def _move(self, step):
        self.selected = max(0, min(len(self.items) - 1, self.selected + step))

    def _activate(self):
        item = self.items[self.selected]
        seed = int(self.seed) if self.seed else None

        if item.action == 'play page':
            self.open('play')
        elif item.action == 'create page':
            self.open('create')
        elif item.action == 'quit':
            return ('quit',)
        elif item.action == 'play seed':
            return ('play', seed, None)
        elif item.action == 'play map':
            return ('play', None, item.map)
        elif item.action == 'edit grass':
            return ('edit', None, None)
        elif item.action == 'edit seed':
            if seed is None:
                self.error = 'type a seed first'
                return None

            return ('edit', seed, None)
        elif item.action == 'edit map':
            return ('edit', None, item.map)

        return None

    def _item_at(self, position):
        for index, rect in self.rects:
            if rect.collidepoint(position):
                return index

        return None

    def _label(self, item):
        if not item.field:
            return item.label

        cursor = '_' if pygame.time.get_ticks() // 500 % 2 == 0 else ' '

        if self.page == 'play':
            return f'Seed: {self.seed}{cursor}' + ('' if self.seed else '  (empty for a random one)')

        return f'Map of a seed: {self.seed}{cursor}'

    def draw(self, screen):
        screen.fill(MENU_BACKGROUND)
        width, height = screen.get_size()
        items = self.items
        self.rects = []

        title = {'main': SCREEN_TITLE, 'play': 'Play', 'create': 'Create a custom map'}[self.page]
        self._text(screen, self.title_font, title, MENU_TEXT_COLOR, (width // 2, 90))
        y = 170

        # Buttons first, then the saved maps under a heading of their
        # own, scrolled to keep the selection in view.
        buttons = [i for i, item in enumerate(items) if item.map is None]
        maps = [i for i, item in enumerate(items) if item.map is not None]

        for index in buttons:
            y = self._row(screen, index, items[index], width, y)

        if self.page != 'main':
            y += 14
            heading = 'Saved maps' if maps else 'Saved maps: none yet'
            self._text(screen, self.heading_font, heading, HINT_COLOR, (width // 2, y + ROW_HEIGHT // 2))
            y += ROW_HEIGHT

            if self.selected in maps:
                position = maps.index(self.selected)
                self.top = min(max(self.top, position - MAP_ROWS + 1), position)

            for index in maps[self.top:self.top + MAP_ROWS]:
                y = self._row(screen, index, items[index], width, y)

        hint = 'click or arrows and Enter · Esc ' + ('quit' if self.page == 'main' else 'back')
        self._text(screen, self.small_font, self.error, ERROR_COLOR, (width // 2, height - 70))
        self._text(screen, self.small_font, hint, HINT_COLOR, (width // 2, height - 40))

    def _row(self, screen, index, item, width, y):
        rect = pygame.Rect(width // 2 - 200, y, 400, ROW_HEIGHT)

        if index == self.selected:
            pygame.draw.rect(screen, SELECTED_COLOR, rect)

        self._text(screen, self.font, self._label(item), MENU_TEXT_COLOR, rect.center)
        self.rects.append((index, rect))

        return y + ROW_HEIGHT + 4

    @staticmethod
    def _text(screen, font, text, color, center):
        if not text:
            return

        surface = font.render(text, True, color).convert_alpha()
        screen.blit(surface, surface.get_rect(center=center))
