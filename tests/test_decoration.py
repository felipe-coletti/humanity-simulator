import os
import tempfile
import unittest


os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')

import pygame

from game import EMPTY_WAIT, Game


def press(game, k):
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode=''))
    game.handle_events()


class DecorationTest(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.data = tempfile.TemporaryDirectory()
        os.environ['HUMANITY_SIMULATOR_DATA'] = self.data.name
        self.game = Game()
        self.game.new_world(1)

    def tearDown(self):
        del os.environ['HUMANITY_SIMULATOR_DATA']
        self.data.cleanup()

    def test_tab_turns_it_on_and_off(self):
        press(self.game, pygame.K_TAB)
        self.assertTrue(self.game.decoration)

        press(self.game, pygame.K_TAB)
        self.assertFalse(self.game.decoration)

    def test_esc_leaves_it_without_opening_the_menu(self):
        self.game.toggle_decoration(True)
        press(self.game, pygame.K_ESCAPE)

        self.assertFalse(self.game.decoration)
        self.assertIsNone(self.game.menu)

    def test_an_empty_world_gives_way_to_another(self):
        self.game.toggle_decoration(True)
        world = self.game.world

        for human in world.humans:
            human.alive = False

        self.game.update(EMPTY_WAIT / 2)
        self.assertIs(self.game.world, world)

        self.game.update(EMPTY_WAIT / 2 + 0.1)
        self.assertIsNot(self.game.world, world)
        self.assertTrue(any(human.alive for human in self.game.world.humans))

    def test_outside_it_an_empty_world_stays(self):
        world = self.game.world

        for human in world.humans:
            human.alive = False

        self.game.update(EMPTY_WAIT + 1)
        self.assertIs(self.game.world, world)

    def test_it_draws_the_whole_world(self):
        self.game.toggle_decoration(True)
        self.game.update(0.1)
        self.game.draw()

        camera = self.game._whole_camera()
        self.assertEqual(camera.view_size, (self.game.world.width * 16, self.game.world.height * 16))
