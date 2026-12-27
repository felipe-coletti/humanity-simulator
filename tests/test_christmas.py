import datetime
import unittest

from simulation.agents import Human
from simulation.agents.caring import CHILD_WAIT
from simulation.agents.family import CHILDHOOD
from simulation.christmas import RULES, holds, is_christmas
from simulation.humanity.economy import Item
from simulation.world import World
from simulation.world.events import Kind


def add_human(world, x, y, **attributes):
    human = Human(len(world.humans), x, y, **attributes)
    world.humans.append(human)

    return human


class DayTest(unittest.TestCase):
    def test_only_the_25th_of_december(self):
        self.assertTrue(is_christmas(datetime.date(2026, 12, 25)))
        self.assertFalse(is_christmas(datetime.date(2026, 12, 24)))
        self.assertFalse(is_christmas(datetime.date(2026, 1, 25)))

    def test_the_rules_hold_only_on_the_day(self):
        world = World(10, 10, seed=1)

        self.assertFalse(any(holds(world, rule) for rule in RULES))

        world.christmas = True

        self.assertTrue(all(holds(world, rule) for rule in RULES))


class BetrayalTest(unittest.TestCase):
    def setUp(self):
        self.world = World(60, 20, seed=1)
        self.ruler = add_human(self.world, 30, 10)
        self.ruler.inventory.add(Item.SPEAR, 1)
        self.world.territories.claim(self.ruler.id, Item.STONE, (30, 10))
        self.guard = add_human(self.world, 31, 10, employer=self.ruler.id, ambition=1.0)
        self.guard.inventory.add(Item.SPEAR, 1)
        self.worker = add_human(self.world, 29, 10, employer=self.ruler.id, ambition=1.0)
        # Every draw turns them.
        self.world.rng.random = lambda: 0.0

    def test_on_christmas_nobody_so_much_as_weighs_it(self):
        self.world.christmas = True

        self.assertFalse(self.guard._defy(self.world))
        self.assertFalse(self.worker._defy(self.world))
        self.assertIsNone(self.guard.revolt_against)
        self.assertFalse(self.worker.defiant)
        self.assertEqual(self.guard.employer, self.ruler.id)

    def test_on_other_days_the_guard_turns(self):
        self.guard._defy(self.world)

        self.assertIsNone(self.guard.employer)


class AttackTest(unittest.TestCase):
    def setUp(self):
        self.world = World(60, 20, seed=1)
        self.ruler = add_human(self.world, 30, 10)
        self.world.territories.claim(self.ruler.id, Item.STONE, (30, 10))
        self.rival = add_human(self.world, 31, 10, aspiring=True, ambition=1.0)
        self.rival.inventory.add(Item.SPEAR, 1)
        self.rival.rival = self.ruler.id
        self.world.christmas = True

    def test_no_challenge(self):
        self.assertFalse(self.rival._go_challenge(self.world, only_rival=True))
        self.assertFalse(self.rival._challenge(self.world))
        self.assertTrue(self.ruler.alive)

    def test_no_debt_collected_by_force(self):
        self.assertFalse(self.ruler._go_collect(self.world))


class CaringTest(unittest.TestCase):
    def setUp(self):
        self.world = World(60, 10, seed=1)
        self.world.christmas = True
        self.parent = add_human(self.world, 10, 5, satiety=90, hydration=90)
        self.child = add_human(self.world, 20, 5, raised_by=self.parent.id, grows_at=CHILDHOOD)
        self.parent.path = [(x, 5) for x in range(11, 30)]

    def test_it_waits_for_a_child_left_behind(self):
        self.parent.update(0.1, self.world)

        self.assertEqual(self.parent.tile, (10, 5))

    def test_it_waits_no_longer_than_child_wait(self):
        for _ in range(round(CHILD_WAIT / 0.1) + 2):
            self.parent.update(0.1, self.world)

        self.assertGreater(self.parent.x, 10)

    def test_on_other_days_it_walks_on(self):
        self.world.christmas = False
        self.parent.update(0.1, self.world)
        self.parent.update(0.1, self.world)

        self.assertGreater(self.parent.x, 10)

    def test_its_trip_check_counts_what_the_child_lacks(self):
        self.child.x, self.child.y = 10, 5
        self.child.hydration = 5
        self.parent.target_item = Item.WHEAT
        path = [(x, 5) for x in range(11, 30)]

        self.assertIn('hydration', self.parent._short_on(path, self.world))

        self.parent.inventory.add(Item.WATER, 2)

        self.assertNotIn('hydration', self.parent._short_on(path, self.world))

    def test_the_child_eats_first(self):
        self.child.x, self.child.y = 10, 5
        self.child.satiety = 10
        self.parent.satiety = 10
        self.parent.inventory.add(Item.BREAD, 1)
        self.parent._feed_children(self.world)

        self.assertGreater(self.child.satiety, 10)
        self.assertEqual(self.parent.inventory.count(Item.BREAD), 0)


class SharingTest(unittest.TestCase):
    def setUp(self):
        self.world = World(60, 10, seed=1)
        self.world.christmas = True
        self.mother = add_human(self.world, 10, 5, satiety=20)
        self.son = add_human(self.world, 14, 5, mother=self.mother.id, raiser=self.mother.id, ambition=0.0)
        self.son.inventory.add(Item.BREAD, 3)
        self.son.learn_map(self.world)

    def test_an_adult_child_gives_food_to_whoever_raised_it_in_need(self):
        self.assertTrue(self.son._share(self.world))

        for _ in range(30):
            self.son.update(0.1, self.world)

        self.assertEqual(self.son.inventory.count(Item.BREAD), 2)
        self.assertEqual(len(list(self.world.events.of(Kind.SHARED))), 1)

    def test_it_keeps_its_reserve(self):
        self.son.inventory.remove(Item.BREAD)

        self.assertFalse(self.son._share(self.world))

    def test_it_weighs_each_need_once(self):
        self.son.ambition = 1.0

        self.assertFalse(self.son._share(self.world))

        self.son.ambition = 0.0

        self.assertFalse(self.son._share(self.world))

    def test_on_other_days_nobody_shares(self):
        self.world.christmas = False

        self.assertFalse(self.son._share(self.world))
