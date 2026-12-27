import unittest

from simulation.agents import Human
from simulation.mindsets.christmas import CHRISTMAS
from simulation.humanity.economy import Item
from simulation.humanity.territory.buildings import STORE_COST, build
from simulation.world import Terrain, World


def add_human(world, x, y, **attributes):
    human = Human(len(world.humans), x, y, **attributes)
    world.humans.append(human)

    return human


class SurplusTest(unittest.TestCase):
    def setUp(self):
        self.world = World(30, 20, seed=1)
        self.ruler = add_human(self.world, 10, 10)
        self.territory = self.world.territories.claim(self.ruler.id, Item.WOOD, (10, 10))
        self.territory.wood = STORE_COST
        build(self.world, self.territory)

    def test_a_ruler_leaves_any_good_beyond_its_reserve_and_what_it_pays_with(self):
        self.ruler.inventory.add(Item.WATER, 5)
        self.ruler.inventory.add(Item.STONE, 4)
        self.ruler._tend_store(self.world)

        self.assertEqual(self.territory.store.count(Item.WATER), 3)
        self.assertEqual(self.territory.store.count(Item.STONE), 2)

    def test_what_it_set_aside_to_pay_with_stays_with_it(self):
        self.ruler.inventory.add(Item.STONE, 4)
        self.ruler.set_aside = {Item.STONE: 4}
        self.ruler._tend_store(self.world)

        self.assertEqual(self.ruler.inventory.count(Item.STONE), 4)

    def test_a_worker_keeps_what_it_carries_any_other_day(self):
        worker = add_human(self.world, 11, 10, employer=self.ruler.id)
        worker.inventory.add(Item.STONE, 4)
        worker._tend_store(self.world)

        self.assertEqual(worker.inventory.count(Item.STONE), 4)

    def test_on_christmas_a_worker_leaves_its_surplus_too(self):
        self.world.mindset = CHRISTMAS
        worker = add_human(self.world, 11, 10, employer=self.ruler.id)
        worker.inventory.add(Item.STONE, 4)
        worker._tend_store(self.world)

        self.assertEqual(worker.inventory.count(Item.STONE), 2)


class KeepTest(unittest.TestCase):
    def test_with_workers_and_no_water_in_the_store_they_gather_it_for_the_store(self):
        world = World(30, 20, seed=1)
        ruler = add_human(world, 10, 10)
        territory = world.territories.claim(ruler.id, Item.WOOD, (10, 10))
        add_human(world, 11, 10, employer=ruler.id)
        territory.store.add(Item.BREAD, 3)
        world.set_terrain(16, 10, Terrain.WATER)
        ruler.learn_map(world)

        self.assertTrue(ruler._gather_keep(territory, world))
        self.assertIs(ruler.target_item, Item.WATER)
        self.assertEqual(ruler.deposit_to, territory.id)

    def test_without_workers_they_do_not(self):
        world = World(30, 20, seed=1)
        ruler = add_human(world, 10, 10)
        territory = world.territories.claim(ruler.id, Item.WOOD, (10, 10))
        ruler.learn_map(world)

        self.assertFalse(ruler._gather_keep(territory, world))


if __name__ == '__main__':
    unittest.main()
