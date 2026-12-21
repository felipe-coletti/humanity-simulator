import unittest

from simulation.world import GROWTH, ResourceKind, Terrain, World, generate_world


class GenerationTest(unittest.TestCase):
    def test_same_seed_same_world(self):
        a = generate_world(60, 40, seed=7)
        b = generate_world(60, 40, seed=7)

        self.assertEqual(a.terrain, b.terrain)
        self.assertEqual(a.resources, b.resources)

    def test_every_resource_kind_exists(self):
        for seed in range(20):
            world = generate_world(60, 40, seed=seed)
            kinds = {node.kind for node in world.resources.values()}

            self.assertEqual(kinds, set(ResourceKind), f'seed {seed}')

    def test_water_exists_and_has_no_resources(self):
        world = generate_world(60, 40, seed=3)
        water = [
            (x, y)
            for y in range(world.height)
            for x in range(world.width)
            if world.terrain_at(x, y) is Terrain.WATER
        ]

        self.assertTrue(water)

        for tile in water:
            self.assertNotIn(tile, world.resources)


class WorldTest(unittest.TestCase):
    def test_cannot_place_on_water_or_occupied_tile(self):
        world = World(4, 4)
        world.set_terrain(0, 0, Terrain.WATER)

        self.assertIsNone(world.add_resource(ResourceKind.STONE, 0, 0))
        self.assertIsNotNone(world.add_resource(ResourceKind.STONE, 1, 1))
        self.assertIsNone(world.add_resource(ResourceKind.TREE, 1, 1))
        self.assertIsNone(world.add_resource(ResourceKind.TREE, 9, 9))

    def test_water_removes_resource(self):
        world = World(4, 4)
        world.add_resource(ResourceKind.TREE, 2, 2)
        world.set_terrain(2, 2, Terrain.WATER)

        self.assertIsNone(world.resource_at(2, 2))


class GrowthTest(unittest.TestCase):
    def test_wheat_grows_and_stops_when_mature(self):
        world = World(2, 2)
        wheat = world.add_resource(ResourceKind.WHEAT, 0, 0)
        growth = GROWTH[ResourceKind.WHEAT]

        world.update(growth.seconds_per_stage * 1.5)
        self.assertEqual(wheat.stage, 1)

        world.update(growth.seconds_per_stage * 100)
        self.assertEqual(wheat.stage, growth.stages - 1)
        self.assertTrue(wheat.mature)

    def test_stone_does_not_grow(self):
        world = World(2, 2)
        stone = world.add_resource(ResourceKind.STONE, 0, 0)

        world.update(1000)
        self.assertEqual(stone.stage, 0)
        self.assertTrue(stone.mature)


if __name__ == '__main__':
    unittest.main()
