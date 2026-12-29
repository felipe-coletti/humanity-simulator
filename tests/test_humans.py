import unittest

from simulation.agents import Human
from simulation.agents.common import FULL, NOURISHMENT, RESERVE, SEEK_THRESHOLD
from simulation.humanity.economy import Item
from simulation.world import GROWTH, ResourceKind, Terrain, World, generate_world
from simulation.world.pathfinding import find_path


def run(world, seconds, step=0.1):
    for _ in range(round(seconds / step)):
        world.update(step)


def mature(kind):
    return GROWTH[kind].stages - 1


def add_human(world, x, y, **attributes):
    human = Human(len(world.humans), x, y, **attributes)
    world.humans.append(human)

    return human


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
    def test_thirsty_human_fetches_water_and_drinks(self):
        world = World(10, 1, seed=1)
        world.set_terrain(9, 0, Terrain.WATER)
        human = add_human(world, 0, 0, hydration=SEEK_THRESHOLD - 1)

        run(world, 8)

        self.assertTrue(human.alive)
        self.assertGreater(human.hydration, SEEK_THRESHOLD)

    def test_hungry_human_harvests_wheat_and_eats(self):
        world = World(10, 1, seed=1)
        wheat = world.add_resource(ResourceKind.WHEAT, 5, 0, mature(ResourceKind.WHEAT))
        human = add_human(world, 0, 0, satiety=20)

        run(world, 5)

        self.assertEqual(wheat.stage, 0)
        self.assertGreater(human.satiety, SEEK_THRESHOLD)

    def test_eats_from_inventory_without_walking(self):
        world = World(3, 1, seed=1)
        human = add_human(world, 1, 0, satiety=SEEK_THRESHOLD)
        human.inventory.add(Item.WHEAT, 1)

        world.update(0.1)

        _, amount = NOURISHMENT[Item.WHEAT]
        self.assertGreater(human.satiety, SEEK_THRESHOLD + amount - 1)
        self.assertEqual(human.inventory.count(Item.WHEAT), 0)
        self.assertEqual(human.tile, (1, 0))

    def test_immature_wheat_is_not_food(self):
        world = World(3, 1, seed=1)
        wheat = world.add_resource(ResourceKind.WHEAT, 2, 0, 0)
        human = add_human(world, 0, 0, satiety=20)

        run(world, 3)

        self.assertEqual(wheat.stage, 0)
        self.assertFalse(human.inventory.has(Item.WHEAT))

    def test_keeps_a_reserve_of_water(self):
        world = World(6, 1, seed=1)
        world.set_terrain(5, 0, Terrain.WATER)
        human = add_human(world, 0, 0)

        run(world, 10)

        self.assertGreaterEqual(human.inventory.count(Item.WATER), RESERVE['hydration'])

    def test_bakes_bread_with_spare_water(self):
        world = World(3, 1, seed=1)
        human = add_human(world, 0, 0)
        human.inventory.add(Item.WHEAT, 2)
        human.inventory.add(Item.WATER, 3)

        run(world, 8)

        self.assertGreaterEqual(human.inventory.count(Item.BREAD), 1)
        self.assertGreaterEqual(human.inventory.count(Item.WATER), 1)

    def test_eats_bread_before_wheat(self):
        world = World(3, 1, seed=1)
        human = add_human(world, 0, 0, satiety=10)
        human.inventory.add(Item.WHEAT, 1)
        human.inventory.add(Item.BREAD, 1)

        world.update(0.1)

        _, amount = NOURISHMENT[Item.BREAD]
        self.assertFalse(human.inventory.has(Item.BREAD))
        self.assertTrue(human.inventory.has(Item.WHEAT))
        self.assertGreater(human.satiety, 10 + amount - 1)

    def test_bread_feeds_more_than_wheat(self):
        self.assertGreater(NOURISHMENT[Item.BREAD][1], NOURISHMENT[Item.WHEAT][1])

    def test_makes_a_spear(self):
        world = World(3, 1, seed=1)
        human = add_human(world, 0, 0)
        human.inventory.add(Item.STONE, 1)
        human.inventory.add(Item.WOOD, 1)

        self.assertTrue(human.start_crafting(Item.SPEAR))
        run(world, 6)

        self.assertTrue(human.armed)
        self.assertFalse(human.inventory.has(Item.STONE))

    def test_cannot_make_a_spear_without_wood(self):
        human = Human(0, 0, 0)
        human.inventory.add(Item.STONE, 1)

        self.assertFalse(human.start_crafting(Item.SPEAR))

    def test_plants_wheat_from_the_inventory(self):
        world = World(3, 1, seed=1)
        human = add_human(world, 1, 0)
        human.inventory.add(Item.WHEAT, 1)

        node = human.plant_wheat(world)

        self.assertIs(world.resource_at(1, 0), node)
        self.assertEqual(node.stage, 0)
        self.assertFalse(human.inventory.has(Item.WHEAT))

        # Bread cannot be planted, and the tile is now taken.
        human.inventory.add(Item.BREAD, 1)
        self.assertIsNone(human.plant_wheat(world))

    def test_satiety_never_passes_full(self):
        world = World(3, 1, seed=1)
        human = add_human(world, 0, 0, satiety=SEEK_THRESHOLD)
        human.inventory.add(Item.WHEAT, 5)

        run(world, 2)

        self.assertLessEqual(human.satiety, FULL)

    def test_dies_without_water(self):
        world = World(3, 3, seed=1)
        human = add_human(world, 1, 1, hydration=1)

        run(world, 2)

        self.assertFalse(human.alive)

        # The dead stay where they fell.
        position = (human.x, human.y)
        run(world, 2)
        self.assertEqual((human.x, human.y), position)

    def test_same_seed_same_story(self):
        def story(seed):
            world = generate_world(40, 30, seed=seed, humans=6)
            run(world, 20 * 60)

            return [(h.x, h.y, h.satiety, h.hydration, h.alive, h.inventory) for h in world.humans]

        self.assertEqual(story(5), story(5))

    def test_humans_spawn_on_land(self):
        world = generate_world(40, 30, seed=2, humans=20)

        self.assertEqual(len(world.humans), 20)

        for human in world.humans:
            self.assertTrue(world.terrain_at(*human.tile).walkable)


if __name__ == '__main__':
    unittest.main()
