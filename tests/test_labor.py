import unittest

from simulation.agents import Human
from simulation.agents.human import SEEK_THRESHOLD
from simulation.economy import Item
from simulation.territory import may_gather
from simulation.world import GROWTH, ResourceKind, Terrain, World


def run(world, seconds, step=0.1):
    for _ in range(round(seconds / step)):
        world.update(step)


def add_human(world, x, y, **attributes):
    human = Human(len(world.humans), x, y, **attributes)
    world.humans.append(human)

    return human


class LaborTest(unittest.TestCase):
    def setUp(self):
        # Everything belongs to one ruler: wheat, water, every tile.
        self.world = World(10, 10, seed=1)

        for x in range(10):
            self.world.set_terrain(x, 0, Terrain.WATER)

        for x in range(2, 8):
            self.world.add_resource(ResourceKind.WHEAT, x, 5, GROWTH[ResourceKind.WHEAT].stages - 1)

        self.ruler = add_human(self.world, 9, 9)
        self.ruler.inventory.add(Item.SPEAR, 1)
        self.territory = self.world.territories.claim(self.ruler.id, Item.WHEAT, (5, 5), size=20)
        self.territory.store.add(Item.WHEAT, 10)
        self.territory.store.add(Item.WATER, 10)

    def test_with_nothing_left_the_unarmed_offer_to_work(self):
        worker = add_human(self.world, 0, 9, satiety=SEEK_THRESHOLD - 1)

        run(self.world, 15)

        self.assertEqual(worker.employer, self.ruler.id)
        self.assertGreater(worker.satiety, SEEK_THRESHOLD - 1)

    def test_with_something_to_pay_they_buy_instead(self):
        self.world.territories.claim(99, Item.STONE, (0, 0), size=1)
        buyer = add_human(self.world, 0, 9, satiety=SEEK_THRESHOLD - 1)
        buyer.inventory.add(Item.WOOD, 5)

        run(self.world, 15)

        self.assertIsNone(buyer.employer)
        self.assertGreater(self.world.trades, 0)

    def test_the_armed_never_offer_to_work(self):
        armed = add_human(self.world, 0, 9, satiety=SEEK_THRESHOLD - 1)
        armed.inventory.add(Item.SPEAR, 1)

        run(self.world, 15)

        self.assertIsNone(armed.employer)

    def test_work_goes_to_the_ruler(self):
        worker = add_human(self.world, 5, 6, employer=self.ruler.id)
        before = self.territory.store.count(Item.WHEAT)

        run(self.world, 20)

        self.assertGreater(self.territory.store.count(Item.WHEAT), before)
        self.assertFalse(worker.inventory.has(Item.WHEAT) and worker.inventory.count(Item.WHEAT) > 2)

    def test_the_keep_is_only_the_reserve(self):
        worker = add_human(self.world, 5, 5, employer=self.ruler.id)

        self.world.update(0.1)

        self.assertLessEqual(worker.inventory.count(Item.WHEAT) + worker.inventory.count(Item.BREAD), 2)
        self.assertLessEqual(worker.inventory.count(Item.WATER), 2)

    def test_workers_gather_inside_only_for_the_ruler(self):
        worker = add_human(self.world, 5, 5, employer=self.ruler.id)

        self.assertFalse(may_gather(self.world, worker, 5, 5))
        self.assertTrue(may_gather(self.world, worker, 5, 5, for_ruler=True))

        stranger = add_human(self.world, 5, 5)
        self.assertFalse(may_gather(self.world, stranger, 5, 5, for_ruler=True))

    def test_ruler_stops_working_with_workers(self):
        add_human(self.world, 5, 6, employer=self.ruler.id)
        self.territory.store.remove(Item.WHEAT, 10)

        run(self.world, 20)

        self.assertEqual(self.ruler.deposit_to, None)
        self.assertNotIn('work', self.ruler.activity)

    def test_workers_are_freed_when_the_ruler_dies(self):
        worker = add_human(self.world, 5, 6, employer=self.ruler.id)
        self.ruler.die()

        self.world.update(0.1)

        self.assertIsNone(worker.employer)
        self.assertEqual(len(self.world.territories), 0)

    def test_workers_do_not_seek_power(self):
        worker = add_human(self.world, 5, 6, employer=self.ruler.id, aspiring=True, ambition=1.0)

        run(self.world, 30)

        self.assertFalse(worker.armed)
        self.assertIsNone(self.world.territories.of(worker.id))


if __name__ == '__main__':
    unittest.main()
