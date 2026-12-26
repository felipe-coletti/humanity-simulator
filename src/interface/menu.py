from pathlib import Path

import pygame

from settings import SCREEN_TITLE


# White and black, like the observer.
MENU_BACKGROUND = (255, 255, 255)
MENU_TEXT_COLOR = (0, 0, 0)
HINT_COLOR = (110, 110, 110)
ERROR_COLOR = (170, 40, 40)

# Digits a seed may have, and characters a scenario's name.
SEED_DIGITS = 9
TEXT_LIMIT = 32


class Menu:
    '''
    The start screen: the title and the seed to start from, typed in or
    left empty for a random one, or the name of a scenario: a map made in
    the editor, from the scenarios folder. Tab opens the editor on the
    same choice, an empty one giving a map of grass.
    '''

    def __init__(self, scenarios_dir):
        self.title_font = pygame.font.Font(None, 56)
        self.font = pygame.font.Font(None, 30)
        self.small_font = pygame.font.Font(None, 22)
        self.scenarios_dir = Path(scenarios_dir)
        self.text = ''
        self.error = ''

    @property
    def scenarios(self):
        return sorted(path.stem for path in self.scenarios_dir.glob('*.json'))

    def handle_key(self, event):
        '''
        Returns 'start', 'edit', 'quit' or None.
        '''
        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_TAB):
            if self.text and not self.text.isdigit() and self.text not in self.scenarios:
                self.error = f'no scenario named {self.text}'
                return None

            return 'edit' if event.key == pygame.K_TAB else 'start'

        if event.key == pygame.K_ESCAPE:
            return 'quit'

        self.error = ''

        if event.key == pygame.K_BACKSPACE:
            self.text = self.text[:-1]
        elif event.unicode and (event.unicode.isalnum() or event.unicode in '-_'):
            text = self.text + event.unicode.lower()

            # A seed has at most SEED_DIGITS digits.
            if len(text) <= (SEED_DIGITS if text.isdigit() else TEXT_LIMIT):
                self.text = text

        return None

    @property
    def chosen_seed(self):
        if self.text.isdigit():
            return int(self.text)

        return None

    @property
    def chosen_scenario(self):
        if self.text and not self.text.isdigit():
            return self.scenarios_dir / f'{self.text}.json'

        return None

    def draw(self, screen):
        screen.fill(MENU_BACKGROUND)
        width, height = screen.get_size()

        # A cursor that blinks after the digits.
        cursor = '_' if pygame.time.get_ticks() // 500 % 2 == 0 else ' '
        scenarios = ', '.join(self.scenarios) or 'none'
        lines = (
            (self.title_font, SCREEN_TITLE, MENU_TEXT_COLOR, -70),
            (self.font, f'seed or scenario: {self.text}{cursor}', MENU_TEXT_COLOR, 0),
            (self.small_font, 'type a seed, leave it empty for a random one, or type a scenario', HINT_COLOR, 40),
            (self.small_font, f'scenarios: {scenarios}', HINT_COLOR, 62),
            (self.small_font, self.error, ERROR_COLOR, 84),
            (self.small_font, 'Enter start · Tab edit the map (empty: a map of grass) · Esc quit', HINT_COLOR, 110),
        )

        for font, text, color, offset in lines:
            if not text:
                continue

            surface = font.render(text, True, color).convert_alpha()
            screen.blit(surface, surface.get_rect(center=(width // 2, height // 2 + offset)))
