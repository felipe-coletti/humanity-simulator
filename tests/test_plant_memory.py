import unittest

from simulation.agents import Human
from simulation.world import ResourceKind, World


class PlantMemoryTest(unittest.TestCase):
    def setUp(self):
        self.world = World(60, 20, seed=1)
        self.human = Human(0, 5, 5)
        self.world.humans.append(self.human)
        self.human._look(self.world)

    def test_a_tile_never_seen_is_not_thought_free(self):
        self.assertFalse(self.human._believes_plantable(self.world, 55, 5))

    def test_a_tile_seen_empty_is(self):
        self.assertTrue(self.human._believes_plantable(self.world, 5, 6))

    def test_a_tile_last_seen_taken_is_not_though_it_was_freed(self):
        self.world.add_resource(ResourceKind.TREE, 6, 5)
        self.human.learn_map(self.world)
        self.human.x = 50
        self.human._look(self.world)
        self.world.remove_resource(6, 5)

        self.assertFalse(self.human._believes_plantable(self.world, 6, 5))


if __name__ == '__main__':
    unittest.main()
