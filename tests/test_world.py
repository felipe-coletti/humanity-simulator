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



class GraveTest(unittest.TestCase):
    def setUp(self):
        from simulation.agents import Human

        self.world = World(10, 10)
        self.dead = []

        for i in range(3):
            human = Human(i, 5, 5, hydration=0.01)
            self.world.humans.append(human)
            self.dead.append(human)

    def test_one_grave_per_tile(self):
        self.world.update(0.1)

        graves = [human.grave for human in self.dead]

        self.assertTrue(all(not human.alive for human in self.dead))
        self.assertEqual(len(set(graves)), 3)
        self.assertEqual(graves[0], (5, 5))

        # The others go to the nearest empty tiles.
        for x, y in graves[1:]:
            self.assertEqual(abs(x - 5) + abs(y - 5), 1)

    def test_not_on_water_or_resources(self):
        self.world.set_terrain(5, 4, Terrain.WATER)
        self.world.add_resource(ResourceKind.WHEAT, 4, 5, 0)
        self.world.update(0.1)

        graves = {human.grave for human in self.dead}

        self.assertNotIn((5, 4), graves)
        self.assertNotIn((4, 5), graves)
        self.assertEqual(graves, {(5, 5), (6, 5), (5, 6)})

    def test_wheat_on_a_grave_grows_faster_and_uses_it_up(self):
        from simulation.world.farming import GRAVE_GROWTH, plant

        self.world.update(0.1)
        grave = self.dead[0].grave
        node = plant(self.world, *grave)
        normal = GROWTH[ResourceKind.WHEAT]
        ripe = (normal.stages - 1) * normal.seconds_per_stage / GRAVE_GROWTH

        for _ in range(round(ripe * 10) - 5):
            self.world.update(0.1)

        self.assertFalse(node.mature)
        self.assertIn(grave, self.world.graves)

        for _ in range(10):
            self.world.update(0.1)

        self.assertTrue(node.mature)
        self.assertNotIn(grave, self.world.graves)
        self.assertIsNone(self.dead[0].grave)
        self.assertEqual(node.growth_rate, 1)

        # Used up, not buried again.
        self.world.update(0.1)
        self.assertIsNone(self.dead[0].grave)

    def test_wheat_elsewhere_grows_at_the_normal_pace(self):
        from simulation.world.farming import plant

        self.assertEqual(plant(self.world, 0, 0).growth_rate, 1)


if __name__ == '__main__':
    unittest.main()
