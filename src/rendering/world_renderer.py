from types import SimpleNamespace

import pygame

from rendering.humans import draw_human
from rendering.sprites import tile_anchor
from rendering.territories import TerritoryRenderer, territory_color
from settings import TILE_SIZE, WATER_FRAME_MS
from simulation.world import Terrain



FOCUS_COLOR = (255, 255, 255)

# Room around the human in focus to trace its outline.
TRACE_SIZE = 48

class WorldRenderer:
    def __init__(self, sprites):
        self.sprites = sprites
        self._canvas = None
        self._scaled = None
        self.territories = TerritoryRenderer()

    def _trace_focus(self, canvas, world, camera, focus):
        '''
        The outline of the human in focus, over whatever covers it.
        '''
        human = next((h for h in world.humans if h.id == focus and h.alive), None)

        if human is None:
            return

        # Drawn alone, without its spear, and its outline traced.
        alone = pygame.Surface((TRACE_SIZE, TRACE_SIZE), pygame.SRCALPHA)
        origin = SimpleNamespace(
            x=round(human.x * TILE_SIZE + TILE_SIZE / 2) - TRACE_SIZE // 2,
            y=round((human.y + 1) * TILE_SIZE) - TRACE_SIZE + TILE_SIZE // 2
        )
        draw_human(alone, human, origin, self.sprites, FOCUS_COLOR, time=world.time, focus=True, spear=False)

        for x, y in pygame.mask.from_surface(alone).outline():
            canvas.set_at((x + origin.x - camera.x, y + origin.y - camera.y), FOCUS_COLOR)

    def _canvas_for(self, size):
        if self._canvas is None or self._canvas.get_size() != size:
            self._canvas = pygame.Surface(size)

        return self._canvas

    def draw(self, screen, world, camera, time_ms, overlays=(), focus=None):
        '''
        Draws the visible part of the world at native size, then scales
        it to the screen with nearest neighbor.

        overlays: callables receiving (canvas, camera), drawn on top of
        the world in native pixels.
        '''
        canvas = self._canvas_for(camera.view_size)
        canvas.fill((0, 0, 0))

        left, top, right, bottom = camera.visible_tiles()
        water = self.sprites.water[(time_ms // WATER_FRAME_MS) % len(self.sprites.water)]

        for y in range(max(0, top), min(world.height, bottom)):
            for x in range(max(0, left), min(world.width, right)):
                terrain = world.terrain_at(x, y)
                sprite = water if terrain is Terrain.WATER else self.sprites.terrain[terrain]
                canvas.blit(sprite, (x * TILE_SIZE - camera.x, y * TILE_SIZE - camera.y))

        self.territories.draw(canvas, world, camera, (left, top, right, bottom))

        # Sorted by their base, so whatever stands lower on the screen
        # covers what stands behind it (tall trees, humans).
        drawables = []

        for y in range(max(0, top), min(world.height, bottom)):
            for x in range(max(0, left), min(world.width, right)):
                node = world.resource_at(x, y)

                if node is not None:
                    drawables.append((y, 0, node))

        # A building stands on its two lower tiles.
        for territory in world.territories:
            if territory.site is not None:
                sx, sy = territory.site

                if left - 2 <= sx <= right and top - 2 <= sy <= bottom:
                    drawables.append((sy + 1, 0.5, territory))

        # The institution stands on its lower rows; before, its wood is
        # piled where it will rise.
        institution = world.institution

        if institution is not None and institution.built:
            sx, sy = institution.site
            drawables.append((sy + 2, 0.6, institution))
        elif institution is not None and institution.pile is not None and institution.wood:
            drawables.append((institution.pile[1], 0.7, institution))

        for human in world.humans:
            # The dead are drawn as their grave, wherever it is.
            hx, hy = human.grave if not human.alive and human.grave else (human.x, human.y)

            # A grave lies on the ground: wheat grown on it covers it.
            layer = 1 if human.alive else -1

            if left - 1 <= hx <= right and top - 1 <= hy <= bottom:
                drawables.append((hy, layer, human))

        drawables.sort(key=lambda item: (item[0], item[1]))
        upright = []

        for _, layer, thing in drawables:
            if layer == 0.6:
                sx, sy = thing.site
                building = self.sprites.bank if world.financial is not None else self.sprites.market
                canvas.blit(building, (sx * TILE_SIZE - camera.x, sy * TILE_SIZE - camera.y))
            elif layer == 0.7:
                x, y = tile_anchor(self.sprites.wood_pile, *thing.pile)
                canvas.blit(self.sprites.wood_pile, (x - camera.x, y - camera.y))
            elif layer == 0.5:
                sx, sy = thing.site
                store = self.sprites.store_in(territory_color(thing))
                canvas.blit(store, (sx * TILE_SIZE - camera.x, sy * TILE_SIZE - camera.y))
            elif layer == 0:
                # Fertilizer lies on the ground, under its wheat.
                if thing.fertilized:
                    ground = self.sprites.fertilizer
                    px, py = tile_anchor(ground, thing.x, thing.y)
                    canvas.blit(ground, (px - camera.x, py - camera.y))

                sprite = self.sprites.resource(thing)
                px, py = tile_anchor(sprite, thing.x, thing.y)
                canvas.blit(sprite, (px - camera.x, py - camera.y))
            else:
                # Rulers and their workers share the territory's color.
                territory = world.territories.of(thing.id)

                if territory is None and thing.employer is not None:
                    territory = world.territories.of(thing.employer)

                outline = territory_color(territory) if territory else None

                # The human the player clicked on stands out in white.
                if thing.id == focus:
                    outline = FOCUS_COLOR

                draw_human(canvas, thing, camera, self.sprites, outline, upright, world.time, territory_color(territory) if territory else None, thing.id == focus)

        self.territories.draw_flags(canvas, world, camera)
        self._trace_focus(canvas, world, camera, focus)

        for overlay in overlays:
            overlay(canvas, camera)

        size = (canvas.get_width() * camera.zoom, canvas.get_height() * camera.zoom)

        if self._scaled is None or self._scaled.get_size() != size:
            self._scaled = pygame.Surface(size)

        # The canvas is rounded up to whole pixels, so the scaled image
        # can pass the screen by a few pixels: blit clips it.
        pygame.transform.scale(canvas, size, self._scaled)
        screen.blit(self._scaled, (0, 0))

        # Spears held straight up are turned at screen size: see
        # Sprites.upright_spear.
        spear = self.sprites.upright_spear(camera.zoom)

        for x, y in upright:
            rect = spear.get_rect(midbottom=(x * camera.zoom, y * camera.zoom))
            screen.blit(spear, rect)
