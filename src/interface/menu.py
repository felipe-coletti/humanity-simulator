import time
from pathlib import Path

import pygame

import storage
from i18n import _ as tr
from settings import SCREEN_TITLE


# White and black, like the observer.
MENU_BACKGROUND = (255, 255, 255)
MENU_TEXT_COLOR = (0, 0, 0)
HINT_COLOR = (110, 110, 110)
ERROR_COLOR = (170, 40, 40)
SELECTED_COLOR = (225, 225, 225)
DISABLED_COLOR = (170, 170, 170)

# Digits a seed may have.
SEED_DIGITS = 9

# Rows of a list shown at once; the list scrolls with the selection.
LIST_ROWS = 8

ROW_HEIGHT = 30

TITLES = {
    'main': SCREEN_TITLE,
    'continue': 'Continue',
    'new': 'New game',
    'create': 'Create a custom map',
    'pause': 'Paused',
    'save': 'Save game',
    'settings': 'Settings',
}

# Volumes change by this, with the arrows or a click.
VOLUME_STEP = 0.1

# Esc goes back to these pages; on main it quits, on pause it resumes.
BACK = {'continue': 'main', 'new': 'main', 'create': 'main', 'save': 'pause'}


def clock(seconds):
    '''
    Seconds as hours, minutes and seconds.
    '''
    seconds = int(seconds)

    return f'{seconds // 3600}:{seconds % 3600 // 60:02d}:{seconds % 60:02d}'


class Item:
    '''
    A line of a menu page: a button, the seed field, or an entry of a
    list (a map or a saved game).
    '''

    def __init__(
        self, label, action, field=False, path=None, listed=False, deletable=False, enabled=True, setting=None
    ):
        self.label = label
        self.action = action
        # The setting it changes, with the arrows or a click.
        self.setting = setting
        self.field = field
        self.path = path
        self.listed = listed
        self.deletable = deletable
        self.enabled = enabled


class Menu:
    '''
    The menus. Main: Continue, New game, Create a custom map, Quit.
    Continue lists the saved games; New game has a seed, typed in or left
    empty for a random one, apart from the maps; Create starts the editor
    on a map of grass, a seed's map or a map. In a game, Esc opens the
    pause menu: Resume, Decoration mode, Save game, Settings, Main menu, Quit. Settings, in
    both: the window, the volumes and the language, changed with the left
    and right arrows or a click, and kept at once. Delete, pressed twice,
    deletes a saved game or a custom map. Mouse or keyboard: arrows and
    Enter, Esc going back.

    handle_event returns what was chosen, or None: ('continue', path),
    ('play', seed, map), ('edit', seed, map), ('save', path or None),
    ('resume',), ('main',), ('settings',) when a setting changed, or
    ('quit',). A map is a path; seed and map both None are a random seed
    or, editing, a map of grass.
    '''

    def __init__(self, scenarios_dir, page='main'):
        self.title_font = pygame.font.Font(None, 56)
        self.heading_font = pygame.font.Font(None, 26)
        self.font = pygame.font.Font(None, 30)
        self.small_font = pygame.font.Font(None, 22)
        self.scenarios_dir = Path(scenarios_dir)
        self.seed = ''
        self.rects = []
        self.settings = storage.load_settings()
        self.back = {}

        # The effect the last event calls for, taken by the game.
        self.sound = None
        self.open(page)

    def open(self, page):
        '''
        Shows another page of the menu.
        '''
        # Settings go back to wherever they were opened from.
        if page == 'settings':
            self.back['settings'] = self.page

        self.page = page
        self.selected = 0
        self.top = 0
        self.error = ''
        self.deleting = None
        self._items = None

    # The maps that come with the game, then the player's own.
    def _maps(self):
        built_in = sorted(self.scenarios_dir.glob('*.json'), key=lambda path: path.stem)

        return [(path, False) for path in built_in] + [(path, True) for path in storage.custom_maps()]

    @property
    def items(self):
        '''
        The items of the page shown.
        '''
        if self._items is None:
            self._items = self._build()

        return self._items

    def _build(self):
        page = self.page

        if page == 'main':
            return [
                Item('Continue', 'page continue', enabled=bool(storage.saves())),
                Item('New game', 'page new'),
                Item('Create a custom map', 'page create'),
                Item('Settings', 'page settings'),
                Item('Quit', 'quit'),
            ]

        if page == 'settings':
            return [
                Item('Screen', 'setting', setting='fullscreen'),
                Item('Window size', 'setting', setting='window', enabled=not self.settings['fullscreen']),
                Item('Volume', 'setting', setting='volume'),
                Item('Effects', 'setting', setting='effects'),
                Item('Music', 'setting', setting='music_on'),
                Item('Music volume', 'setting', setting='music', enabled=self.settings['music_on']),
                Item('Language', 'setting', setting='language'),
            ]

        if page == 'pause':
            return [
                Item('Resume', 'resume'),
                Item('Decoration mode', 'decoration'),
                Item('Save game', 'page save'),
                Item('Settings', 'page settings'),
                Item('Main menu', 'main'),
                Item('Quit', 'quit'),
            ]

        if page == 'continue':
            return [self._save_item(save, 'continue') for save in storage.saves()]

        if page == 'save':
            saves = storage.saves()

            return [Item('New save', 'save new', enabled=len(saves) < storage.LIMIT)] + [
                self._save_item(save, 'save over') for save in saves
            ]

        maps = [
            Item(
                path.stem + ('' if custom else '  ' + tr('(comes with the game)')),
                f'{page} map',
                path=path,
                listed=True,
                deletable=custom,
            )
            for path, custom in self._maps()
        ]

        if page == 'new':
            return [Item('Seed', 'new seed', field=True)] + maps

        return [Item('Map of grass', 'create grass'), Item('Map of a seed', 'create seed', field=True)] + maps

    def _save_item(self, save, action):
        when = time.strftime('%Y-%m-%d %H:%M', time.localtime(save.saved_at))
        label = f'{save.label} · {clock(save.time)} · ' + tr('saved {when}', when=when)

        if not save.readable:
            label += '  ' + tr('(another version)')

        return Item(
            label, action, path=save.path, listed=True, deletable=True, enabled=save.readable or action == 'save over'
        )

    def handle_event(self, event):
        '''
        Takes an event and returns what was chosen, if anything.
        '''
        if event.type == pygame.MOUSEMOTION:
            hovered = self._item_at(event.pos)

            if hovered is not None:
                self._select(hovered)

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            clicked = self._item_at(event.pos)

            if clicked is not None:
                self._select(clicked)
                return self._activate()

        elif event.type == pygame.MOUSEWHEEL:
            self._move(-event.y)

        elif event.type == pygame.KEYDOWN:
            return self._key(event)

        return None

    def _select(self, index):
        if index != self.selected:
            self.selected = index
            self.deleting = None
            self.sound = 'move'

    def _key(self, event):
        if event.key == pygame.K_ESCAPE:
            self.sound = 'back'

            if self.page == 'main':
                return ('quit',)

            if self.page == 'pause':
                return ('resume',)

            self.open(self.back.get('settings', 'main') if self.page == 'settings' else BACK[self.page])
            return None

        if event.key in (pygame.K_LEFT, pygame.K_RIGHT) and self.items and self.items[self.selected].setting:
            return self._change(self.items[self.selected], 1 if event.key == pygame.K_RIGHT else -1)

        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            return self._activate()

        if event.key in (pygame.K_UP, pygame.K_DOWN):
            self._move(1 if event.key == pygame.K_DOWN else -1)
            return None

        if event.key == pygame.K_DELETE:
            self._delete()
            return None

        # Typing a seed goes to the seed field from anywhere on the page.
        fields = [i for i, item in enumerate(self.items) if item.field]

        if not fields:
            return None

        if event.key == pygame.K_BACKSPACE:
            self.seed = self.seed[:-1]
            self._select(fields[0])
        elif event.unicode.isdigit() and len(self.seed) < SEED_DIGITS:
            self.seed += event.unicode
            self._select(fields[0])

        self.error = ''

        return None

    def _delete(self):
        '''
        Deletes the selected saved game or custom map on a second press.
        '''
        if not self.items:
            return

        item = self.items[self.selected]

        if not item.deletable:
            return

        if self.deleting != self.selected:
            self.deleting = self.selected
            self.error = tr('press Delete again to delete {name}', name=item.label.split(' · ')[0])
            return

        storage.delete(item.path)
        self.error = ''
        self.deleting = None
        self._items = None
        self.selected = min(self.selected, max(0, len(self.items) - 1))

    def _move(self, step):
        if self.items:
            self._select(max(0, min(len(self.items) - 1, self.selected + step)))

    def _activate(self):
        if not self.items:
            return None

        item = self.items[self.selected]
        seed = int(self.seed) if self.seed else None
        self.sound = 'choose'

        if not item.enabled:
            if item.action == 'save new':
                self.error = tr(
                    '{limit} games saved: choose one to replace, or delete one with Delete', limit=storage.LIMIT
                )
            elif item.action == 'continue':
                self.error = tr('this game was saved by another version and cannot be opened')

            return None

        if item.setting:
            return self._change(item, 1)

        if item.action.startswith('page '):
            self.open(item.action[5:])
            return None

        if item.action in ('quit', 'resume', 'main'):
            return (item.action,)

        if item.action == 'continue':
            return ('continue', item.path)

        if item.action == 'save new':
            return ('save', None)

        if item.action == 'save over':
            if self.deleting != ('over', self.selected):
                self.deleting = ('over', self.selected)
                self.error = tr('press Enter again to save over this game')
                return None

            return ('save', item.path)

        if item.action == 'new seed':
            return ('play', seed, None)

        if item.action == 'new map':
            return ('play', None, item.path)

        if item.action == 'create grass':
            return ('edit', None, None)

        if item.action == 'create seed':
            if seed is None:
                self.error = tr('type a seed first')
                return None

            return ('edit', seed, None)

        if item.action == 'create map':
            return ('edit', None, item.path)

        return None

    def _change(self, item, step):
        '''
        Changes a setting by a step, keeps it, and tells the game.
        '''
        if not item.enabled:
            return None

        settings = self.settings
        key = item.setting

        if key in ('fullscreen', 'music_on'):
            settings[key] = not settings[key]
        elif key == 'window':
            sizes = [list(size) for size in storage.WINDOW_SIZES]
            settings[key] = sizes[(sizes.index(settings[key]) + step) % len(sizes)]
        elif key == 'language':
            codes = list(storage.LANGUAGES)
            settings[key] = codes[(codes.index(settings[key]) + step) % len(codes)]
        else:
            # A click past full goes back to silence.
            value = round(settings[key] + step * VOLUME_STEP, 2)
            settings[key] = 0.0 if value > 1.0 + 1e-9 and step > 0 else min(1.0, max(0.0, value))

        storage.save_settings(settings)
        self._items = None

        return ('settings',)

    def notice(self, text):
        '''
        Shows a message on the page.
        '''
        self.error = text

    def _item_at(self, position):
        for index, rect in self.rects:
            if rect.collidepoint(position):
                return index

        return None

    def _label(self, item):
        if item.setting:
            value = self.settings[item.setting]

            if item.setting == 'fullscreen':
                shown = tr('Fullscreen') if value else tr('Window')
            elif item.setting == 'music_on':
                shown = tr('On') if value else tr('Off')
            elif item.setting == 'window':
                shown = f'{value[0]} × {value[1]}'
            elif item.setting == 'language':
                shown = storage.LANGUAGES[value]
            else:
                shown = f'{round(value * 100)}%'

            return f'{tr(item.label)}:  < {shown} >'

        if not item.field:
            return tr(item.label)

        cursor = '_' if pygame.time.get_ticks() // 500 % 2 == 0 else ' '

        if self.page == 'new':
            return tr('Seed: {seed}', seed=self.seed + cursor) + (
                '' if self.seed else '  ' + tr('(empty for a random one)')
            )

        return tr('Map of a seed: {seed}', seed=self.seed + cursor)

    def draw(self, screen):
        '''
        Draws the page.
        '''
        screen.fill(MENU_BACKGROUND)
        width, height = screen.get_size()
        items = self.items
        self.rects = []

        self._text(screen, self.title_font, tr(TITLES[self.page]), MENU_TEXT_COLOR, (width // 2, 90))
        y = 170

        # Buttons first, then the list under a heading of its own,
        # scrolled to keep the selection in view.
        buttons = [i for i, item in enumerate(items) if not item.listed]
        listed = [i for i, item in enumerate(items) if item.listed]

        for index in buttons:
            y = self._row(screen, index, items[index], width, y)

        if self.page in ('new', 'create', 'continue', 'save'):
            y += 14
            name = tr('Maps') if self.page in ('new', 'create') else tr('Saved games')
            self._text(
                screen,
                self.heading_font,
                name if listed else tr('{name}: none yet', name=name),
                HINT_COLOR,
                (width // 2, y + ROW_HEIGHT // 2),
            )
            y += ROW_HEIGHT

            if self.selected in listed:
                position = listed.index(self.selected)
                self.top = min(max(self.top, position - LIST_ROWS + 1), position)

            for index in listed[self.top : self.top + LIST_ROWS]:
                y = self._row(screen, index, items[index], width, y)

        if self.page == 'settings':
            hint = tr('click or left and right arrows change · kept at once · Esc back')
        elif self.page == 'main':
            hint = tr('click or arrows and Enter · Delete deletes · Esc quit')
        elif self.page == 'pause':
            hint = tr('click or arrows and Enter · Delete deletes · Esc resume')
        else:
            hint = tr('click or arrows and Enter · Delete deletes · Esc back')
        self._text(screen, self.small_font, self.error, ERROR_COLOR, (width // 2, height - 70))
        self._text(screen, self.small_font, hint, HINT_COLOR, (width // 2, height - 40))

    def _row(self, screen, index, item, width, y):
        rect = pygame.Rect(width // 2 - 300, y, 600, ROW_HEIGHT)

        if index == self.selected:
            pygame.draw.rect(screen, SELECTED_COLOR, rect)

        color = MENU_TEXT_COLOR if item.enabled else DISABLED_COLOR
        self._text(screen, self.font, self._label(item), color, rect.center)
        self.rects.append((index, rect))

        return y + ROW_HEIGHT + 4

    @staticmethod
    def _text(screen, font, text, color, center):
        if not text:
            return

        surface = font.render(text, True, color).convert_alpha()
        screen.blit(surface, surface.get_rect(center=center))
