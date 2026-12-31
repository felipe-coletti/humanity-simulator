import unittest

from simulation.agents import Human
from simulation.humanity.economy import Item
from simulation.humanity.economy.barter import trade
from simulation.humanity.economy.credit import (
    DEBT_TERM,
    WORK_RATE,
    balance,
    creditor,
    enforceable,
    limit,
    may_owe,
    settle,
    take_over,
    watch_defaults,
)
from simulation.humanity.economy.prices import value
from simulation.humanity.institutions import Institution
from simulation.world import World


def run(world, seconds, step=0.1):
    for _ in range(round(seconds / step)):
        world.update(step)


def add_human(world, x, y, armed=False, **attributes):
    human = Human(len(world.humans), x, y, **attributes)
    world.humans.append(human)

    if armed:
        human.inventory.add(Item.SPEAR, 1)

    return human


class CreditTest(unittest.TestCase):
    def setUp(self):
        self.world = World(30, 30, seed=1)
        self.ruler = add_human(self.world, 10, 10, armed=True)
        self.territory = self.world.territories.claim(self.ruler.id, Item.WHEAT, (10, 10))
        self.territory.store.add(Item.WHEAT, 5)
        self.buyer = add_human(self.world, 10, 10)

    def buy(self):
        return trade(
            self.world, self.buyer.inventory, self.territory.store, Item.WHEAT, account=(self.territory, self.buyer)
        )

    def test_who_the_ruler_or_its_guards_would_beat_may_owe(self):
        self.assertTrue(enforceable(self.world, self.territory, self.buyer))

        strong = add_human(self.world, 5, 5, armed=True, strength=1.5)
        self.assertFalse(enforceable(self.world, self.territory, strong))

        add_human(self.world, 10, 11, armed=True, employer=self.ruler.id, strength=1.5)
        self.assertFalse(enforceable(self.world, self.territory, add_human(self.world, 5, 5, armed=True, strength=1.6)))
        self.assertTrue(enforceable(self.world, self.territory, add_human(self.world, 5, 5, armed=True, strength=1.4)))

    def test_a_guard_may_owe_only_if_the_ruler_would_beat_it(self):
        add_human(self.world, 10, 11, armed=True, employer=self.ruler.id, strength=1.5)
        guard = add_human(self.world, 10, 11, armed=True, employer=self.ruler.id, strength=1.2)

        self.assertFalse(enforceable(self.world, self.territory, guard))

    def test_pays_what_it_has_and_owes_the_rest(self):
        price = value(self.world, Item.WHEAT)

        self.assertTrue(self.buy())
        self.assertEqual(self.buyer.inventory.count(Item.WHEAT), 1)
        self.assertAlmostEqual(balance(self.world, self.territory, self.buyer), -price)
        self.assertEqual(self.territory.due[self.buyer.id], self.world.time + DEBT_TERM)

        # One debt at a time.
        self.assertFalse(may_owe(self.world, self.territory, self.buyer))
        self.assertFalse(self.buy())

    def test_credit_pays_first_and_overpaying_adds_to_it(self):
        self.buyer.strength = 3
        self.territory.ledger[self.buyer.id] = 0.5
        price, stone = value(self.world, Item.WHEAT), value(self.world, Item.STONE)
        self.buyer.inventory.add(Item.STONE, 10)

        self.assertTrue(self.buy())

        paid = (10 - self.buyer.inventory.count(Item.STONE)) * stone
        self.assertGreaterEqual(paid, price - 0.5)
        self.assertAlmostEqual(balance(self.world, self.territory, self.buyer), 0.5 + paid - price)

    def test_a_due_debt_is_collected_and_the_rest_paid_in_work(self):
        self.assertTrue(self.buy())

        # Eaten: nothing left to take.
        self.buyer.inventory.remove(Item.WHEAT)
        self.buyer.inventory.add(Item.WATER, 1)
        self.world.time += DEBT_TERM

        self.assertTrue(self.ruler._go_collect(self.world))

        self.assertFalse(self.buyer.inventory.has(Item.WATER))
        self.assertEqual(self.territory.store.count(Item.WATER), 1)
        self.assertLess(balance(self.world, self.territory, self.buyer), 0)
        self.assertEqual(self.buyer.employer, self.ruler.id)
        self.assertTrue(self.buyer.bound)

    def test_a_paid_debt_frees_the_debtor(self):
        from simulation.humanity.economy.credit import settle

        self.assertTrue(self.buy())
        self.buyer.employer, self.buyer.bound = self.ruler.id, True

        settle(self.world, self.territory, self.buyer, 100)

        self.assertIsNone(self.buyer.employer)
        self.assertFalse(self.buyer.bound)
        self.assertNotIn(self.buyer.id, self.territory.due)

    def test_debts_die_with_the_debtor(self):
        self.assertTrue(self.buy())
        self.buyer.die()
        self.world.update(0.1)

        self.assertNotIn(self.buyer.id, self.territory.ledger)


class FinancialTest(unittest.TestCase):
    def setUp(self):
        self.world = World(40, 30, seed=1)
        self.ruler = add_human(self.world, 10, 10, armed=True)
        self.a = self.world.territories.claim(self.ruler.id, Item.WHEAT, (10, 10))
        self.a.store.add(Item.WHEAT, 5)
        self.other = add_human(self.world, 30, 10, armed=True)
        self.b = self.world.territories.claim(self.other.id, Item.WHEAT, (30, 10))
        self.b.store.add(Item.WHEAT, 5)
        self.buyer = add_human(self.world, 10, 10)
        self.world.institution = Institution(0.0, (), site=(0, 0))

    def buy(self, territory):
        return trade(self.world, self.buyer.inventory, territory.store, Item.WHEAT, account=(territory, self.buyer))

    def default(self):
        self.assertTrue(self.buy(self.a))
        self.world.time += DEBT_TERM

        # Stronger now than the ruler can handle.
        self.buyer.strength = 10
        watch_defaults(self.world)

    def test_an_unbuilt_institution_does_not_take_over(self):
        self.world.institution.site = None
        self.default()

        self.assertIsNone(self.world.financial)

    def test_the_first_default_makes_the_institution_take_over(self):
        self.default()

        self.assertEqual(self.world.defaults, 1)
        self.assertEqual(self.world.financial, self.world.time)
        self.assertFalse(self.a.ledger)
        self.assertLess(self.world.accounts[self.buyer.id], 0)
        self.assertIs(creditor(self.world, self.b, self.buyer), self.a)

    def test_no_institution_no_take_over(self):
        self.world.institution = None
        self.default()

        self.assertEqual(self.world.defaults, 1)
        self.assertIsNone(self.world.financial)

    def test_one_account_valid_at_every_store(self):
        take_over(self.world)
        self.assertTrue(self.buy(self.a))

        # A debt at one store: no credit at another.
        self.assertFalse(self.buy(self.b))

        settle(self.world, self.a, self.buyer, 100)
        before = self.buyer.inventory.count(Item.WHEAT)

        # Credit earned at one store pays at another.
        self.assertTrue(self.buy(self.b))
        self.assertEqual(self.buyer.inventory.count(Item.WHEAT), before + 1)

    def test_no_one_owes_more_than_work_would_pay(self):
        take_over(self.world)
        self.assertEqual(limit(self.world, self.a), WORK_RATE * DEBT_TERM * value(self.world, Item.WHEAT))
        self.assertFalse(may_owe(self.world, self.a, self.buyer, owing=limit(self.world, self.a) + 1))
        self.assertTrue(may_owe(self.world, self.a, self.buyer, owing=limit(self.world, self.a)))

    def test_debts_end_with_the_creditor(self):
        take_over(self.world)
        self.assertTrue(self.buy(self.a))
        self.ruler.die()
        self.world.update(0.1)

        self.assertNotIn(self.buyer.id, self.world.accounts)


if __name__ == '__main__':
    unittest.main()
