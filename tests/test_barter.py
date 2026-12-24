import unittest

from simulation.agents import Human
from simulation.agents.common import SEEK_THRESHOLD
from simulation.humanity.economy import Inventory, Item
from simulation.humanity.economy.barter import choose_payment, trade
from simulation.humanity.economy.prices import FORCE_MULTIPLIER, value
from simulation.world import Terrain, World


def run(world, seconds, step=0.1):
    for _ in range(round(seconds / step)):
        world.update(step)


def add_human(world, x, y, **attributes):
    human = Human(len(world.humans), x, y, **attributes)
    world.humans.append(human)

    return human


class PricesTest(unittest.TestCase):
    def test_force_multiplies_ruled_resources(self):
        world = World(20, 20)

        self.assertEqual(value(world, Item.STONE), 1)

        world.territories.claim(0, Item.STONE, (5, 5))
        self.assertEqual(value(world, Item.STONE), FORCE_MULTIPLIER)
        self.assertEqual(value(world, Item.WOOD), 1)

        # Between rulers, their resources are worth the same.
        world.territories.claim(1, Item.WOOD, (15, 15))
        self.assertEqual(value(world, Item.STONE), value(world, Item.WOOD))

    def test_products_are_worth_their_inputs(self):
        world = World(20, 20)
        world.territories.claim(0, Item.WHEAT, (5, 5))

        self.assertEqual(value(world, Item.BREAD), FORCE_MULTIPLIER + 1)
        self.assertEqual(value(world, Item.SPEAR), 2)


class PaymentTest(unittest.TestCase):
    def setUp(self):
        self.world = World(20, 20)
        self.world.territories.claim(0, Item.STONE, (5, 5))

    def test_least_overpayment(self):
        inventory = Inventory()
        inventory.add(Item.WATER, 6)
        inventory.add(Item.STONE, 1)

        # 5 water and 1 stone both pay exactly 5: fewer units wins.
        self.assertEqual(choose_payment(self.world, inventory, 5), {Item.STONE: 1})
        self.assertEqual(choose_payment(self.world, inventory, 3), {Item.WATER: 3})

    def test_cannot_pay(self):
        inventory = Inventory()
        inventory.add(Item.WATER, 4)

        self.assertIsNone(choose_payment(self.world, inventory, 5))

    def test_spears_are_never_offered(self):
        inventory = Inventory()
        inventory.add(Item.SPEAR, 1)

        self.assertIsNone(choose_payment(self.world, inventory, 1))

    def test_trade_moves_goods(self):
        self.world.territories.claim(1, Item.WHEAT, (15, 15))
        store = Inventory()
        store.add(Item.WHEAT, 1)
        buyer = Inventory()
        buyer.add(Item.WATER, 5)

        self.assertTrue(trade(self.world, buyer, store, Item.WHEAT))
        self.assertEqual(buyer.items(), [(Item.WHEAT, 1)])
        self.assertEqual(store.items(), [(Item.WATER, 5)])
        self.assertEqual(self.world.trades, 1)

        self.assertFalse(trade(self.world, buyer, store, Item.WHEAT))


class MarketTest(unittest.TestCase):
    def test_hungry_human_buys_wheat_from_the_ruler(self):
        world = World(30, 1, seed=1)
        world.set_terrain(0, 0, Terrain.WATER)
        ruler = add_human(world, 29, 0)
        territory = world.territories.claim(ruler.id, Item.WHEAT, (25, 0))
        territory.store.add(Item.WHEAT, 6)
        # Stronger than the ruler, so it gets no credit and pays.
        buyer = add_human(world, 1, 0, satiety=SEEK_THRESHOLD - 1, strength=2)
        buyer.learn_map(world)

        run(world, 30)

        self.assertGreater(world.trades, 0)
        self.assertTrue(territory.store.has(Item.WATER))
        self.assertGreater(buyer.satiety, SEEK_THRESHOLD - 1)

    def test_ruler_goes_home_for_goods_to_pay(self):
        world = World(40, 3, seed=1)
        world.set_terrain(39, 2, Terrain.WATER)
        ruler = add_human(world, 20, 1, hydration=SEEK_THRESHOLD - 1)
        ruler.inventory.add(Item.SPEAR, 1)
        home = world.territories.claim(ruler.id, Item.STONE, (2, 1), size=6)
        home.store.add(Item.STONE, 5)
        seller = world.territories.claim(99, Item.WATER, (38, 1), size=6)
        seller.store.add(Item.WATER, 5)
        world.humans.append(Human(99, 38, 0))
        ruler.learn_map(world)

        run(world, 40)

        self.assertTrue(ruler.alive)
        self.assertGreater(world.trades, 0)
        self.assertTrue(seller.store.has(Item.STONE))

    def test_water_ruler_drinks_their_own_water(self):
        world = World(10, 3, seed=1)

        for x in range(10):
            world.set_terrain(x, 0, Terrain.WATER)

        ruler = add_human(world, 5, 1)
        ruler.inventory.add(Item.SPEAR, 1)
        world.territories.claim(ruler.id, Item.WATER, (5, 1))

        run(world, 120)

        self.assertTrue(ruler.alive)


if __name__ == '__main__':
    unittest.main()
