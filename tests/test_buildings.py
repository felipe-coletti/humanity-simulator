import unittest

from simulation.agents import Human
from simulation.humanity.economy import Item
from simulation.humanity.territory.buildings import STORE_COST, STORE_LIMIT, bring_wood, room
from simulation.world import ResourceKind, World
from simulation.world.events import Kind
from simulation.world.farming import can_plant
from simulation.world.pathfinding import find_path


class StoreBuildingTest(unittest.TestCase):
    def setUp(self):
        self.world = World(30, 30, seed=1)
        self.ruler = Human(0, 10, 10)
        self.ruler.inventory.add(Item.SPEAR, 1)
        self.world.humans.append(self.ruler)
        self.territory = self.world.territories.claim(self.ruler.id, Item.STONE, (10, 10))

    def test_an_unbuilt_store_keeps_only_so_much_gathered(self):
        self.assertEqual(room(self.territory), STORE_LIMIT)
        self.territory.store.add(Item.STONE, STORE_LIMIT)
        self.assertEqual(room(self.territory), 0)

    def test_enough_wood_builds_the_store(self):
        self.assertEqual(bring_wood(self.world, self.territory, STORE_COST - 1), STORE_COST - 1)
        self.assertIsNone(self.territory.site)

        # Only what is missing is used.
        self.assertEqual(bring_wood(self.world, self.territory, 5), 1)
        self.assertIsNotNone(self.territory.site)
        self.assertEqual(self.world.events.count(Kind.BUILT), 1)
        self.assertEqual(room(self.territory), float('inf'))

        # Built once.
        bring_wood(self.world, self.territory, 5)
        self.assertEqual(self.world.events.count(Kind.BUILT), 1)

    def test_the_lower_tiles_block_the_way_and_the_door_is_below(self):
        bring_wood(self.world, self.territory, STORE_COST)
        sx, sy = self.territory.site

        self.assertEqual(self.territory.door, (sx, sy + 2))
        self.assertIsNone(find_path(self.world, (sx, sy + 3), lambda x, y: (x, y) == (sx, sy + 1)))
        self.assertIsNotNone(find_path(self.world, (sx - 1, sy), lambda x, y: (x, y) == (sx + 2, sy)))
        self.assertFalse(can_plant(self.world, sx, sy))

    def test_it_is_built_where_nothing_stands(self):
        self.world.add_resource(ResourceKind.STONE, 10, 10)
        bring_wood(self.world, self.territory, STORE_COST)
        sx, sy = self.territory.site

        self.assertNotIn((10, 10), {(sx, sy), (sx + 1, sy), (sx, sy + 1), (sx + 1, sy + 1), (sx, sy + 2)})

    def test_it_falls_with_its_territory(self):
        bring_wood(self.world, self.territory, STORE_COST)
        sx, sy = self.territory.site
        self.world.territories.release(self.territory)

        self.assertFalse(self.world.territories.blocked)
        self.assertTrue(can_plant(self.world, sx, sy + 1))

    def test_a_ruler_brings_wood_for_its_store(self):
        self.world.add_resource(ResourceKind.TREE, 14, 10, 5)

        for _ in range(1200):
            self.world.update(0.1)

        self.assertGreater(self.territory.wood, 0)


if __name__ == '__main__':
    unittest.main()
