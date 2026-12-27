import unittest

from simulation.agents import Human
from simulation.mindsets.christmas import CHRISTMAS
from simulation.humanity.economy import Item
from simulation.world import ResourceKind, World
from simulation.world.graves import holds


def add_human(world, x, y, **attributes):
    human = Human(len(world.humans), x, y, **attributes)
    world.humans.append(human)

    return human


def bury(world, human):
    human.alive = False
    world.bury(human)

    return human.grave


class BurialTest(unittest.TestCase):
    def test_what_the_dead_carried_stays_in_the_grave(self):
        world = World(20, 20, seed=1)
        dead = add_human(world, 5, 5)
        dead.inventory.add(Item.BREAD, 2)
        dead.load.add(Item.WOOD, 3)
        tile = bury(world, dead)

        self.assertEqual(world.grave_goods[tile], {Item.BREAD: 2, Item.WOOD: 3})
        self.assertEqual(dead.inventory.total + dead.load.total, 0)

    def test_wheat_that_uses_the_grave_up_uses_its_goods_up_too(self):
        world = World(20, 20, seed=1)
        dead = add_human(world, 5, 5)
        dead.inventory.add(Item.WATER, 1)
        tile = bury(world, dead)
        node = world.add_resource(ResourceKind.WHEAT, *tile)
        node.growth_rate = 2.0
        node.stage = node.max_stage
        world.update(0.1)

        self.assertNotIn(tile, world.grave_goods)


class TakingTest(unittest.TestCase):
    def setUp(self):
        self.world = World(30, 20, seed=1)
        dead = add_human(self.world, 8, 5)
        dead.inventory.add(Item.BREAD, 2)
        self.grave = bury(self.world, dead)
        self.hungry = add_human(self.world, 5, 5, satiety=40)
        self.hungry.learn_map(self.world)

    def test_the_hungry_take_food_from_a_grave_they_know(self):
        self.assertTrue(self.hungry._provide('satiety', self.world, urgent=True))
        self.assertTrue(self.hungry.from_grave)
        self.assertIs(self.hungry.target_item, Item.BREAD)

        for _ in range(200):
            self.world.update(0.1)

        self.assertFalse(holds(self.world, *self.grave, Item.BREAD))

    def test_a_grave_seen_once_is_remembered_with_what_it_held(self):
        human = add_human(self.world, 25, 15)
        human.seen = None
        human.x, human.y = self.grave[0] + 1, self.grave[1]
        human._look(self.world)
        human.x, human.y = 28, 18
        human.looked_from = None
        human._look(self.world)
        human._remember(self.world, *self.grave)

        self.assertTrue(human._believes_in_grave(self.world, *self.grave, Item.BREAD))

    def test_on_someone_elses_land_only_by_stealing(self):
        owner = add_human(self.world, 9, 5)
        self.world.territories.claim(owner.id, Item.STONE, self.grave)

        self.assertFalse(self.hungry._may_take_from(self.world, *self.grave, Item.BREAD, for_ruler=False))

    def test_on_christmas_another_way_comes_first(self):
        self.world.mindset = CHRISTMAS
        node = self.world.add_resource(ResourceKind.WHEAT, 4, 5)
        node.stage = node.max_stage
        self.hungry.learn_map(self.world)

        self.assertTrue(self.hungry._provide('satiety', self.world, urgent=True))
        self.assertFalse(self.hungry.from_grave)

    def test_on_christmas_a_grave_when_there_is_no_other_way(self):
        self.world.mindset = CHRISTMAS

        self.assertTrue(self.hungry._provide('satiety', self.world, urgent=True))
        self.assertTrue(self.hungry.from_grave)


class StoreTest(unittest.TestCase):
    def test_a_ruler_carries_what_lies_in_its_graves_to_the_store(self):
        world = World(30, 20, seed=1)
        ruler = add_human(world, 10, 10)
        territory = world.territories.claim(ruler.id, Item.WATER, (10, 10))
        dead = add_human(world, 11, 10)
        dead.inventory.add(Item.WATER, 2)
        grave = bury(world, dead)
        ruler.learn_map(world)

        self.assertIn(grave, territory.tiles)
        self.assertTrue(ruler._go_gather_into(territory, world))
        self.assertTrue(ruler.from_grave)
        self.assertEqual(ruler.deposit_to, territory.id)


if __name__ == '__main__':
    unittest.main()
