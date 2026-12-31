import random

import pygame

import storage
from i18n import _ as tr
from settings import TEXT_COLOR
from simulation.agents.common import STRENGTH_RANGE, Sex
from simulation.world import ResourceKind, Terrain
from simulation.world.scenario import NAME_LIMIT as HUMAN_NAME_LIMIT
from simulation.world.scenario import erase, name_human, paint, place, place_human, remove_human, save


PANEL_COLOR = (0, 0, 0, 170)
HINT_COLOR = (170, 170, 160)
ERROR_COLOR = (230, 110, 100)

# Tools, by the number key that picks them: (name, terrain, resource,
# ripe). Neither terrain nor resource: 9 places humans, 0 erases.
TOOLS = {
    pygame.K_1: ('grass', Terrain.GRASS, None, True),
    pygame.K_2: ('dirt', Terrain.DIRT, None, True),
    pygame.K_3: ('water', Terrain.WATER, None, True),
    pygame.K_4: ('tree', None, ResourceKind.TREE, True),
    pygame.K_5: ('stone', None, ResourceKind.STONE, True),
    pygame.K_6: ('green wheat', None, ResourceKind.WHEAT, False),
    pygame.K_7: ('ripe wheat', None, ResourceKind.WHEAT, True),
    pygame.K_8: ('flower', None, ResourceKind.FLOWER, True),
    pygame.K_9: ('human', None, None, True),
    pygame.K_0: ('eraser', None, None, True),
}

# Brush widths, in tiles, cycled with B. Humans are placed one at a time.
BRUSHES = (1, 3, 5)

# Step for ambition and strength, with J/K and N/M.
ATTRIBUTE_STEP = 0.05

NAME_LIMIT = 32


class Editor:
    '''
    The map editor: paints terrain, places resources and humans, edits
    each human's sex, ambition and strength, and saves the map as a
    scenario or plays it.
    '''

    def __init__(self, world, scenarios_dir, generated=None, name=''):
        self.world = world
        self.scenarios_dir = scenarios_dir

        # How many humans the seed placed, when started from a seed.
        self.generated = generated

        self.tool = pygame.K_1
        self.brush = 0
        self.selected = None
        self.rng = random.Random()

        # The name typed to save, while saving.
        self.naming = None
        self.name = name
        self.message = ''

        # The display name typed for the selected human, while typing.
        self.labeling = None

        self.font = pygame.font.Font(None, 22)
        self.held = False

    def handle_event(self, event, camera):
        '''
        Returns 'play', 'menu' or None.
        '''
        if event.type == pygame.KEYDOWN and self.naming is not None:
            return self._type_name(event)

        if event.type == pygame.KEYDOWN and self.labeling is not None:
            return self._type_label(event)

        if event.type == pygame.KEYDOWN:
            return self._key(event)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button in (1, 3):
            self.held = event.button
            self._use(camera.screen_to_tile(*event.pos), erasing=event.button == 3, click=True)

        elif event.type == pygame.MOUSEBUTTONUP:
            self.held = False

        elif event.type == pygame.MOUSEMOTION and self.held:
            self._use(camera.screen_to_tile(*event.pos), erasing=self.held == 3, click=False)

        return None

    def _key(self, event):
        ctrl = event.mod & pygame.KMOD_CTRL

        if event.key == pygame.K_ESCAPE:
            return 'menu'

        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            return 'play'

        if ctrl and event.key == pygame.K_s:
            self.naming = self.name
            self.message = ''
        elif event.key in TOOLS:
            self.tool = event.key
        elif event.key == pygame.K_b:
            self.brush = (self.brush + 1) % len(BRUSHES)
        elif self.selected is not None:
            self._edit_human(event.key)

        return None

    def _edit_human(self, key):
        human = self.selected

        if key == pygame.K_x:
            human.sex = Sex.MALE if human.sex is Sex.FEMALE else Sex.FEMALE
        elif key in (pygame.K_j, pygame.K_k):
            step = ATTRIBUTE_STEP if key == pygame.K_k else -ATTRIBUTE_STEP
            human.ambition = round(min(1.0, max(0.0, human.ambition + step)), 4)
        elif key in (pygame.K_n, pygame.K_m):
            step = ATTRIBUTE_STEP if key == pygame.K_m else -ATTRIBUTE_STEP
            human.strength = round(min(STRENGTH_RANGE[1], max(STRENGTH_RANGE[0], human.strength + step)), 4)
        elif key in (pygame.K_DELETE, pygame.K_BACKSPACE):
            remove_human(self.world, human)
            self.selected = None
        elif key == pygame.K_t:
            self.labeling = human.display_name or ''
            self.message = ''

    @property
    def typing(self):
        '''
        Whether a name is being typed.
        '''
        return self.naming is not None or self.labeling is not None

    def _type_label(self, event):
        if event.key == pygame.K_ESCAPE:
            self.labeling = None
            self.message = ''
        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            refused = name_human(self.world, self.selected, self.labeling)

            if refused is None:
                self.labeling = None
                self.message = ''
            else:
                self.message = str(refused)
        elif event.key == pygame.K_BACKSPACE:
            self.labeling = self.labeling[:-1]
        elif (
            event.unicode
            and (event.unicode.isalnum() or event.unicode in '#-')
            and len(self.labeling) < HUMAN_NAME_LIMIT
        ):
            self.labeling += event.unicode

        return None

    def _type_name(self, event):
        if event.key == pygame.K_ESCAPE:
            self.naming = None
        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and self.naming.isdigit():
            # A name of digits only would read as a seed in the menu.
            self.message = tr('a name needs a letter: digits alone are a seed')
        elif (
            event.key in (pygame.K_RETURN, pygame.K_KP_ENTER)
            and self.naming
            and not storage.room_for(self.scenarios_dir, self.naming, '.json')
        ):
            self.message = tr(
                '{limit} maps saved: save over one of them, or delete one in Create a custom map', limit=storage.LIMIT
            )
        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and self.naming:
            self.name = self.naming
            self.naming = None
            save(self.world, self.scenarios_dir / f'{self.name}.json', self.generated)
            self.message = tr('saved as {name}', name=self.name)
        elif event.key == pygame.K_BACKSPACE:
            self.naming = self.naming[:-1]
        elif event.unicode and (event.unicode.isalnum() or event.unicode in '-_') and len(self.naming) < NAME_LIMIT:
            self.naming += event.unicode.lower()

        return None

    def _use(self, tile, erasing, click):
        name, terrain, resource, ripe = TOOLS[self.tool]
        x, y = tile

        if not self.world.in_bounds(x, y):
            return

        if name == 'human' and not erasing:
            if click:
                self._human_at(x, y)
            return

        reach = BRUSHES[self.brush] // 2

        for tx in range(x - reach, x + reach + 1):
            for ty in range(y - reach, y + reach + 1):
                if not self.world.in_bounds(tx, ty):
                    continue

                if erasing or name == 'eraser':
                    erase(self.world, tx, ty)
                elif terrain is not None:
                    paint(self.world, tx, ty, terrain)
                else:
                    place(self.world, resource, tx, ty, ripe)

        if self.selected is not None and self.selected not in self.world.humans:
            self.selected = None

    def _human_at(self, x, y):
        '''
        Selects the human on the tile or, with none, places one there.
        '''
        standing = [human for human in self.world.humans if human.tile == (x, y)]

        if standing:
            self.selected = standing[0]
        else:
            self.selected = place_human(self.world, x, y, self.rng) or self.selected

    @property
    def focus(self):
        '''
        The number of the selected human, if any.
        '''
        return self.selected.id if self.selected is not None else None

    def draw(self, screen):
        '''
        Draws the editor's lines over the map.
        '''
        name = tr(TOOLS[self.tool][0])
        world = self.world
        seed = tr('seed {seed}', seed=world.seed)

        if self.generated is not None:
            seed += ' ' + tr('(map of the seed, {count} humans placed)', count=self.generated)
        lines = [
            (tr('Map editor · {seed}', seed=seed), TEXT_COLOR),
            (
                tr(
                    'tool: {tool} · brush {brush} · {humans} humans · {resources} resources',
                    tool=name,
                    brush=BRUSHES[self.brush],
                    humans=len(world.humans),
                    resources=len(world.resources),
                ),
                TEXT_COLOR,
            ),
            (
                tr('1 grass 2 dirt 3 water 4 tree 5 stone 6 green wheat 7 ripe wheat 8 flower 9 human 0 eraser'),
                HINT_COLOR,
            ),
            (
                tr(
                    'left click paints · right click erases · B brush · WASD move · Ctrl+S save · Enter play · Esc menu'
                ),
                HINT_COLOR,
            ),
        ]

        if self.selected is not None:
            human = self.selected
            lines.append(
                (
                    tr(
                        'human {id}: {sex} · ambition {ambition} · strength {strength}',
                        id=world.label(human.id),
                        sex=human.sex.value,
                        ambition=f'{human.ambition:.2f}',
                        strength=f'{human.strength:.2f}',
                    ),
                    TEXT_COLOR,
                )
            )
            lines.append((tr('X sex · J/K ambition · N/M strength · T name · Delete remove'), HINT_COLOR))

        if self.labeling is not None:
            cursor = '_' if pygame.time.get_ticks() // 500 % 2 == 0 else ' '
            lines.append(
                (
                    tr('name: {name}  (Enter keep · empty shows the number · Esc cancel)', name=self.labeling + cursor),
                    TEXT_COLOR,
                )
            )

            if self.message:
                lines.append((self.message, ERROR_COLOR))

        if self.naming is not None and self.message:
            lines.append((self.message, ERROR_COLOR))

        if self.naming is not None:
            cursor = '_' if pygame.time.get_ticks() // 500 % 2 == 0 else ' '
            lines.append((tr('save as: {name}  (Enter save · Esc cancel)', name=self.naming + cursor), TEXT_COLOR))
        elif self.message and self.labeling is None:
            lines.append((self.message, HINT_COLOR))

        if not world.resources or not world.humans:
            lines.append((tr('the map has no humans or no resources yet'), ERROR_COLOR))

        surfaces = [self.font.render(text, True, color).convert_alpha() for text, color in lines]
        width = max(surface.get_width() for surface in surfaces) + 16
        height = sum(surface.get_height() + 4 for surface in surfaces) + 12
        panel = pygame.Surface((width, height), pygame.SRCALPHA)
        panel.fill(PANEL_COLOR)
        screen.blit(panel, (8, 8))
        y = 14

        for surface in surfaces:
            screen.blit(surface, (16, y))
            y += surface.get_height() + 4
