import datetime
import unittest

from simulation.agents import Human
from simulation.agents.caring import CHILD_WAIT
from simulation.agents.family import CHILDHOOD
from simulation.mindsets import DEFAULT, decide
from simulation.mindsets.christmas import CHRISTMAS, is_christmas
from simulation.humanity.economy import Item
from simulation.world import ResourceKind, Terrain, World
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

    def test_each_question_is_answered_by_the_human_then_the_day_then_the_default(self):
        class Calm:
            def weighs_force(self, world, human):
                return 'calm'

        class Bold:
            def weighs_force(self, world, human):
                return 'bold'

            def weighs_betrayal(self, world, human):
                return 'bold'

        world = World(10, 10, seed=1)
        human = Human(0, 1, 1)

        self.assertIs(decide(world, human, 'weighs_force'), True)

        world.mindset = Bold()

        self.assertEqual(decide(world, human, 'weighs_force'), 'bold')

        human.mindset = Calm()

        # Its own answers force; the day still answers betrayal, and the
        # default what neither does.
        self.assertEqual(decide(world, human, 'weighs_force'), 'calm')
        self.assertEqual(decide(world, human, 'weighs_betrayal'), 'bold')
        self.assertIs(decide(world, human, 'uses_flowers'), True)

    def test_christmas_answers_only_what_it_changes(self):
        world = World(10, 10, seed=1)
        world.mindset = CHRISTMAS

        self.assertFalse(decide(world, Human(0, 1, 1), 'weighs_force'))
        self.assertFalse(hasattr(CHRISTMAS, 'name') and isinstance(CHRISTMAS, type(DEFAULT)))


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
        self.world.mindset = CHRISTMAS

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
        self.world.mindset = CHRISTMAS

    def test_no_challenge(self):
        self.assertFalse(self.rival._go_challenge(self.world, only_rival=True))
        self.assertFalse(self.rival._challenge(self.world))
        self.assertTrue(self.ruler.alive)

    def test_no_debt_collected_by_force(self):
        self.assertFalse(self.ruler._go_collect(self.world))


class CaringTest(unittest.TestCase):
    def setUp(self):
        self.world = World(60, 10, seed=1)
        self.world.mindset = CHRISTMAS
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
        self.world.mindset = None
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
        self.world.mindset = CHRISTMAS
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
        self.world.mindset = None

        self.assertFalse(self.son._share(self.world))


class OneLoverTest(unittest.TestCase):
    def setUp(self):
        from simulation.agents import Sex
        from simulation.agents.family import _mate

        self.mate = _mate
        self.world = World(20, 20, seed=1)
        self.world.mindset = CHRISTMAS
        self.female = add_human(self.world, 5, 5, sex=Sex.FEMALE)
        self.lover = add_human(self.world, 15, 15, sex=Sex.MALE)
        self.other = add_human(self.world, 6, 5, sex=Sex.MALE)
        add_human(self.world, 5, 5, sex=Sex.MALE, mother=self.female.id, father=self.lover.id, born_at=0)

    def conceives(self):
        for _ in range(3000):
            for human in (self.female, self.other):
                human.satiety = human.hydration = 100

            self.mate(self.world, 1.0)

            if self.female.pregnant:
                return True

        return False

    def test_on_christmas_one_keeps_to_its_living_lover(self):
        self.assertFalse(self.conceives())

    def test_once_the_lover_dies_another_may_follow(self):
        self.lover.alive = False

        self.assertTrue(self.conceives())

    def test_on_other_days_nothing_holds_it(self):
        self.world.mindset = None

        self.assertTrue(self.conceives())


class CloseKinTest(unittest.TestCase):
    def setUp(self):
        from simulation.agents import Sex

        self.world = World(20, 20, seed=1)
        self.sex = Sex
        self.grandfather = add_human(self.world, 1, 1, sex=Sex.MALE)
        self.grandmother = add_human(self.world, 1, 1, sex=Sex.FEMALE)
        self.mother = add_human(self.world, 1, 1, sex=Sex.FEMALE, mother=1, father=0)
        self.uncle = add_human(self.world, 1, 1, sex=Sex.MALE, mother=1, father=0)
        self.father = add_human(self.world, 1, 1, sex=Sex.MALE)
        self.daughter = add_human(self.world, 1, 1, sex=Sex.FEMALE, mother=2, father=4)
        self.son = add_human(self.world, 1, 1, sex=Sex.MALE, mother=2, father=4)
        self.stranger = add_human(self.world, 1, 1, sex=Sex.MALE)

    def test_who_is_close_kin(self):
        from simulation.agents.family import close_kin

        for a, b in (
            (self.daughter, self.grandfather),
            (self.daughter, self.father),
            (self.daughter, self.son),
            (self.daughter, self.uncle),
        ):
            self.assertTrue(close_kin(self.world, a, b))
            self.assertTrue(close_kin(self.world, b, a))

        self.assertFalse(close_kin(self.world, self.daughter, self.stranger))
        self.assertFalse(close_kin(self.world, self.mother, self.father))

    def test_on_christmas_close_kin_have_no_child(self):
        from simulation.agents.family import _mate

        world = World(20, 20, seed=1)
        world.mindset = CHRISTMAS
        grandfather = add_human(world, 5, 5, sex=self.sex.MALE)
        mother = add_human(world, 15, 15, sex=self.sex.FEMALE, father=grandfather.id)
        granddaughter = add_human(world, 6, 5, sex=self.sex.FEMALE, mother=mother.id)

        for _ in range(3000):
            for human in (grandfather, granddaughter):
                human.satiety = human.hydration = 100

            _mate(world, 1.0)

        self.assertFalse(granddaughter.pregnant)


class BreadMonopolyTest(unittest.TestCase):
    def setUp(self):
        self.world = World(20, 20, seed=1)
        self.world.bread_monopoly = 100.0

    def test_on_christmas_a_begun_monopoly_holds_off(self):
        from simulation.mindsets import bread_monopoly
        from simulation.humanity.economy.barter import tradable

        self.assertTrue(bread_monopoly(self.world))
        self.assertFalse(tradable(self.world, Item.WHEAT))

        self.world.mindset = CHRISTMAS

        self.assertFalse(bread_monopoly(self.world))
        self.assertTrue(tradable(self.world, Item.WHEAT))

    def test_on_christmas_planting_does_not_begin_it(self):
        world = World(20, 20, seed=1)
        world.mindset = CHRISTMAS
        wheat_ruler = add_human(world, 1, 1)
        world.territories.claim(wheat_ruler.id, Item.WHEAT, (2, 2))
        rival = add_human(world, 15, 15)
        world.territories.claim(rival.id, Item.WATER, (15, 15))
        rival.inventory.add(Item.WHEAT, 1)

        self.assertIsNotNone(rival.plant_wheat(world))
        self.assertIsNone(world.bread_monopoly)

        world.mindset = None
        rival.inventory.add(Item.WHEAT, 1)
        rival.x += 1
        rival.plant_wheat(world)

        self.assertIsNotNone(world.bread_monopoly)


class PlantingTest(unittest.TestCase):
    def setUp(self):
        self.world = World(20, 20, seed=1)
        wheat_ruler = add_human(self.world, 1, 1)
        self.world.territories.claim(wheat_ruler.id, Item.WHEAT, (2, 2))
        self.ruler = add_human(self.world, 12, 12)
        self.territory = self.world.territories.claim(self.ruler.id, Item.WATER, (12, 12))
        self.ruler.inventory.add(Item.WHEAT, 3)
        self.ruler.seeds = 1
        self.grave = (14, 12)
        self.world.graves[self.grave] = 0

    def test_any_other_day_it_plants_on_a_grave_first(self):
        self.assertTrue(self.ruler._plant(self.world))
        self.assertEqual(self.ruler.path[-1], self.grave)

    def test_on_christmas_it_keeps_off_graves(self):
        self.world.mindset = CHRISTMAS

        self.assertTrue(self.ruler._plant(self.world))
        self.assertNotIn(self.grave, self.ruler.path[-1:] or [self.ruler.tile])

    def test_on_christmas_a_grave_when_it_knows_no_other_tile(self):
        self.world.mindset = CHRISTMAS
        # It stands on the grave, every other tile of its land is water.
        self.ruler.x, self.ruler.y = self.grave

        for x, y in self.territory.tiles:
            if (x, y) != self.grave:
                self.world.set_terrain(x, y, Terrain.WATER)

        self.assertTrue(self.ruler._plant(self.world))
        self.assertIs(self.world.resource_at(*self.grave).kind, ResourceKind.WHEAT)

    def test_on_christmas_it_plants_without_flowers(self):
        self.world.mindset = CHRISTMAS
        self.ruler.inventory.add(Item.FERTILIZER, 1)
        node = self.ruler.plant_wheat(self.world)

        self.assertIsNotNone(node)
        self.assertEqual(self.ruler.inventory.count(Item.FERTILIZER), 1)


class GivingTest(unittest.TestCase):
    def test_on_christmas_anyone_gives_to_anyone(self):
        world = World(60, 10, seed=1)
        world.mindset = CHRISTMAS
        stranger = add_human(world, 10, 5, satiety=20)
        giver = add_human(world, 14, 5, ambition=0.0)
        giver.inventory.add(Item.BREAD, 3)
        giver.learn_map(world)

        self.assertTrue(giver._share(world))
        self.assertEqual(giver.share_with, stranger.id)

    def test_any_other_day_nobody_gives(self):
        world = World(60, 10, seed=1)
        add_human(world, 10, 5, satiety=20)
        giver = add_human(world, 14, 5, ambition=0.0)
        giver.inventory.add(Item.BREAD, 3)
        giver.learn_map(world)

        self.assertFalse(giver._share(world))
