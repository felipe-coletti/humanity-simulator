import unittest

from simulation.agents import Human
from simulation.agents.family import CHILDHOOD
from simulation.agents.knowledge import HOME_REACH
from simulation.humanity.economy import Item
from simulation.world import GROWTH, ResourceKind, World


RIPE = GROWTH[ResourceKind.WHEAT].stages - 1


def planted(world):
    return [tile for tile, node in world.resources.items() if node.kind is ResourceKind.WHEAT and node.stage == 0]


def add_human(world, x, y, **attributes):
    human = Human(len(world.humans), x, y, **attributes)
    world.humans.append(human)
    human.learn_map(world)

    return human


class FreeTest(unittest.TestCase):
    def setUp(self):
        self.world = World(60, 40, seed=1)
        self.human = add_human(self.world, 30, 20)
        self.human.inventory.add(Item.WHEAT, 4)

    def test_with_no_wheat_near_home_it_plants_its_spare_there(self):
        self.assertTrue(self.human._plant(self.world))

        [(x, y)] = planted(self.world)
        hx, hy = self.human.home

        self.assertLessEqual(max(abs(x - hx), abs(y - hy)), HOME_REACH)

    def test_with_a_plant_for_each_it_feeds_it_does_not(self):
        self.world.add_resource(ResourceKind.WHEAT, 32, 20, RIPE)
        self.human._look(self.world)

        self.assertFalse(self.human._plant(self.world))

    def test_each_child_it_raises_wants_a_plant_too(self):
        self.world.add_resource(ResourceKind.WHEAT, 32, 20, RIPE)
        add_human(self.world, 31, 20, grows_at=CHILDHOOD, raised_by=self.human.id)
        self.human._look(self.world)

        self.assertTrue(self.human._plant(self.world))

    def test_it_does_not_plant_in_a_ruler_s_land(self):
        ruler = add_human(self.world, 5, 5)
        territory = self.world.territories.claim(ruler.id, Item.WOOD, (30, 20))

        self.assertTrue(self.human._plant(self.world))
        self.assertNotIn(self.human.path[-1], territory.tiles)

    def test_without_spare_wheat_it_does_not(self):
        self.human.inventory.remove(Item.WHEAT, 4)

        self.assertFalse(self.human._plant(self.world))


class RulersTest(unittest.TestCase):
    def setUp(self):
        self.world = World(60, 40, seed=1)
        self.ruler = add_human(self.world, 30, 20)
        self.territory = self.world.territories.claim(self.ruler.id, Item.WHEAT, (30, 20))

    def test_the_wheat_ruler_plants_when_its_field_is_short(self):
        self.ruler.inventory.add(Item.WHEAT, 4)

        self.assertTrue(self.ruler._plant(self.world))
        self.assertEqual(len(planted(self.world)), 1)
        self.assertIn(planted(self.world)[0], self.territory.tiles)

    def test_a_worker_plants_in_its_ruler_s_land_from_the_store(self):
        worker = add_human(self.world, 31, 20, employer=self.ruler.id)
        self.territory.store.add(Item.WHEAT, 40)

        self.assertTrue(worker._plant(self.world))
        self.assertEqual(self.territory.store.count(Item.WHEAT), 39)
        self.assertIn(planted(self.world)[0], self.territory.tiles)

    def test_a_ruler_counts_its_workers(self):
        for (x, y) in list(self.territory.tiles)[:2]:
            self.world.add_resource(ResourceKind.WHEAT, x, y, RIPE)

        self.ruler._look(self.world)
        self.ruler.inventory.add(Item.WHEAT, 4)

        self.assertFalse(self.ruler._plant(self.world))

        for x in range(3):
            add_human(self.world, 40 + x, 30, employer=self.ruler.id)

        self.assertTrue(self.ruler._plant(self.world))


class OtherRulersTest(unittest.TestCase):
    def setUp(self):
        self.world = World(60, 40, seed=1)
        self.ruler = add_human(self.world, 30, 20)
        self.territory = self.world.territories.claim(self.ruler.id, Item.WOOD, (30, 20))
        self.territory.store.add(Item.WHEAT, 40)

    def test_a_ruler_of_something_else_plants_its_wheat_too(self):
        self.ruler.inventory.add(Item.WHEAT, 4)

        self.assertTrue(self.ruler._plant(self.world))
        self.assertIn(planted(self.world)[0], self.territory.tiles)

    def test_and_so_do_its_workers(self):
        worker = add_human(self.world, 31, 20, employer=self.ruler.id)

        self.assertTrue(worker._plant(self.world))
        self.assertEqual(self.territory.store.count(Item.WHEAT), 39)

if __name__ == '__main__':
    unittest.main()
