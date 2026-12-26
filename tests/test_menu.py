import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')

import pygame

from interface.menu import Menu


def key(menu, k, unicode=''):
    return menu.handle_event(pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode=unicode))


class MenuTest(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.folder = tempfile.TemporaryDirectory()
        Path(self.folder.name, 'island.json').write_text('{}')
        self.menu = Menu(self.folder.name)

    def tearDown(self):
        self.folder.cleanup()

    def test_play_with_an_empty_seed_is_a_random_one(self):
        key(self.menu, pygame.K_RETURN)

        self.assertEqual(key(self.menu, pygame.K_RETURN), ('play', None, None))

    def test_play_a_typed_seed(self):
        key(self.menu, pygame.K_RETURN)

        for digit in '42':
            key(self.menu, ord(digit), digit)

        self.assertEqual(key(self.menu, pygame.K_RETURN), ('play', 42, None))

    def test_play_a_saved_map(self):
        key(self.menu, pygame.K_RETURN)
        key(self.menu, pygame.K_DOWN)

        self.assertEqual(key(self.menu, pygame.K_RETURN), ('play', None, Path(self.folder.name, 'island.json')))

    def test_create_on_grass_a_seed_or_a_saved_map(self):
        key(self.menu, pygame.K_DOWN)
        key(self.menu, pygame.K_RETURN)

        self.assertEqual(key(self.menu, pygame.K_RETURN), ('edit', None, None))

        key(self.menu, pygame.K_DOWN)

        self.assertIsNone(key(self.menu, pygame.K_RETURN))
        self.assertTrue(self.menu.error)

        key(self.menu, ord('7'), '7')

        self.assertEqual(key(self.menu, pygame.K_RETURN), ('edit', 7, None))

        key(self.menu, pygame.K_DOWN)

        self.assertEqual(key(self.menu, pygame.K_RETURN), ('edit', None, Path(self.folder.name, 'island.json')))

    def test_escape_goes_back_then_quits(self):
        key(self.menu, pygame.K_RETURN)

        self.assertIsNone(key(self.menu, pygame.K_ESCAPE))
        self.assertEqual(self.menu.page, 'main')
        self.assertEqual(key(self.menu, pygame.K_ESCAPE), ('quit',))


if __name__ == '__main__':
    unittest.main()
