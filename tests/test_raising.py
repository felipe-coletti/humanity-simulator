import unittest

from simulation.agents import Human
from simulation.agents.common import RESERVE, Goal
from simulation.agents.family import CHILDHOOD
from simulation.humanity.economy import Item
from simulation.mindsets.christmas import CHRISTMAS
from simulation.world import World


class RaisingTest(unittest.TestCase):
    def setUp(self):
        self.world = World(30, 30, seed=1)
        self.raiser = Human(0, 5, 5)
        self.child = Human(1, 15, 5, hydration=40, grows_at=CHILDHOOD, raised_by=self.raiser.id)
        self.world.humans += [self.raiser, self.child]

    def test_the_reserve_counts_the_children_it_raises(self):
        self.assertEqual(self.raiser._reserve('hydration', self.world), RESERVE['hydration'] + 1)

    def test_on_an_ordinary_day_it_does_not_go_back(self):
        self.raiser.inventory.add(Item.WATER, 3)

        self.assertFalse(self.raiser._go_to_hungry_child(self.world))

    def test_on_christmas_it_goes_back_with_what_the_child_lacks(self):
        self.world.mindset = CHRISTMAS
        self.raiser.inventory.add(Item.WATER, 3)

        self.assertTrue(self.raiser._go_to_hungry_child(self.world))
        self.assertIs(self.raiser.goal, Goal.SHARE)
        self.assertIs(self.raiser.target_item, Item.WATER)
        self.assertEqual(self.raiser.share_with, self.child.id)

    def test_not_for_a_child_in_reach_or_not_in_need(self):
        self.world.mindset = CHRISTMAS
        self.raiser.inventory.add(Item.WATER, 3)
        self.child.hydration = 90

        self.assertFalse(self.raiser._go_to_hungry_child(self.world))

        self.child.hydration = 40
        self.child.x = 6

        self.assertFalse(self.raiser._go_to_hungry_child(self.world))


if __name__ == '__main__':
    unittest.main()
