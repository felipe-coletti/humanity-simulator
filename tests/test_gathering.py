import unittest

from simulation.economy import Inventory, Item
from simulation.world import GROWTH, ResourceKind, Terrain, World
from simulation.world.gathering import YIELD, can_gather, gather
from simulation.world.resources import DEPOSITS


class InventoryTest(unittest.TestCase):
    def test_adds_only_what_fits(self):
        inventory = Inventory(capacity=5)

        self.assertEqual(inventory.add(Item.STONE, 3), 3)
        self.assertEqual(inventory.add(Item.WOOD, 4), 2)
        self.assertEqual(inventory.space, 0)

        # Nothing fits: the item does not show up with 0 units.
        self.assertEqual(inventory.add(Item.WATER, 1), 0)
        self.assertEqual([item for item, _ in inventory.items()], [Item.STONE, Item.WOOD])

    def test_removes_only_what_is_there(self):
        inventory = Inventory()
        inventory.add(Item.WATER, 2)

        self.assertFalse(inventory.remove(Item.WATER, 3))
        self.assertTrue(inventory.remove(Item.WATER, 2))
        self.assertEqual(inventory.items(), [])


class GatheringTest(unittest.TestCase):
    def test_water_from_the_shore(self):
        world = World(3, 1)
        world.set_terrain(2, 0, Terrain.WATER)

        self.assertFalse(can_gather(world, 0, 0, Item.WATER))
        self.assertEqual(gather(world, 1, 0, Item.WATER), YIELD[Item.WATER])

        # Water never runs out.
        for _ in range(50):
            self.assertEqual(gather(world, 1, 0, Item.WATER), YIELD[Item.WATER])

    def test_plants_yield_only_when_mature_and_regrow(self):
        world = World(2, 1)
        tree = world.add_resource(ResourceKind.TREE, 0, 0, 0)

        self.assertEqual(gather(world, 0, 0, Item.WOOD), 0)

        tree.stage = GROWTH[ResourceKind.TREE].stages - 1
        self.assertEqual(gather(world, 0, 0, Item.WOOD), YIELD[Item.WOOD])
        self.assertEqual(tree.stage, 0)
        self.assertIs(world.resource_at(0, 0), tree)

    def test_wrong_item_for_the_resource(self):
        world = World(1, 1)
        world.add_resource(ResourceKind.STONE, 0, 0)

        self.assertEqual(gather(world, 0, 0, Item.WOOD), 0)

    def test_stone_runs_out(self):
        world = World(1, 1)
        world.add_resource(ResourceKind.STONE, 0, 0)
        total = 0

        while world.resource_at(0, 0) is not None:
            total += gather(world, 0, 0, Item.STONE)

        self.assertEqual(total, DEPOSITS[ResourceKind.STONE] * YIELD[Item.STONE])


if __name__ == '__main__':
    unittest.main()
