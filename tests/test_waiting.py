import unittest

from simulation.agents import Human
from simulation.agents.common import SEEK_THRESHOLD, Goal
from simulation.humanity.economy import Item
from simulation.world import GROWTH, ResourceKind, Terrain, World


def add_human(world, x, y, **attributes):
    human = Human(len(world.humans), x, y, **attributes)
    world.humans.append(human)

    return human


class WaitingTest(unittest.TestCase):
    def setUp(self):
        self.world = World(60, 10, seed=1)

        for x in range(60):
            self.world.set_terrain(x, 0, Terrain.WATER)

        # One green plant, a stage from ripe, next to the hungry human.
        self.plant = self.world.add_resource(ResourceKind.WHEAT, 3, 5, GROWTH[ResourceKind.WHEAT].stages - 2)

        # A store selling bread at the far end.
        ruler = add_human(self.world, 59, 9)
        ruler.inventory.add(Item.SPEAR, 1)
        self.territory = self.world.territories.claim(ruler.id, Item.STONE, (55, 5))
        self.territory.store.add(Item.BREAD, 10)

    def test_it_waits_for_green_wheat_that_ripens_before_the_store_is_reached(self):
        human = add_human(self.world, 1, 5, satiety=SEEK_THRESHOLD - 1)
        human.inventory.add(Item.FLOWER, 5)
        self.world.update(0.1)

        self.assertIs(human.goal, Goal.WAIT)

        for _ in range(300):
            self.world.update(0.1)

        self.assertGreater(human.satiety, SEEK_THRESHOLD - 1)
        self.assertEqual(self.plant.stage, 0)

    def test_it_does_not_wait_only_to_fill_its_reserve(self):
        human = add_human(self.world, 1, 5)
        human.inventory.add(Item.FLOWER, 5)
        self.world.update(0.1)

        self.assertIsNot(human.goal, Goal.WAIT)

    def test_it_goes_to_the_store_when_the_store_is_nearer(self):
        self.plant.growth_rate = 0.01
        human = add_human(self.world, 1, 5, satiety=SEEK_THRESHOLD - 1)
        human.inventory.add(Item.FLOWER, 5)
        self.world.update(0.1)

        self.assertIs(human.goal, Goal.TRADE)


if __name__ == '__main__':
    unittest.main()
