import unittest

from simulation.agents import Human
from simulation.agents.appearance import TONES, give_looks
from simulation.world import generate_world


class LooksTest(unittest.TestCase):
    def test_the_first_humans_draw_their_tones(self):
        world = generate_world(40, 30, 3, 12)

        for human in world.humans:
            self.assertIn(human.skin, range(TONES))
            self.assertIn(human.hair, range(TONES))

    def test_a_child_takes_tones_between_its_parents(self):
        world = generate_world(10, 10, 1)
        mother, father = Human(0, 1, 1), Human(1, 2, 2)
        mother.skin, mother.hair, father.skin, father.hair = 1, 4, 3, 4

        for id in range(2, 30):
            child = Human(id, 1, 1)
            give_looks(world, child, (mother, father))
            self.assertIn(child.skin, (1, 2, 3))
            self.assertEqual(child.hair, 4)

    def test_looks_do_not_touch_the_world_draws(self):
        world = generate_world(10, 10, 1)
        state = world.rng.getstate()
        give_looks(world, Human(5, 1, 1))

        self.assertEqual(world.rng.getstate(), state)


if __name__ == '__main__':
    unittest.main()
