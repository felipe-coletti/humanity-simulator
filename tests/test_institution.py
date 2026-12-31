import unittest

from simulation.agents import Human
from simulation.agents.common import STOCK_CAP, STOCK_TARGET, stock_target
from simulation.humanity.economy import Item
from simulation.humanity.economy.prices import FORCE_MULTIPLIER, value
from simulation.humanity.institutions import Institution, founders
from simulation.humanity.institutions.institution import LOSS_LIMIT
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
        for ruler, (item, center) in zip(
            self.rulers,
            [(Item.STONE, (5, 5)), (Item.WOOD, (25, 5)), (Item.WHEAT, (5, 25)), (Item.WATER, (25, 25))],
            strict=True,
        ):
            self.world.territories.claim(ruler.id, item, center)

    def found(self):
        # Founded and built: prices come from scarcity.
        self.world.institution = Institution(self.world.time, (), site=(0, 0))
        self.world.price_cache.clear()

    def advance(self, seconds):
        for _ in range(round(seconds / 0.1)):
            self.world.update(0.1)

    def stock(self, amounts):
        self.claim_all()

        for territory in self.world.territories:
            territory.store.add(territory.item, amounts[territory.item])

        # The wood ruler has lost enough buying from other rulers.
        self.world.ruler_losses = {self.rulers[1].id: LOSS_LIMIT}

    def test_not_founded_while_the_losers_are_stronger(self):
        self.stock({Item.STONE: 5, Item.WOOD: 30, Item.WHEAT: 60, Item.WATER: 5})

        # The wheat ruler keeps three armed guards.
        for i in range(3):
            guard = add_human(self.world, 40, 40 + i, employer=self.rulers[2].id)
            guard.inventory.add(Item.SPEAR, 1)

        self.assertIsNone(founders(self.world))

        self.advance(1.1)
        self.assertIsNone(self.world.institution)

    def test_founded_when_the_gainers_are_stronger(self):
        # Water and stone are rare, wheat plentiful: by force all are
        # worth the same, by scarcity the rare ones are worth more. The
        # stone and water rulers gain; wood and wheat lose.
        self.stock({Item.STONE: 5, Item.WOOD: 30, Item.WHEAT: 60, Item.WATER: 5})

        # Every ruler armed; the stone and water rulers keep a guard
        # each, yet neither alone would beat the other three.
        for ruler in self.rulers:
            ruler.inventory.add(Item.SPEAR, 1)

        for i, ruler in enumerate((self.rulers[0], self.rulers[3])):
            guard = add_human(self.world, 40, 40 + i, employer=ruler.id)
            guard.inventory.add(Item.SPEAR, 1)

        self.advance(1.1)

        self.assertIsNotNone(self.world.institution)
        self.assertEqual(self.world.institution.founders, (self.rulers[0].id, self.rulers[3].id))

    def test_not_founded_before_a_ruler_has_lost_enough(self):
        self.stock({Item.STONE: 5, Item.WOOD: 30, Item.WHEAT: 60, Item.WATER: 5})
        self.world.ruler_losses = {self.rulers[1].id: LOSS_LIMIT - 1}

        self.assertIsNone(founders(self.world))

    def test_a_ruler_loses_buying_dear_from_another(self):
        from simulation.humanity.economy.barter import trade
        from simulation.humanity.economy.prices import scarcity_value

        self.stock({Item.STONE: 5, Item.WOOD: 30, Item.WHEAT: 60, Item.WATER: 5})
        self.world.ruler_losses = {}
        wood = self.world.territories.of(self.rulers[1].id)
        buyer = self.rulers[0]
        buyer.inventory.add(Item.STONE, 2)
        worth = scarcity_value(self.world, Item.WOOD)

        # Wood is plentiful: by force it costs 5, by scarcity less.
        self.assertTrue(trade(self.world, buyer.inventory, wood.store, Item.WOOD, account=(wood, buyer), ruler=True))
        self.assertAlmostEqual(self.world.ruler_losses[buyer.id], FORCE_MULTIPLIER - worth, delta=0.5)
        self.assertGreater(self.world.ruler_losses[buyer.id], 0)

    def test_not_founded_with_fewer_than_three_rulers(self):
        self.stock({Item.STONE: 5, Item.WOOD: 30, Item.WHEAT: 60, Item.WATER: 5})

        for ruler in self.rulers[:2]:
            ruler.die()

        self.assertIsNone(founders(self.world))

    def test_not_founded_while_one_ruler_dominates(self):
        self.stock({Item.STONE: 5, Item.WOOD: 30, Item.WHEAT: 60, Item.WATER: 5})

        # The water ruler alone would beat the other three.
        for i in range(6):
            guard = add_human(self.world, 40, 40 + i, employer=self.rulers[3].id)
            guard.inventory.add(Item.SPEAR, 1)

        self.assertIsNone(founders(self.world))

    def test_nobody_founds_it_when_nobody_gains(self):
        self.stock({Item.STONE: 10, Item.WOOD: 10, Item.WHEAT: 10, Item.WATER: 10})

        self.assertIsNone(founders(self.world))

    def test_prices_come_from_scarcity(self):
        self.claim_all()
        stores = {t.item: t.store for t in self.world.territories}
        stores[Item.STONE].add(Item.STONE, 10)
        stores[Item.WOOD].add(Item.WOOD, 20)
        stores[Item.WHEAT].add(Item.WHEAT, 40)
        stores[Item.WATER].add(Item.WATER, 40)
        self.found()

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
        self.found()
        before = value(self.world, Item.STONE)

        # The same stone, moved from a ruler to a human with nothing.
        self.assertTrue(stores[Item.STONE].remove(Item.STONE, 10))
        add_human(self.world, 50, 50).inventory.add(Item.STONE, 10)
        self.world.price_cache.clear()

        self.assertEqual(value(self.world, Item.STONE), before)
        self.assertNotEqual(before, FORCE_MULTIPLIER)

    def test_lasts_after_a_founder_dies(self):
        self.stock({Item.STONE: 5, Item.WOOD: 5, Item.WHEAT: 5, Item.WATER: 5})
        self.found()
        self.rulers[0].die()
        self.world.update(0.1)

        self.assertIsNotNone(self.world.institution)

    def test_workers_cannot_buy_stone_or_wood(self):
        worker = add_human(self.world, 50, 50, employer=self.rulers[0].id)
        free = add_human(self.world, 51, 50)

        self.assertTrue(may_buy(self.world, worker, Item.STONE))

        self.claim_all()
        self.found()

        self.assertFalse(may_buy(self.world, worker, Item.STONE))
        self.assertFalse(may_buy(self.world, worker, Item.WOOD))
        self.assertTrue(may_buy(self.world, worker, Item.WATER))
        self.assertTrue(may_buy(self.world, free, Item.STONE))

    def test_stock_target_follows_the_price(self):
        self.assertEqual(stock_target(self.world, Item.WATER), STOCK_TARGET)

        self.claim_all()
        self.found()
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
