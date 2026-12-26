import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')

import pygame

from interface.menu import Menu
from simulation.world import generate_world
from simulation.world.history import History
import storage


def key(menu, k, unicode=''):
    return menu.handle_event(pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode=unicode))


def pick(menu, label):
    index = next(i for i, item in enumerate(menu.items) if item.label.startswith(label))

    while menu.selected != index:
        key(menu, pygame.K_DOWN if menu.selected < index else pygame.K_UP)

    return key(menu, pygame.K_RETURN)


class MenuTest(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.data = tempfile.TemporaryDirectory()
        self.built_in = tempfile.TemporaryDirectory()
        os.environ['HUMANITY_SIMULATOR_DATA'] = self.data.name
        Path(self.built_in.name, 'island.json').write_text('{}')
        self.menu = Menu(self.built_in.name)

    def tearDown(self):
        del os.environ['HUMANITY_SIMULATOR_DATA']
        self.data.cleanup()
        self.built_in.cleanup()

    def test_continue_waits_for_a_saved_game(self):
        self.assertIsNone(pick(self.menu, 'Continue'))
        self.assertEqual(self.menu.page, 'main')

    def test_a_new_game_with_an_empty_seed_is_a_random_one(self):
        pick(self.menu, 'New game')

        self.assertEqual(key(self.menu, pygame.K_RETURN), ('play', None, None))

    def test_a_new_game_on_a_typed_seed(self):
        pick(self.menu, 'New game')

        for digit in '42':
            key(self.menu, ord(digit), digit)

        self.assertEqual(key(self.menu, pygame.K_RETURN), ('play', 42, None))

    def test_a_new_game_on_a_map(self):
        pick(self.menu, 'New game')

        self.assertEqual(pick(self.menu, 'island'), ('play', None, Path(self.built_in.name, 'island.json')))

    def test_create_on_grass_a_seed_or_a_map(self):
        pick(self.menu, 'Create a custom map')

        self.assertEqual(pick(self.menu, 'Map of grass'), ('edit', None, None))
        self.assertIsNone(pick(self.menu, 'Map of a seed'))
        self.assertTrue(self.menu.error)

        key(self.menu, ord('7'), '7')

        self.assertEqual(key(self.menu, pygame.K_RETURN), ('edit', 7, None))
        self.assertEqual(pick(self.menu, 'island'), ('edit', None, Path(self.built_in.name, 'island.json')))

    def test_escape_goes_back_then_quits(self):
        pick(self.menu, 'New game')

        self.assertIsNone(key(self.menu, pygame.K_ESCAPE))
        self.assertEqual(self.menu.page, 'main')
        self.assertEqual(key(self.menu, pygame.K_ESCAPE), ('quit',))

    def test_a_saved_game_is_continued_and_deleted_on_a_second_press(self):
        storage.save_game('one', generate_world(20, 15, 3, 2), History(), 'seed 3')
        menu = Menu(self.built_in.name)
        pick(menu, 'Continue')

        self.assertEqual(key(menu, pygame.K_RETURN), ('continue', storage.saves_dir() / 'one.save'))

        key(menu, pygame.K_DELETE)

        self.assertEqual(len(storage.saves()), 1)

        key(menu, pygame.K_DELETE)

        self.assertEqual(storage.saves(), [])

    def test_with_the_limit_reached_a_new_save_waits_for_one_to_be_chosen(self):
        world = generate_world(20, 15, 3, 2)

        for n in range(storage.LIMIT):
            storage.save_game(str(n), world, History(), 'seed 3')

        menu = Menu(self.built_in.name, page='pause')
        pick(menu, 'Save game')

        self.assertIsNone(pick(menu, 'New save'))
        self.assertTrue(menu.error)

        key(menu, pygame.K_DOWN)

        self.assertIsNone(key(menu, pygame.K_RETURN))
        self.assertEqual(key(menu, pygame.K_RETURN)[0], 'save')


    def test_settings_change_with_the_arrows_and_are_kept(self):
        pick(self.menu, 'Settings')
        pick(self.menu, 'Volume')

        self.assertAlmostEqual(storage.load_settings()['volume'], 0.0)

        key(self.menu, pygame.K_RIGHT)

        self.assertAlmostEqual(storage.load_settings()['volume'], 0.1)

        index = next(i for i, item in enumerate(self.menu.items) if item.setting == 'language')
        self.menu.selected = index

        self.assertEqual(key(self.menu, pygame.K_RIGHT), ('settings',))
        self.assertEqual(storage.load_settings()['language'], 'pt')

    def test_the_window_size_waits_for_the_window(self):
        pick(self.menu, 'Settings')
        pick(self.menu, 'Screen')

        self.assertTrue(storage.load_settings()['fullscreen'])
        self.assertIsNone(pick(self.menu, 'Window size'))
        self.assertEqual(storage.load_settings()['window'], list(storage.WINDOW_SIZES[0]))

    def test_settings_go_back_where_they_were_opened(self):
        menu = Menu(self.built_in.name, page='pause')
        pick(menu, 'Settings')
        key(menu, pygame.K_ESCAPE)

        self.assertEqual(menu.page, 'pause')


if __name__ == '__main__':
    unittest.main()
