from types import SimpleNamespace

import pygame

from rendering.humans import draw_human
from rendering.sprites import tile_anchor
from rendering.territories import TerritoryRenderer, territory_color
from settings import TILE_SIZE, WATER_FRAME_MS
from simulation.agents.common import Facing
from simulation.humanity.territory.buildings import INSTITUTION_COST, STORE_COST
from simulation.world import Terrain


FOCUS_COLOR = (255, 255, 255)

# Room around the human in focus to trace its outline, and the color
# its outline is drawn in there, to be found: no sprite uses it.
TRACE_SIZE = 48
TRACE_MARK = (255, 0, 255)


class WorldRenderer:
    '''
    Draws the world: terrain, resources, buildings, territories and humans.
    '''

    def __init__(self, sprites):
        self.sprites = sprites
        self._canvas = None
        self._scaled = None
        self.territories = TerritoryRenderer()

    def _draw_thing(self, canvas, world, camera, layer, thing, focus, upright=None, spear=True):
        '''
        One of the things sorted to be drawn, by its layer.
        '''
        if layer == 0.6:
            sx, sy = thing.site
            building = self.sprites.bank if world.financial is not None else self.sprites.market
            canvas.blit(building, (sx * TILE_SIZE - camera.x, sy * TILE_SIZE - camera.y))
        elif layer == 0.7:
            pile = self.sprites.wood_pile(thing.wood, INSTITUTION_COST)

            if pile is not None:
                x, y = tile_anchor(pile, *thing.pile)
                canvas.blit(pile, (x - camera.x, y - camera.y))
        elif layer == 0.8:
            # A store's wood lies at its flag until it is built.
            pile = self.sprites.wood_pile(thing.wood, STORE_COST)

            if pile is not None:
                x, y = tile_anchor(pile, *thing.center)
                canvas.blit(pile, (x - camera.x, y - camera.y))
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

            # An heir wears the color of the land it is to inherit, a
            # child too.
            if territory is None:
                territory = next((t for t in world.territories if _heir(world, t) == thing.id), None)

            outline = territory_color(territory) if territory else None

            # The human the player clicked on stands out in white.
            if thing.id == focus:
                outline = FOCUS_COLOR

            draw_human(
                canvas,
                thing,
                camera,
                self.sprites,
                outline,
                upright,
                world.time,
                territory_color(territory) if territory else None,
                thing.id == focus,
                spear,
            )

    def _finish(self, canvas, world, camera, focus, weather, shade, overlays):
        '''
        Over what stands on the world: the flags and the weather, the
        darkening of the rain, then the focus and the overlays.
        '''
        self.territories.draw_flags(canvas, world, camera)

        for overlay in weather:
            overlay(canvas, camera)

        if shade:
            _darken(canvas, shade)

        self._trace_focus(canvas, world, camera, focus)

        for overlay in overlays:
            overlay(canvas, camera)

    def _cover(self, screen, rect, world, camera, drawables, index, human, focus, overlays, weather, shade):
        '''
        Over a spear held straight up, drawn on the screen, what covers
        it: the body of its holder turned away, and what was drawn after
        the holder, redrawn in the spear's place only.
        '''
        zoom = camera.zoom
        left, top = rect.left // zoom, rect.top // zoom
        area = pygame.Rect(left, top, rect.right // zoom - left + 1, rect.bottom // zoom - top + 1)
        cover = pygame.Surface(area.size, pygame.SRCALPHA)
        shifted = SimpleNamespace(x=camera.x + area.x, y=camera.y + area.y)

        if human.facing is Facing.UP:
            self._draw_thing(cover, world, shifted, 1, human, focus, spear=False)

        for _, layer, thing in drawables[index + 1 :]:
            self._draw_thing(cover, world, shifted, layer, thing, focus)

        self._finish(cover, world, shifted, focus, weather, shade, overlays)

        screen.blit(
            pygame.transform.scale(cover, (area.width * zoom, area.height * zoom)), (area.x * zoom, area.y * zoom)
        )

    def _trace_focus(self, canvas, world, camera, focus):
        '''
        The outline of the human in focus, over whatever covers it.
        '''
        human = next((h for h in world.humans if h.id == focus and h.alive), None)

        if human is None:
            return

        # Drawn alone, without its spear, its outline in a color of its
        # own: the outline's every pixel, thick corners included.
        alone = pygame.Surface((TRACE_SIZE, TRACE_SIZE), pygame.SRCALPHA)
        origin = SimpleNamespace(
            x=round(human.x * TILE_SIZE + TILE_SIZE / 2) - TRACE_SIZE // 2,
            y=round((human.y + 1) * TILE_SIZE) - TRACE_SIZE + TILE_SIZE // 2,
        )
        draw_human(alone, human, origin, self.sprites, TRACE_MARK, time=world.time, spear=False, ring=TRACE_MARK)
        ring = pygame.mask.from_threshold(alone, TRACE_MARK, (1, 1, 1, 255))

        canvas.blit(
            ring.to_surface(setcolor=FOCUS_COLOR, unsetcolor=(0, 0, 0, 0)), (origin.x - camera.x, origin.y - camera.y)
        )

    def _canvas_for(self, size):
        if self._canvas is None or self._canvas.get_size() != size:
            self._canvas = pygame.Surface(size)

        return self._canvas

    def draw(self, screen, world, camera, time_ms, overlays=(), focus=None, weather=(), shade=0.0):
        '''
        Draws the visible part of the world at native size, then scales
        it to the screen with nearest neighbor.

        weather: callables receiving (canvas, camera), drawn over the
        world in native pixels and darkened with it by shade, from 0 to
        1; overlays: the same, drawn after, over the focus too.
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

        # Graves lie on the ground, under whatever stands or walks on
        # them: wheat grown on one covers it.
        for human in world.humans:
            if not human.alive and human.grave is not None:
                gx, gy = human.grave

                if left - 1 <= gx <= right and top - 1 <= gy <= bottom:
                    draw_human(canvas, human, camera, self.sprites)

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
            elif (
                territory.wood and left - 1 <= territory.center[0] <= right and top - 1 <= territory.center[1] <= bottom
            ):
                drawables.append((territory.center[1], 0.8, territory))

        # The institution stands on its lower rows; before, its wood is
        # piled where it will rise.
        institution = world.institution

        if institution is not None and institution.built:
            sx, sy = institution.site
            drawables.append((sy + 2, 0.6, institution))
        elif institution is not None and institution.pile is not None and institution.wood:
            drawables.append((institution.pile[1], 0.7, institution))

        for human in world.humans:
            if not human.alive:
                continue

            if left - 1 <= human.x <= right and top - 1 <= human.y <= bottom:
                drawables.append((human.y, 1, human))

        drawables.sort(key=lambda item: (item[0], item[1]))
        upright = []

        for index, (_, layer, thing) in enumerate(drawables):
            held = len(upright)
            self._draw_thing(canvas, world, camera, layer, thing, focus, upright)
            upright[held:] = [(index, foot, human) for foot, human in upright[held:]]

        self._finish(canvas, world, camera, focus, weather, shade, overlays)

        size = (canvas.get_width() * camera.zoom, canvas.get_height() * camera.zoom)

        if self._scaled is None or self._scaled.get_size() != size:
            self._scaled = pygame.Surface(size)

        # The canvas is rounded up to whole pixels, so the scaled image
        # can pass the screen by a few pixels: blit clips it.
        pygame.transform.scale(canvas, size, self._scaled)
        screen.blit(self._scaled, (0, 0))

        # Spears held straight up are turned at screen size: see
        # Sprites.upright_spear.
        spear = _darkened(self.sprites.upright_spear(camera.zoom), shade)

        for index, (x, y), human in upright:
            rect = spear.get_rect(midbottom=(x * camera.zoom, y * camera.zoom))
            screen.blit(spear, rect)
            self._cover(screen, rect, world, camera, drawables, index, human, focus, overlays, weather, shade)


def _darken(surface, shade):
    '''
    Darkens the surface in place, as a black layer of opacity shade.
    '''
    level = round(255 * (1 - shade))
    surface.fill((level, level, level), special_flags=pygame.BLEND_RGB_MULT)


def _darkened(surface, shade):
    if not shade:
        return surface

    dark = surface.copy()
    _darken(dark, shade)

    return dark


def _heir(world, territory):
    ruler = next((human for human in world.humans if human.id == territory.owner), None)

    return ruler.heir if ruler is not None else None
