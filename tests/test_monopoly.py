import unittest

from simulation.agents import Human
from simulation.agents.common import STOCK_TARGET
from simulation.humanity.economy import UNLIMITED, Inventory, Item
from simulation.humanity.economy.barter import choose_payment, tradable, trade
from simulation.humanity.economy.prices import existing_units
from simulation.humanity.territory.buildings import STORE_COST, build
from simulation.world import ResourceKind, World


def run(world, seconds, step=0.1):
    for _ in range(round(seconds / step)):
        world.update(step)


def add_human(world, x, y, **attributes):
    human = Human(len(world.humans), x, y, **attributes)
    world.humans.append(human)

    return human


class TradeTest(unittest.TestCase):
    def setUp(self):
        self.world = World(10, 10)

    def test_wheat_leaves_trade_with_the_monopoly(self):
        self.assertTrue(tradable(self.world, Item.WHEAT))
        self.assertFalse(tradable(self.world, Item.SPEAR))

        self.world.bread_monopoly = 0.0

        self.assertFalse(tradable(self.world, Item.WHEAT))
        self.assertTrue(tradable(self.world, Item.BREAD))

    def test_no_buying_or_paying_with_wheat(self):
        self.world.bread_monopoly = 0.0
        buyer, store = Inventory(), Inventory()
        buyer.add(Item.WHEAT, 5)
        store.add(Item.WHEAT, 5)
        store.add(Item.WOOD, 5)

        self.assertIsNone(choose_payment(self.world, buyer, 1))
        self.assertFalse(trade(self.world, buyer, store, Item.WOOD))

        buyer.add(Item.WOOD, 5)
        self.assertFalse(trade(self.world, buyer, store, Item.WHEAT))

    def test_free_humans_still_pay_with_wheat(self):
        self.world.bread_monopoly = 0.0
        buyer, store = Inventory(), Inventory(UNLIMITED)
        buyer.add(Item.WHEAT, 5)
        store.add(Item.WATER, 5)
        store.add(Item.WHEAT, 5)

        self.assertTrue(trade(self.world, buyer, store, Item.WATER, free=True))
        self.assertEqual(store.count(Item.WHEAT), 6)

        # Stores still do not sell wheat, not even to them.
        buyer.add(Item.WATER, 5)
        self.assertFalse(trade(self.world, buyer, store, Item.WHEAT, free=True))

    def test_free_humans_pay_for_bread_with_wheat(self):
        world = World(20, 20)
        ruler = add_human(world, 19, 19)
        territory = world.territories.claim(ruler.id, Item.WHEAT, (10, 10))
        territory.store.add(Item.BREAD, 5)
        world.bread_monopoly = 0.0
        human = add_human(world, 10, 10)
        human.inventory.add(Item.WHEAT, 4)

        self.assertEqual(human._not_to_pay_with(world, 'satiety'), (Item.BREAD,))
        self.assertTrue(
            trade(
                world, human.inventory, territory.store, Item.BREAD, human._not_to_pay_with(world, 'satiety'), free=True
            )
        )
        self.assertTrue(territory.store.has(Item.WHEAT))

        # A worker does not.
        worker = add_human(world, 10, 10, employer=ruler.id)
        self.assertEqual(worker._not_to_pay_with(world, 'satiety'), (Item.BREAD, Item.WHEAT))

    def test_who_is_free(self):
        world = World(20, 20)
        free = add_human(world, 0, 0)
        ruler = add_human(world, 1, 0)
        worker = add_human(world, 2, 0, employer=ruler.id)
        world.territories.claim(ruler.id, Item.STONE, (10, 10))

        self.assertTrue(free._free(world))
        self.assertFalse(ruler._free(world))
        self.assertFalse(worker._free(world))

    def test_bread_counts_as_its_wheat_and_water(self):
        human = add_human(self.world, 0, 0)
        human.inventory.add(Item.BREAD, 3)
        units = existing_units(self.world)

        self.assertEqual(units[Item.WHEAT], 3)
        self.assertEqual(units[Item.WATER], 3)


class PlantingTest(unittest.TestCase):
    def setUp(self):
        self.world = World(40, 20)
        self.ruler = add_human(self.world, 5, 5)
        self.ruler.inventory.add(Item.SPEAR, 1)
        self.territory = self.world.territories.claim(self.ruler.id, Item.STONE, (5, 5))
        self.territory.store.add(Item.WHEAT, 3)

        self.wheat_ruler = add_human(self.world, 30, 5)
        self.wheat_ruler.inventory.add(Item.SPEAR, 1)
        self.world.territories.claim(self.wheat_ruler.id, Item.WHEAT, (30, 5))

    def test_a_rival_ruler_plants_on_a_grave_and_starts_the_monopoly(self):
        self.world.graves[(3, 8)] = 99

        # More than the store keeps: wheat it can spare.
        self.territory.store.add(Item.WHEAT, STOCK_TARGET)

        run(self.world, 10)

        node = self.world.resource_at(3, 8)
        self.assertIsNotNone(node)
        self.assertIs(node.kind, ResourceKind.WHEAT)
        self.assertIsNotNone(self.world.bread_monopoly)

    def test_a_rival_keeps_the_wheat_its_store_keeps(self):
        run(self.world, 10)

        self.assertFalse(self.world.resources)

    def test_the_wheat_ruler_planting_starts_nothing(self):
        self.wheat_ruler.inventory.add(Item.WHEAT, 1)

        self.assertIsNotNone(self.wheat_ruler.plant_wheat(self.world))
        self.assertIsNone(self.world.bread_monopoly)

    def test_without_a_wheat_ruler_nobody_plants(self):
        self.world.territories.release(self.world.territories.of(self.wheat_ruler.id))

        run(self.world, 10)

        self.assertFalse(self.world.resources)
        self.assertIsNone(self.world.bread_monopoly)


class SeedsTest(unittest.TestCase):
    def setUp(self):
        self.world = World(40, 20, seed=1)
        self.ruler = add_human(self.world, 5, 5)
        self.ruler.inventory.add(Item.SPEAR, 1)
        self.ruler.inventory.add(Item.WOOD, 5)
        self.territory = self.world.territories.claim(self.ruler.id, Item.STONE, (5, 5))

        # Built, so its wood goes to paying, not to the building.
        self.territory.wood = STORE_COST
        build(self.world, self.territory)

        wheat_ruler = add_human(self.world, 30, 5)
        wheat_ruler.inventory.add(Item.SPEAR, 1)
        self.world.territories.claim(wheat_ruler.id, Item.WHEAT, (30, 5))

        self.seller = add_human(self.world, 8, 5)
        self.seller.inventory.add(Item.WHEAT, 5)

    def test_spare_wheat_is_beyond_the_reserve(self):
        self.assertEqual(self.seller.spare_wheat(), 3)
        self.seller.inventory.add(Item.BREAD, 2)
        self.assertEqual(self.seller.spare_wheat(), 5)

    def test_a_seedless_rival_buys_seeds_from_the_free_and_plants_them(self):
        run(self.world, 15)

        field = [
            node
            for (x, y), node in self.world.resources.items()
            if node.kind is ResourceKind.WHEAT and (x, y) in self.territory.tiles
        ]

        self.assertTrue(field)
        self.assertTrue(self.seller.inventory.has(Item.WOOD))
        self.assertIsNotNone(self.world.bread_monopoly)

    def test_reserve_wheat_only_for_bread(self):
        seller = add_human(self.world, 9, 9)
        seller.inventory.add(Item.WHEAT, 2)

        self.assertEqual(seller.spare_wheat(), 0)
        self.assertIsNone(self.ruler._seed_payment(self.world, seller))

        self.ruler.inventory.add(Item.BREAD, 1)
        self.assertEqual(self.ruler._seed_payment(self.world, seller), {Item.BREAD: 1})

    def test_richer_foods(self):
        from simulation.agents.common import richer_than

        self.assertEqual(richer_than(Item.WHEAT), [Item.BREAD])
        self.assertEqual(richer_than(Item.BREAD), [])
        self.assertEqual(richer_than(Item.WATER), [])

    def test_with_free_wheat_around_they_do_not_buy(self):
        self.world.add_resource(ResourceKind.WHEAT, 15, 15, 2)

        run(self.world, 15)

        self.assertFalse(self.seller.inventory.has(Item.WOOD))


class BakingTest(unittest.TestCase):
    def test_the_store_wheat_becomes_bread(self):
        world = World(20, 20)
        ruler = add_human(world, 5, 5)
        ruler.inventory.add(Item.SPEAR, 1)
        territory = world.territories.claim(ruler.id, Item.WHEAT, (5, 5))
        territory.store.add(Item.WHEAT, 4)
        territory.store.add(Item.WATER, 4)
        world.bread_monopoly = 0.0

        run(world, 10)

        self.assertGreater(territory.store.count(Item.BREAD), 0)


if __name__ == '__main__':
    unittest.main()
