import os
import pickle
import tempfile
import unittest

from simulation.world import generate_world
from simulation.world.history import History
import storage


def events(world):
    return [(e.time, e.kind, e.data) for e in world.events]


class StorageTest(unittest.TestCase):
    def setUp(self):
        self.data = tempfile.TemporaryDirectory()
        os.environ['HUMANITY_SIMULATOR_DATA'] = self.data.name

    def tearDown(self):
        del os.environ['HUMANITY_SIMULATOR_DATA']
        self.data.cleanup()

    def test_a_saved_game_continues_the_same_story(self):
        world = generate_world(80, 60, 966467917, 12)
        history = History()

        for _ in range(2000):
            world.update(0.1)
            history.follow(world)

        path = storage.save_game('a', world, history, 'seed 966467917')
        loaded, loaded_history = storage.load_game(path)

        for _ in range(2000):
            world.update(0.1)
            loaded.update(0.1)

        self.assertEqual(events(world), events(loaded))
        self.assertEqual([line.text for line in history.lines], [line.text for line in loaded_history.lines])

    def test_no_more_than_the_limit_but_one_may_be_replaced(self):
        world = generate_world(20, 15, 3, 2)

        for n in range(storage.LIMIT):
            storage.save_game(str(n), world, History(), 'seed 3')

        with self.assertRaises(storage.LimitReached):
            storage.save_game('new', world, History(), 'seed 3')

        storage.save_game('0', world, History(), 'seed 3')

        self.assertEqual(len(storage.saves()), storage.LIMIT)

    def test_a_save_of_another_version_is_listed_but_not_opened(self):
        path = storage.saves_dir() / 'old.save'

        with path.open('wb') as file:
            pickle.dump({'version': storage.SAVE_VERSION - 1, 'time': 5.0, 'saved_at': 1.0, 'label': 'seed 1'}, file)

        save, = storage.saves()

        self.assertFalse(save.readable)

        with self.assertRaises(ValueError):
            storage.load_game(path)


if __name__ == '__main__':
    unittest.main()
