import unittest

from simulation.humanity.economy import Item
from simulation.world import generate_world
from simulation.world.events import Event, Kind
from simulation.world.history import History, clock
from simulation.world import World


class HistoryTest(unittest.TestCase):
    def test_clock(self):
        self.assertEqual(clock(65), '1:05')
        self.assertEqual(clock(3725), '1:02:05')

    def test_ordinary_events_are_told_only_the_first_time(self):
        world = World(10, 10, seed=1)
        history = History()

        for _ in range(3):
            world.record(Kind.TRADE, item=Item.WATER, buyer=None, seller=None, between_rulers=False)

        history.follow(world)

        self.assertEqual([text for _, text in history.lines], ['First trade, for water.'])

    def test_milestones_are_told_every_time(self):
        world = World(10, 10, seed=1)
        history = History()
        world.record(Kind.CLAIM, ruler=1, territory=0, item=Item.STONE)
        world.record(Kind.CLAIM, ruler=2, territory=1, item=Item.WOOD)
        history.follow(world)

        self.assertEqual(len(history.lines), 2)

    def test_a_ruler_is_named_by_its_land_even_after_losing_it(self):
        world = World(10, 10, seed=1)
        history = History()
        world.record(Kind.CLAIM, ruler=1, territory=0, item=Item.STONE)
        world.record(Kind.DEATH, human=1, child=False)
        history.follow(world)

        self.assertEqual(history.lines[-1][1], 'The ruler of stone (#1) died.')

    def test_a_long_world_tells_a_history(self):
        world = generate_world(80, 60, 3, 12)
        history = History()

        for _ in range(9000):
            world.update(0.1)
            history.follow(world)

        texts = [text for _, text in history.lines]

        self.assertTrue(any('claimed land' in text for text in texts))
        self.assertLess(len(texts), len(world.events) / 5)
        self.assertEqual([time for time, _ in history.lines], sorted(time for time, _ in history.lines))


if __name__ == '__main__':
    unittest.main()
