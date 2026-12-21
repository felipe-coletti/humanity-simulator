import unittest

from simulation.agents import Goal, Human
from simulation.agents.human import FULL, SEEK_THRESHOLD, WHEAT_NOURISHMENT
from simulation.world import GROWTH, ResourceKind, Terrain, World, generate_world
from simulation.world.pathfinding import find_path


def run(world, seconds, step=0.1):
    for _ in range(round(seconds / step)):
        world.update(step)


class PathfindingTest(unittest.TestCase):
    def test_goes_around_water(self):
        world = World(5, 3)

        for y in range(2):
            world.set_terrain(2, y, Terrain.WATER)

        path = find_path(world, (0, 0), lambda x, y: (x, y) == (4, 0))

        self.assertEqual(path[-1], (4, 0))
        self.assertIn((2, 2), path)

    def test_unreachable_goal(self):
        world = World(5, 1)
        world.set_terrain(2, 0, Terrain.WATER)

        self.assertIsNone(find_path(world, (0, 0), lambda x, y: (x, y) == (4, 0)))


class HumanTest(unittest.TestCase):
    def add_human(self, world, x, y, **needs):
        human = Human(len(world.humans), x, y, **needs)
        world.humans.append(human)

        return human

    def test_thirsty_human_walks_to_water_and_drinks(self):
        world = World(10, 1, seed=1)
        world.set_terrain(9, 0, Terrain.WATER)
        human = self.add_human(world, 0, 0, hydration=SEEK_THRESHOLD - 1)

        run(world, 6)

        self.assertTrue(human.alive)
        self.assertGreater(human.hydration, SEEK_THRESHOLD)

    def test_hungry_human_eats_mature_wheat(self):
        world = World(10, 1, seed=1)
        world.set_terrain(9, 0, Terrain.WATER)
        wheat = world.add_resource(ResourceKind.WHEAT, 5, 0, GROWTH[ResourceKind.WHEAT].stages - 1)
        human = self.add_human(world, 0, 0, satiety=10)

        run(world, 4)

        self.assertEqual(wheat.stage, 0)
        self.assertGreaterEqual(human.satiety, 10 + WHEAT_NOURISHMENT - 5)

    def test_immature_wheat_is_not_food(self):
        world = World(3, 1, seed=1)
        wheat = world.add_resource(ResourceKind.WHEAT, 2, 0, 0)
        human = self.add_human(world, 0, 0, satiety=10)

        world.update(0.1)

        self.assertEqual(wheat.stage, 0)
        self.assertNotEqual(human.goal, Goal.EAT)

    def test_wheat_does_not_overfill(self):
        world = World(3, 1, seed=1)
        world.add_resource(ResourceKind.WHEAT, 2, 0, GROWTH[ResourceKind.WHEAT].stages - 1)
        human = self.add_human(world, 0, 0, satiety=SEEK_THRESHOLD)

        run(world, 2)

        self.assertLessEqual(human.satiety, FULL)

    def test_dies_without_water(self):
        world = World(3, 3, seed=1)
        human = self.add_human(world, 1, 1, hydration=1)

        run(world, 2)

        self.assertFalse(human.alive)

        # The dead stay where they fell.
        position = (human.x, human.y)
        run(world, 2)
        self.assertEqual((human.x, human.y), position)

    def test_same_seed_same_story(self):
        def story(seed):
            world = generate_world(40, 30, seed=seed, humans=6)
            run(world, 30)

            return [(h.x, h.y, h.satiety, h.hydration, h.alive) for h in world.humans]

        self.assertEqual(story(5), story(5))

    def test_humans_spawn_on_land(self):
        world = generate_world(40, 30, seed=2, humans=20)

        self.assertEqual(len(world.humans), 20)

        for human in world.humans:
            self.assertTrue(world.terrain_at(*human.tile).walkable)


if __name__ == '__main__':
    unittest.main()
