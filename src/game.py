import os
import random
import time

import pygame

import storage
from audio import Audio
from i18n import _ as tr
from i18n import set_language
from interface.editor import Editor
from interface.history_panel import HistoryPanel
from interface.hud import HUD
from interface.info_panel import InfoPanel
from interface.menu import Menu
from interface.observer import Observer
from rendering.camera import Camera
from rendering.rain import Rain
from rendering.sprites import Sprites
from rendering.world_renderer import WorldRenderer
from settings import (
    BACKGROUND_COLOR,
    FPS,
    HUMAN_COUNT,
    MAX_DT,
    SCENARIOS_DIR,
    SCREEN_TITLE,
    TILE_SIZE,
    WORLD_HEIGHT,
    WORLD_SEED,
    WORLD_WIDTH,
)
from simulation.mindsets.christmas import CHRISTMAS as CHRISTMAS_MINDSET
from simulation.mindsets.christmas import is_christmas
from simulation.world import generate_world
from simulation.world.history import History
from simulation.world.scenario import blank, build, capture, generate_scenario, load


ZOOM_IN_KEYS = (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS)
ZOOM_OUT_KEYS = (pygame.K_MINUS, pygame.K_KP_MINUS)

# Christmas whatever the date, to try it: HUMANITY_SIMULATOR_CHRISTMAS=1.
CHRISTMAS = os.environ.get('HUMANITY_SIMULATOR_CHRISTMAS') == '1'
# Seconds the decoration mode lets an empty world show before it starts
# another.
EMPTY_WAIT = 5.0


class Game:
    '''
    The window, the loop and what is on screen: the menus, the editor or a world.
    '''

    def __init__(self, seed=WORLD_SEED):
        pygame.display.set_caption(SCREEN_TITLE)
        self.camera = None
        self._apply_display()
        self.audio = Audio()
        self.audio.apply(storage.load_settings())
        set_language(storage.load_settings()['language'])

        self.clock = pygame.time.Clock()
        self.running = True
        self.paused = False
        # The world alone, whole, with no panels or observer: see
        # toggle_decoration.
        self.decoration = False
        self._empty_for = 0.0

        self.sprites = Sprites()
        self.renderer = WorldRenderer(self.sprites)
        self.rain = Rain(len(self.sprites.rain))
        self.hud = HUD()
        self.history_panel = HistoryPanel()
        self.info_panel = InfoPanel()

        # The game starts at the menu, where the seed is chosen.
        self.menu = Menu(SCENARIOS_DIR)
        self.editor = None
        self.world = None

        if seed is not None:
            self.new_world(seed)

    def new_world(self, seed=None, scenario=None, world=None):
        '''
        Starts playing a world: a saved one, a scenario or a seed.
        '''
        self.menu = None
        self.editor = None

        if world is not None:
            self.world = world
        elif scenario is not None:
            self.world = generate_scenario(scenario)
        else:
            self.world = generate_world(WORLD_WIDTH, WORLD_HEIGHT, seed, HUMAN_COUNT)

        self.history = History()
        self._empty_for = 0.0
        self._watch()

    def toggle_decoration(self, on=None):
        '''
        The decoration mode shows the whole world, without the panels,
        the clock, the observer or the mouse, and when the world is left
        empty starts another from a random seed.
        '''
        self.decoration = not self.decoration if on is None else on
        self.focus = None
        pygame.mouse.set_visible(not self.decoration)

    def open_editor(self, seed=None, scenario=None):
        '''
        The editor on a scenario, on the map of a seed, or on a map of
        grass with a random seed for its draws.
        '''
        self.menu = None

        if scenario is not None:
            data = load(scenario)
            world, generated, name = build(data), data.get('generated'), scenario.stem
        elif seed is not None:
            world, generated, name = generate_world(WORLD_WIDTH, WORLD_HEIGHT, seed, HUMAN_COUNT), HUMAN_COUNT, ''
        else:
            world, generated, name = blank(WORLD_WIDTH, WORLD_HEIGHT, random.randrange(2**32)), None, ''

        self.world = world
        # A map that comes with the game is saved as a map of the
        # player's own.
        self.editor = Editor(world, storage.maps_dir(), generated, name)
        self._watch()

    def play_editor(self):
        '''
        Plays the map being edited, as it would be saved.
        '''
        editor = self.editor
        world = build(capture(editor.world, editor.generated))
        world.scenario = editor.name or None
        self.new_world(world=world)

    def _watch(self):
        # Id of the human the player clicked on, outlined in white.
        self.focus = None
        self.observer = Observer(self.world.width * TILE_SIZE / 2, self.world.height * TILE_SIZE / 2)

    def run(self):
        '''
        Plays until the player quits.
        '''
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000, MAX_DT)

            self.handle_events()
            self.update(dt)
            self.draw()

    def handle_events(self):
        '''
        Takes what the player and the system did since the last frame.
        '''
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif self.menu is not None:
                menu = self.menu
                choice = menu.handle_event(event)

                if menu.sound:
                    self.audio.play(menu.sound)
                    menu.sound = None

                if choice is None:
                    continue

                self._choose(choice)

            elif self.editor is not None:
                if event.type == pygame.MOUSEWHEEL:
                    self.camera.change_zoom(1 if event.y > 0 else -1)
                    continue

                if (
                    event.type == pygame.KEYDOWN
                    and event.key in ZOOM_IN_KEYS + ZOOM_OUT_KEYS
                    and not self.editor.typing
                ):
                    self.camera.change_zoom(1 if event.key in ZOOM_IN_KEYS else -1)
                    continue

                action = self.editor.handle_event(event, self.camera)

                if action == 'play':
                    self.play_editor()
                elif action == 'menu':
                    self.editor = None
                    self.world = None
                    self.menu = Menu(SCENARIOS_DIR)

            elif self.decoration:
                # Only the mode's own keys, pause and quitting work.
                if event.type == pygame.KEYDOWN and event.key in (pygame.K_TAB, pygame.K_ESCAPE):
                    self.toggle_decoration(False)
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    self.paused = not self.paused

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._click(event.pos)

            elif event.type == pygame.MOUSEWHEEL:
                # With the history open, the wheel scrolls it.
                if self.history_panel.open:
                    self.history_panel.scroll_by(event.y)
                else:
                    self.camera.change_zoom(1 if event.y > 0 else -1)

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    # The world waits behind the pause menu.
                    self.menu = Menu(SCENARIOS_DIR, page='pause')
                elif event.key == pygame.K_SPACE:
                    self.paused = not self.paused
                elif event.key == pygame.K_i:
                    self.info_panel.toggle()
                elif event.key == pygame.K_h:
                    self.history_panel.toggle()
                elif event.key == pygame.K_r:
                    self.rain.toggle(self.world)
                elif event.key == pygame.K_TAB:
                    self.toggle_decoration(True)
                elif event.key in ZOOM_IN_KEYS:
                    self.camera.change_zoom(1)
                elif event.key in ZOOM_OUT_KEYS:
                    self.camera.change_zoom(-1)

    def _apply_display(self):
        '''
        Opens the window as the settings say: full screen at the
        display's own size, or a window of the chosen size.
        '''
        settings = storage.load_settings()
        self._display = (settings['fullscreen'], settings['window'])

        if settings['fullscreen']:
            self.window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.window = pygame.display.set_mode(tuple(settings['window']))

        # Everything is drawn on this opaque frame and copied to the
        # window once: on some systems the window keeps its own alpha,
        # and text or sprites blitted onto it straight lose their
        # transparency.
        self.screen = pygame.Surface(self.window.get_size())

        # A new camera for the new size, keeping the zoom.
        zoom = self.camera.zoom if self.camera is not None else None
        self.camera = Camera(self.screen.get_size())

        if zoom is not None:
            self.camera.zoom = zoom

    def _choose(self, choice):
        what = choice[0]

        if what == 'settings':
            screen = storage.load_settings()
            self.audio.apply(screen)
            set_language(screen['language'])

            if (screen['fullscreen'], screen['window']) != self._display:
                self._apply_display()

            return

        if what == 'play':
            self.new_world(*choice[1:])
        elif what == 'edit':
            self.open_editor(*choice[1:])
        elif what == 'continue':
            self._continue(choice[1])
        elif what == 'save':
            self._save(choice[1])
        elif what == 'resume':
            self.menu = None
        elif what == 'decoration':
            self.menu = None
            self.toggle_decoration(True)
        elif what == 'main':
            self.toggle_decoration(False)
            self.world = None
            self.menu = Menu(SCENARIOS_DIR)
        elif what == 'quit':
            self.running = False

    def _continue(self, path):
        try:
            world, history = storage.load_game(path)
        except storage.UNREADABLE:
            self.menu.notice(tr('this game could not be opened'))
            return

        self.new_world(world=world)
        self.history = history

    def _save(self, path):
        '''
        Saves the game, as a new save or over the one at path, and goes
        back to the pause menu.
        '''
        name = path.stem if path is not None else str(int(time.time() * 1000))
        label = self.world.scenario or f'seed {self.world.seed}'

        try:
            storage.save_game(name, self.world, self.history, label)
        except storage.LimitReachedError:
            self.menu.notice(
                tr('{limit} games saved: choose one to replace, or delete one with Delete', limit=storage.LIMIT)
            )
            return

        self.menu = Menu(SCENARIOS_DIR, page='pause')
        self.menu.notice(tr('game saved'))

    def _click(self, position):
        '''
        Focuses on the living human under the cursor. Only clicking the
        human in focus again, or another human, takes the focus off it.
        '''
        tile = self.camera.screen_to_tile(*position)
        humans = [human for human in self.world.humans_at(*tile) if human.alive]

        if humans:
            clicked = humans[0].id
            self.focus = None if clicked == self.focus else clicked

    def update(self, dt):
        '''
        Advances the sound, the world and the interface by dt seconds.
        '''
        # The menu's track in the menus and the editor; in a world, the
        # music of its seed, which goes on behind the pause menu and
        # while the world is paused. The wind and the rain stop with it.
        in_world = self.world is not None and self.editor is None
        self.audio.play_music(self.world.seed if in_world else 'menu')
        self.audio.ambience(self.rain.active and not self.rain.snow, in_world and self.menu is None and not self.paused)
        self.audio.update(dt)

        if self.menu is not None:
            return

        # The observer keeps moving while the world is paused, and in
        # the editor unless a name is being typed.
        if self.decoration:
            camera = self._whole_camera()
        else:
            if self.editor is None or not self.editor.typing:
                self.observer.update(dt, pygame.key.get_pressed(), self.world)

            self.camera.follow(self.observer.x, self.observer.y, self.world)
            camera = self.camera

        # On Christmas, by the computer's date, the world takes its
        # mindset for the day, and snow falls instead of rain.
        christmas = CHRISTMAS or is_christmas()
        self.world.mindset = CHRISTMAS_MINDSET if christmas else None
        self.rain.snow = christmas

        if self.editor is None and not self.paused:
            self.world.advance(dt)
            self.history.follow(self.world)
            self.rain.update(dt, camera, self.world)
            self.audio.follow(self.world, camera)

            if self.decoration:
                self._after_the_last(dt)

    def _after_the_last(self, dt):
        '''
        In the decoration mode, a world left with no one alive gives way
        to another, from a random seed.
        '''
        if any(human.alive for human in self.world.humans):
            self._empty_for = 0.0
            return

        self._empty_for += dt

        if self._empty_for >= EMPTY_WAIT:
            self.new_world()

    def _whole_camera(self):
        '''
        A camera on the whole world at native size.
        '''
        size = (self.world.width * TILE_SIZE, self.world.height * TILE_SIZE)

        if (
            getattr(self, '_whole', None) is None
            or self._whole.screen_width != size[0]
            or self._whole.screen_height != size[1]
        ):
            self._whole = Camera(size)
            self._whole.zoom = 1
            self._whole_canvas = pygame.Surface(size)

        return self._whole

    def draw(self):
        '''
        Draws what is on screen.
        '''
        if self.menu is not None:
            self.menu.draw(self.screen)
            self._present()
            return

        self.screen.fill(BACKGROUND_COLOR)

        if self.decoration and self.editor is None:
            self._draw_whole()
            self._present()
            return

        self.renderer.draw(
            self.screen,
            self.world,
            self.camera,
            pygame.time.get_ticks(),
            weather=(lambda canvas, camera: self.rain.draw(canvas, self.sprites, camera),),
            shade=self.rain.shade,
            overlays=(lambda canvas, camera: self.observer.draw(canvas, self.sprites.observer, camera),),
            focus=self.focus if self.editor is None else self.editor.focus,
        )

        if self.editor is not None:
            self.editor.draw(self.screen)
            self._present()
            return

        mouse = pygame.mouse.get_pos()

        self.info_panel.draw(self.screen, self.world, self.camera, self.rain.active)
        self.history_panel.draw(self.screen, self.history)

        # Last, so the box by the mouse covers the panels.
        self.hud.draw(self.screen, self.world, self.paused, mouse, self.camera.screen_to_tile(*mouse))

        self._present()

    def _draw_whole(self):
        '''
        The whole world, drawn at native size and scaled to fit the
        screen, centered: by a whole factor when one fits, otherwise by
        the largest that does.
        '''
        camera = self._whole_camera()
        canvas = self._whole_canvas
        self.renderer.draw(
            canvas,
            self.world,
            camera,
            pygame.time.get_ticks(),
            weather=(lambda surface, view: self.rain.draw(surface, self.sprites, view),),
            shade=self.rain.shade,
        )

        screen_width, screen_height = self.screen.get_size()
        fit = min(screen_width / canvas.get_width(), screen_height / canvas.get_height())
        scale = int(fit) if fit >= 1 else fit
        size = (round(canvas.get_width() * scale), round(canvas.get_height() * scale))
        position = ((screen_width - size[0]) // 2, (screen_height - size[1]) // 2)
        self.screen.blit(pygame.transform.scale(canvas, size), position)

    def _present(self):
        self.window.blit(self.screen, (0, 0))
        pygame.display.flip()
