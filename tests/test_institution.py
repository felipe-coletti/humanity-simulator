import unittest

from simulation.agents import Human
from simulation.agents.common import STOCK_CAP, STOCK_TARGET, stock_target
from simulation.humanity.economy import Item
from simulation.humanity.economy.prices import FORCE_MULTIPLIER, value
from simulation.humanity.territory import may_buy
from simulation.world import World


def add_human(world, x, y, **attributes):
    human = Human(len(world.humans), x, y, **attributes)
    world.humans.append(human)

    return human


class InstitutionTest(unittest.TestCase):
    def setUp(self):
        self.world = World(60, 60, seed=1)
        self.rulers = [add_human(self.world, 59, i) for i in range(4)]

    def claim_all(self):
        for ruler, (item, center) in zip(self.rulers, [
            (Item.STONE, (5, 5)),
            (Item.WOOD, (25, 5)),
            (Item.WHEAT, (5, 25)),
            (Item.WATER, (25, 25))
        ]):
            self.world.territories.claim(ruler.id, item, center)

    def test_founded_when_all_four_are_ruled(self):
        for ruler, item in zip(self.rulers[:3], (Item.STONE, Item.WOOD, Item.WHEAT)):
            self.world.territories.claim(ruler.id, item, (ruler.id * 20 + 5, 40))

        self.world.update(0.1)
        self.assertIsNone(self.world.institution)

        self.world.territories.claim(self.rulers[3].id, Item.WATER, (5, 5))
        self.world.update(0.1)
        self.assertIsNotNone(self.world.institution)
        self.assertEqual(len(self.world.institution.founders), 4)

    def test_prices_come_from_scarcity(self):
        self.claim_all()
        stores = {t.item: t.store for t in self.world.territories}
        stores[Item.STONE].add(Item.STONE, 10)
        stores[Item.WOOD].add(Item.WOOD, 20)
        stores[Item.WHEAT].add(Item.WHEAT, 40)
        stores[Item.WATER].add(Item.WATER, 40)
        self.world.update(0.1)

        self.assertEqual(value(self.world, Item.WATER), 1)
        self.assertEqual(value(self.world, Item.WHEAT), 1)
        self.assertEqual(value(self.world, Item.WOOD), 2)
        self.assertEqual(value(self.world, Item.STONE), 4)
        self.assertEqual(value(self.world, Item.BREAD), 2)
        self.assertEqual(value(self.world, Item.SPEAR), 6)

    def test_prices_ignore_who_owns(self):
        self.claim_all()
        stores = {t.item: t.store for t in self.world.territories}
        stores[Item.STONE].add(Item.STONE, 10)
        stores[Item.WATER].add(Item.WATER, 30)
        self.world.update(0.1)
        before = value(self.world, Item.STONE)

        # The same stone, moved from a ruler to a human with nothing.
        self.assertTrue(stores[Item.STONE].remove(Item.STONE, 10))
        add_human(self.world, 50, 50).inventory.add(Item.STONE, 10)
        self.world.update(0.1)

        self.assertEqual(value(self.world, Item.STONE), before)
        self.assertNotEqual(before, FORCE_MULTIPLIER)

    def test_lasts_after_a_founder_dies(self):
        self.claim_all()
        self.world.update(0.1)
        self.rulers[0].die()
        self.world.update(0.1)

        self.assertIsNotNone(self.world.institution)

    def test_workers_cannot_buy_stone_or_wood(self):
        worker = add_human(self.world, 50, 50, employer=self.rulers[0].id)
        free = add_human(self.world, 51, 50)

        self.assertTrue(may_buy(self.world, worker, Item.STONE))

        self.claim_all()
        self.world.update(0.1)

        self.assertFalse(may_buy(self.world, worker, Item.STONE))
        self.assertFalse(may_buy(self.world, worker, Item.WOOD))
        self.assertTrue(may_buy(self.world, worker, Item.WATER))
        self.assertTrue(may_buy(self.world, free, Item.STONE))


    def test_stock_target_follows_the_price(self):
        self.assertEqual(stock_target(self.world, Item.WATER), STOCK_TARGET)

        self.claim_all()
        self.world.update(0.1)
        water = self.world.territories.of(self.rulers[3].id).store
        wheat = self.world.territories.of(self.rulers[2].id).store
        wheat.add(Item.WHEAT, 40)
        water.add(Item.WATER, 10)
        self.world.price_cache.clear()

        self.assertEqual(stock_target(self.world, Item.WHEAT), STOCK_TARGET)
        self.assertEqual(stock_target(self.world, Item.WATER), STOCK_TARGET * 4)

        wheat.add(Item.WHEAT, 1000)
        self.world.price_cache.clear()
        self.assertEqual(stock_target(self.world, Item.WATER), STOCK_CAP)


if __name__ == '__main__':
    unittest.main()
