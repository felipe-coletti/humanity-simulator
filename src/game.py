import pygame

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
    SCREEN_SIZE,
    SCENARIOS_DIR,
    SCREEN_TITLE,
    TILE_SIZE,
    WORLD_HEIGHT,
    WORLD_SEED,
    WORLD_WIDTH
)
from simulation.world import generate_world
from simulation.world.scenario import generate_scenario
from simulation.world.history import History


ZOOM_IN_KEYS = (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS)
ZOOM_OUT_KEYS = (pygame.K_MINUS, pygame.K_KP_MINUS)


class Game:
    def __init__(self):
        self.window = pygame.display.set_mode(SCREEN_SIZE)

        # Everything is drawn on this opaque frame and copied to the
        # window once: on some systems the window keeps its own alpha,
        # and text or sprites blitted onto it straight lose their
        # transparency.
        self.screen = pygame.Surface(self.window.get_size())
        pygame.display.set_caption(SCREEN_TITLE)

        self.clock = pygame.time.Clock()
        self.running = True
        self.paused = False

        self.sprites = Sprites()
        self.renderer = WorldRenderer(self.sprites)
        self.camera = Camera(self.screen.get_size())
        self.rain = Rain(len(self.sprites.rain))
        self.hud = HUD()
        self.history_panel = HistoryPanel()
        self.info_panel = InfoPanel()

        # The game starts at the menu, where the seed is chosen.
        self.menu = Menu(SCENARIOS_DIR)
        self.world = None

        if WORLD_SEED is not None:
            self.new_world(WORLD_SEED)

    def new_world(self, seed=None, scenario=None):
        self.menu = None

        if scenario is not None:
            self.world = generate_scenario(scenario, WORLD_WIDTH, WORLD_HEIGHT, HUMAN_COUNT)
        else:
            self.world = generate_world(WORLD_WIDTH, WORLD_HEIGHT, seed, HUMAN_COUNT)

        self.history = History()

        # Id of the human the player clicked on, outlined in white.
        self.focus = None
        self.observer = Observer(
            self.world.width * TILE_SIZE / 2,
            self.world.height * TILE_SIZE / 2
        )

    def run(self):
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000, MAX_DT)

            self.handle_events()
            self.update(dt)
            self.draw()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif self.menu is not None:
                if event.type == pygame.KEYDOWN:
                    action = self.menu.handle_key(event)

                    if action == 'start':
                        self.new_world(self.menu.chosen_seed, self.menu.chosen_scenario)
                    elif action == 'quit':
                        self.running = False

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
                    self.running = False
                elif event.key == pygame.K_SPACE:
                    self.paused = not self.paused
                elif event.key == pygame.K_i:
                    self.info_panel.toggle()
                elif event.key == pygame.K_h:
                    self.history_panel.toggle()
                elif event.key == pygame.K_r:
                    self.rain.toggle()
                elif event.key == pygame.K_n:
                    self.new_world()
                elif event.key in ZOOM_IN_KEYS:
                    self.camera.change_zoom(1)
                elif event.key in ZOOM_OUT_KEYS:
                    self.camera.change_zoom(-1)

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
        if self.menu is not None:
            return

        # The observer keeps moving while the world is paused.
        self.observer.update(dt, pygame.key.get_pressed(), self.world)
        self.camera.follow(self.observer.x, self.observer.y, self.world)

        if not self.paused:
            self.world.advance(dt)
            self.history.follow(self.world)
            self.rain.update(dt, self.camera)

    def draw(self):
        if self.menu is not None:
            self.menu.draw(self.screen)
            self._present()
            return

        self.screen.fill(BACKGROUND_COLOR)

        self.renderer.draw(
            self.screen,
            self.world,
            self.camera,
            pygame.time.get_ticks(),
            overlays=(
                lambda canvas, camera: self.rain.draw(canvas, self.sprites.rain, camera),
                lambda canvas, camera: self.observer.draw(canvas, self.sprites.player, camera)
            ),
            focus=self.focus
        )

        mouse = pygame.mouse.get_pos()

        self.info_panel.draw(self.screen, self.world, self.camera, self.rain.active)
        self.history_panel.draw(self.screen, self.history)

        # Last, so the box by the mouse covers the panels.
        self.hud.draw(self.screen, self.world, self.paused, mouse, self.camera.screen_to_tile(*mouse))

        self._present()

    def _present(self):
        self.window.blit(self.screen, (0, 0))
        pygame.display.flip()
