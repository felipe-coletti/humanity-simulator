import pygame

from interface.hud import HUD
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
    SCREEN_TITLE,
    TILE_SIZE,
    WORLD_HEIGHT,
    WORLD_SEED,
    WORLD_WIDTH
)
from simulation.world import generate_world


ZOOM_IN_KEYS = (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS)
ZOOM_OUT_KEYS = (pygame.K_MINUS, pygame.K_KP_MINUS)


class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode(SCREEN_SIZE)
        pygame.display.set_caption(SCREEN_TITLE)

        self.clock = pygame.time.Clock()
        self.running = True
        self.paused = False

        self.sprites = Sprites()
        self.renderer = WorldRenderer(self.sprites)
        self.camera = Camera(self.screen.get_size())
        self.rain = Rain(len(self.sprites.rain))
        self.hud = HUD()

        self.new_world(WORLD_SEED)

    def new_world(self, seed=None):
        self.world = generate_world(WORLD_WIDTH, WORLD_HEIGHT, seed, HUMAN_COUNT)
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

            elif event.type == pygame.MOUSEWHEEL:
                self.camera.change_zoom(1 if event.y > 0 else -1)

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_SPACE:
                    self.paused = not self.paused
                elif event.key == pygame.K_r:
                    self.rain.toggle()
                elif event.key == pygame.K_n:
                    self.new_world()
                elif event.key in ZOOM_IN_KEYS:
                    self.camera.change_zoom(1)
                elif event.key in ZOOM_OUT_KEYS:
                    self.camera.change_zoom(-1)

    def update(self, dt):
        # The observer keeps moving while the world is paused.
        self.observer.update(dt, pygame.key.get_pressed(), self.world)
        self.camera.follow(self.observer.x, self.observer.y, self.world)

        if not self.paused:
            self.world.advance(dt)
            self.rain.update(dt, self.camera)

    def draw(self):
        self.screen.fill(BACKGROUND_COLOR)

        self.renderer.draw(
            self.screen,
            self.world,
            self.camera,
            pygame.time.get_ticks(),
            overlays=(
                lambda canvas, camera: self.rain.draw(canvas, self.sprites.rain, camera),
                lambda canvas, camera: self.observer.draw(canvas, self.sprites.player, camera)
            )
        )

        self.hud.draw(
            self.screen,
            self.world,
            self.camera,
            self.paused,
            self.rain.active,
            pygame.mouse.get_pos()
        )

        pygame.display.flip()
