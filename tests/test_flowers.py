import unittest

from simulation.agents import Human
from simulation.agents.trading import earning_rate
from simulation.humanity.economy import Item
from simulation.world import GROWTH, ResourceKind, World
from simulation.world.crafting import craft
from simulation.world.farming import FERTILIZER_GROWTH, GRAVE_GROWTH, plant, spread_flowers
from simulation.world.gathering import gather


class FlowerTest(unittest.TestCase):
    def setUp(self):
        self.world = World(20, 20, seed=1)

    def flowers(self):
        return sum(node.kind is ResourceKind.FLOWER for node in self.world.resources.values())

    def test_picking_a_flower_removes_it(self):
        self.world.add_resource(ResourceKind.FLOWER, 3, 3)

        self.assertEqual(gather(self.world, 3, 3, Item.FLOWER), 1)
        self.assertIsNone(self.world.resource_at(3, 3))

    def test_flowers_spread_only_from_flowers(self):
        for _ in range(100):
            spread_flowers(self.world)

        self.assertEqual(self.flowers(), 0)

        self.world.add_resource(ResourceKind.FLOWER, 10, 10)

        for _ in range(100):
            spread_flowers(self.world)

        self.assertGreater(self.flowers(), 1)

    def test_two_flowers_make_fertilizer(self):
        human = Human(0, 1, 1)
        human.inventory.add(Item.FLOWER, 2)

        self.assertTrue(craft(human.inventory, Item.FERTILIZER))
        self.assertEqual(human.inventory.count(Item.FERTILIZER), 1)
        self.assertFalse(human.inventory.has(Item.FLOWER))

    def test_fertilized_wheat_grows_faster_than_plain_and_slower_than_on_a_grave(self):
        plain = plant(self.world, 2, 2)
        fertilized = plant(self.world, 4, 2, fertilized=True)
        self.world.graves[(6, 2)] = 0
        grave = plant(self.world, 6, 2, fertilized=True)

        self.assertEqual(plain.growth_rate, 1.0)
        self.assertEqual(fertilized.growth_rate, FERTILIZER_GROWTH)
        self.assertEqual(grave.growth_rate, GRAVE_GROWTH)
        self.assertLess(1.0, FERTILIZER_GROWTH)
        self.assertLess(FERTILIZER_GROWTH, GRAVE_GROWTH)

    def test_fertilizer_lasts_until_the_harvest(self):
        node = plant(self.world, 2, 2, fertilized=True)
        node.stage = GROWTH[ResourceKind.WHEAT].stages - 1

        gather(self.world, 2, 2, Item.WHEAT)

        self.assertEqual(node.growth_rate, 1.0)
        self.assertFalse(node.fertilized)

    def test_fertilizer_is_worth_its_two_flowers(self):
        from simulation.humanity.economy.prices import value

        self.assertEqual(value(self.world, Item.FERTILIZER), 2 * value(self.world, Item.FLOWER))
        self.assertGreater(earning_rate(self.world, Item.FERTILIZER), 0)


class PlantingTest(unittest.TestCase):
    def test_a_ruler_plants_with_fertilizer_from_its_store(self):
        world = World(30, 20, seed=1)
        wheat_ruler = Human(0, 25, 15)
        world.humans.append(wheat_ruler)
        world.territories.claim(wheat_ruler.id, Item.WHEAT, (25, 15))
        ruler = Human(1, 5, 5)
        ruler.inventory.add(Item.SPEAR, 1)
        ruler.inventory.add(Item.WHEAT, 4)
        ruler.inventory.add(Item.WATER, 4)
        world.humans.append(ruler)
        territory = world.territories.claim(ruler.id, Item.STONE, (5, 5))
        territory.store.add(Item.FERTILIZER, 1)

        node = None

        for _ in range(600):
            world.update(0.1)
            node = next(
                (
                    n
                    for (x, y), n in world.resources.items()
                    if n.kind is ResourceKind.WHEAT and (x, y) in territory.tiles
                ),
                None,
            )

            if node is not None:
                break

        self.assertIsNotNone(node)
        self.assertEqual(node.growth_rate, FERTILIZER_GROWTH)
        self.assertFalse(territory.store.has(Item.FERTILIZER))


if __name__ == '__main__':
    unittest.main()
