import pygame

from settings import SCREEN_TITLE


# White and black, like the observer.
MENU_BACKGROUND = (255, 255, 255)
MENU_TEXT_COLOR = (0, 0, 0)
HINT_COLOR = (110, 110, 110)

# Digits a seed may have.
SEED_DIGITS = 9


class Menu:
    '''
    The start screen: the title and the seed to start from, typed in or
    left empty for a random one.
    '''

    def __init__(self):
        self.title_font = pygame.font.Font(None, 56)
        self.font = pygame.font.Font(None, 30)
        self.small_font = pygame.font.Font(None, 22)
        self.seed = ''

    def handle_key(self, event):
        '''
        Returns 'start', 'quit' or None.
        '''
        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            return 'start'

        if event.key == pygame.K_ESCAPE:
            return 'quit'

        if event.key == pygame.K_BACKSPACE:
            self.seed = self.seed[:-1]
        elif event.unicode.isdigit() and len(self.seed) < SEED_DIGITS:
            self.seed += event.unicode

        return None

    @property
    def chosen_seed(self):
        return int(self.seed) if self.seed else None

    def draw(self, screen):
        screen.fill(MENU_BACKGROUND)
        width, height = screen.get_size()

        # A cursor that blinks after the digits.
        cursor = '_' if pygame.time.get_ticks() // 500 % 2 == 0 else ' '
        lines = (
            (self.title_font, SCREEN_TITLE, MENU_TEXT_COLOR, -70),
            (self.font, f'seed: {self.seed or ""}{cursor}', MENU_TEXT_COLOR, 0),
            (self.small_font, 'type a seed, or leave it empty for a random one', HINT_COLOR, 40),
            (self.small_font, 'Enter start · Esc quit', HINT_COLOR, 66),
        )

        for font, text, color, offset in lines:
            surface = font.render(text, True, color).convert_alpha()
            screen.blit(surface, surface.get_rect(center=(width // 2, height // 2 + offset)))
