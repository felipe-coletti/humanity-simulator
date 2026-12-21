import unittest

from simulation.agents import Human
from simulation.agents.human import RULER_SIGHT
from simulation.economy import Item
from simulation.world import GROWTH, ResourceKind, World


def run(world, seconds, step=0.1):
    for _ in range(round(seconds / step)):
        world.update(step)


def add_human(world, x, y, **attributes):
    human = Human(len(world.humans), x, y, **attributes)
    world.humans.append(human)

    return human


class DisobedienceTest(unittest.TestCase):
    def setUp(self):
        self.world = World(60, 20, seed=1)
        self.ruler = add_human(self.world, 55, 15)
        self.ruler.inventory.add(Item.SPEAR, 1)
        self.territory = self.world.territories.claim(self.ruler.id, Item.STONE, (10, 10), size=20)
        self.world.add_resource(ResourceKind.STONE, 12, 10)
        self.worker = add_human(self.world, 10, 10, employer=self.ruler.id, defiant=True)

    def test_a_defiant_worker_hides_stone(self):
        self.worker.deposit_to = self.territory.id
        self.worker._go_gather_for(self.territory, Item.STONE, self.world)

        run(self.world, 6)

        self.assertTrue(self.worker.inventory.has(Item.STONE))
        self.assertGreater(self.world.broken_rules, 0)

    def test_the_ruler_catches_what_it_sees(self):
        self.worker.inventory.add(Item.STONE, 2)
        self.ruler.x, self.ruler.y = 10 + RULER_SIGHT, 10

        self.assertTrue(self.worker._risk(self.world))
        self.assertIsNone(self.worker.employer)
        self.assertFalse(self.worker.defiant)
        self.assertFalse(self.worker.inventory.has(Item.STONE))
        self.assertEqual(self.territory.store.count(Item.STONE), 2)
        self.assertEqual(self.world.caught, 1)

    def test_out_of_sight_nothing_happens(self):
        self.ruler.x, self.ruler.y = 10 + RULER_SIGHT + 1, 10

        self.assertFalse(self.worker._risk(self.world))
        self.assertEqual(self.worker.employer, self.ruler.id)

    def test_armed_a_worker_leaves_and_seeks_power(self):
        self.worker.inventory.add(Item.STONE, 1)
        self.worker.inventory.add(Item.WOOD, 1)

        self.assertTrue(self.worker._defy(self.world))

        run(self.world, 6)

        self.assertTrue(self.worker.armed)
        self.assertIsNone(self.worker.employer)
        self.assertTrue(self.worker.aspiring)

    def test_a_defiant_worker_gathers_for_itself(self):
        self.world.add_resource(ResourceKind.WHEAT, 8, 10, GROWTH[ResourceKind.WHEAT].stages - 1)

        self.assertTrue(self.worker._may_gather_at(self.world, 8, 10, Item.WHEAT, for_ruler=False))

        self.worker.defiant = False
        self.assertFalse(self.worker._may_gather_at(self.world, 8, 10, Item.WHEAT, for_ruler=False))

    def test_trade_in_secret_with_another_rulers_worker(self):
        other_ruler = add_human(self.world, 55, 5)
        self.world.territories.claim(other_ruler.id, Item.WOOD, (40, 10))
        partner = add_human(self.world, 11, 10, employer=other_ruler.id)
        partner.inventory.add(Item.WOOD, 2)
        self.worker.inventory.add(Item.STONE, 3)

        # Neither ruler is near.
        self.assertTrue(self.worker._go_trade_in_secret(self.world, Item.WOOD))
        run(self.world, 1)

        self.assertTrue(self.worker.inventory.has(Item.WOOD))
        self.assertTrue(partner.inventory.has(Item.STONE))

    def test_loyal_workers_do_not_defy_without_ambition_or_hardship(self):
        loyal = add_human(self.world, 9, 9, employer=self.ruler.id)

        for _ in range(100):
            self.assertFalse(loyal._defy(self.world))

        self.assertFalse(loyal.defiant)


if __name__ == '__main__':
    unittest.main()
