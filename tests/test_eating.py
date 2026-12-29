import unittest

from simulation.agents import Human
from simulation.agents.common import Goal
from simulation.humanity.economy import Item
from simulation.humanity.economy.prices import value
from simulation.mindsets.christmas import CHRISTMAS
from simulation.world import World


class SurplusTest(unittest.TestCase):
    def setUp(self):
        self.world = World(20, 20, seed=1)
        self.human = Human(0, 5, 5, satiety=80, hydration=100)
        self.world.humans.append(self.human)

    def test_beyond_its_reserve_it_eats_until_full(self):
        self.human.inventory.add(Item.WHEAT, 5)
        self.human._consume(self.world)

        self.assertEqual(self.human.satiety, 100)
        self.assertEqual(self.human.inventory.count(Item.WHEAT), 4)

    def test_its_reserve_it_keeps(self):
        self.human.inventory.add(Item.WHEAT, 2)
        self.human._consume(self.world)

        self.assertEqual(self.human.satiety, 80)

    def test_on_christmas_only_what_fits(self):
        self.world.mindset = CHRISTMAS
        self.human.inventory.add(Item.WHEAT, 5)
        self.human._consume(self.world)

        self.assertEqual(self.human.inventory.count(Item.WHEAT), 5)

        self.human.satiety = 60
        self.human._consume(self.world)

        self.assertEqual(self.human.satiety, 90)

    def test_what_it_carries_for_a_store_it_does_not_eat(self):
        self.human.load.add(Item.WHEAT, 5)
        self.human._consume(self.world)

        self.assertEqual(self.human.load.count(Item.WHEAT), 5)
        self.assertEqual(self.human.satiety, 80)

    def test_nor_the_wheat_it_is_taking_to_plant(self):
        self.human.inventory.add(Item.WHEAT, 5)
        self.human.goal = Goal.PLANT
        self.human._consume(self.world)

        self.assertEqual(self.human.inventory.count(Item.WHEAT), 5)

    def test_nor_what_it_set_aside_to_pay_with(self):
        self.human.inventory.add(Item.WHEAT, 5)
        self.human.set_aside = {Item.WHEAT: 3}
        self.human._consume(self.world)

        self.assertEqual(self.human.inventory.count(Item.WHEAT), 5)

    def test_owing_it_keeps_what_pays_the_debt(self):
        territory = self.world.territories.claim(9, Item.STONE, (15, 15))
        self.human.inventory.add(Item.WHEAT, 5)
        territory.ledger[self.human.id] = -5 * value(self.world, Item.WHEAT)
        self.human._consume(self.world)

        self.assertEqual(self.human.inventory.count(Item.WHEAT), 5)

    def test_what_is_beyond_the_debt_it_eats(self):
        territory = self.world.territories.claim(9, Item.STONE, (15, 15))
        self.human.inventory.add(Item.WHEAT, 5)
        territory.ledger[self.human.id] = -4 * value(self.world, Item.WHEAT)
        self.human._consume(self.world)

        self.assertEqual(self.human.inventory.count(Item.WHEAT), 4)

    def test_a_defiant_debtor_eats_it_all_the_same(self):
        territory = self.world.territories.claim(9, Item.STONE, (15, 15))
        self.human.inventory.add(Item.WHEAT, 5)
        territory.ledger[self.human.id] = -5 * value(self.world, Item.WHEAT)
        self.human.defiant = True
        self.human._consume(self.world)

        self.assertEqual(self.human.inventory.count(Item.WHEAT), 4)

    def test_nor_while_it_gets_the_means_to_buy(self):
        self.human.inventory.add(Item.WHEAT, 5)
        self.human.paying = True
        self.human._consume(self.world)

        self.assertEqual(self.human.inventory.count(Item.WHEAT), 5)

    def test_while_wheat_is_dear_it_keeps_it_to_sell(self):
        self.world.territories.claim(9, Item.WHEAT, (15, 15))
        self.human.inventory.add(Item.WHEAT, 5)
        self.human._consume(self.world)

        self.assertEqual(self.human.inventory.count(Item.WHEAT), 5)

    def test_a_worker_who_may_not_sell_it_eats_it(self):
        territory = self.world.territories.claim(9, Item.WHEAT, (15, 15))
        self.world.bread_monopoly = territory.owner
        self.human.employer = territory.owner
        self.human.inventory.add(Item.WHEAT, 5)
        self.human._consume(self.world)

        self.assertEqual(self.human.inventory.count(Item.WHEAT), 4)

    def test_a_defiant_one_keeps_it_to_smuggle(self):
        territory = self.world.territories.claim(9, Item.WHEAT, (15, 15))
        self.world.bread_monopoly = territory.owner
        self.human.employer = territory.owner
        self.human.defiant = True
        self.human.inventory.add(Item.WHEAT, 5)
        self.human._consume(self.world)

        self.assertEqual(self.human.inventory.count(Item.WHEAT), 5)

    def test_water_too(self):
        self.human.hydration = 50
        self.human.inventory.add(Item.WATER, 5)
        self.human._consume(self.world)

        self.assertEqual(self.human.hydration, 90)


if __name__ == '__main__':
    unittest.main()
