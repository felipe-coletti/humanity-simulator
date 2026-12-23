import random
import unittest

from simulation.agents import Human
from simulation.agents.common import Goal, SPEAR_BONUS
from simulation.humanity.economy import Item
from simulation.humanity.territory.conflict import fight, keeps, odds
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


class FixedRandom(random.Random):
    '''
    Decides fights: random() always returns the given value.
    '''

    def __init__(self, value):
        super().__init__(1)
        self.value = value

    def random(self):
        return self.value


class StrengthTest(unittest.TestCase):
    def test_a_spear_multiplies_and_hunger_weakens(self):
        human = Human(0, 0, 0, strength=1.2)
        self.assertAlmostEqual(human.fighting_strength(), 1.2)
        self.assertAlmostEqual(human.fighting_strength(armed=True), 1.2 * SPEAR_BONUS)

        human.satiety = 0
        self.assertAlmostEqual(human.fighting_strength(), 0.6)

    def test_duels_in_sequence(self):
        self.assertAlmostEqual(odds([1], [1])[0], 0.5)
        self.assertAlmostEqual(odds([1], [1, 1])[0], 0.25)

        # The second of two equals fights only if the first falls.
        alive, dies = odds([1, 1], [1], member=1)
        self.assertAlmostEqual(alive, 0.75)
        self.assertAlmostEqual(dies, 0.25)

    def test_a_ruler_keeps_only_guards_it_would_beat_together(self):
        ruler = Human(0, 0, 0, strength=1.5)
        ruler.inventory.add(Item.SPEAR, 1)
        weak = [Human(i, 0, 0, strength=0.5) for i in range(1, 4)]

        self.assertTrue(keeps(ruler, weak[:2]))
        self.assertFalse(keeps(ruler, weak))


class FightTest(unittest.TestCase):
    def setUp(self):
        self.world = World(30, 30, seed=1)
        self.ruler = add_human(self.world, 10, 10, armed=True)
        self.territory = self.world.territories.claim(self.ruler.id, Item.WATER, (10, 10))
        self.territory.store.add(Item.WATER, 7)
        self.worker = add_human(self.world, 12, 12, employer=self.ruler.id)
        self.challenger = add_human(self.world, 11, 10, armed=True)

    def test_a_winning_challenger_takes_everything(self):
        self.world.rng = FixedRandom(0.0)

        self.assertIs(fight(self.world, self.challenger, self.ruler), self.challenger)
        self.assertFalse(self.ruler.alive)
        self.assertIs(self.world.territories.of(self.challenger.id), self.territory)
        self.assertEqual(self.territory.store.count(Item.WATER), 7)
        self.assertEqual(self.worker.employer, self.challenger.id)
        self.assertEqual(self.world.owners_changed, 1)

        # The territory survives its old ruler's death.
        self.world.update(0.1)
        self.assertIs(self.world.territories.of(self.challenger.id), self.territory)

    def test_a_losing_challenger_dies(self):
        self.world.rng = FixedRandom(0.99)

        self.assertIs(fight(self.world, self.challenger, self.ruler), self.ruler)
        self.assertFalse(self.challenger.alive)
        self.assertIs(self.world.territories.of(self.ruler.id), self.territory)
        self.assertEqual(self.world.conflicts, 1)
        self.assertEqual(self.world.owners_changed, 0)

    def test_workers_stand_aside(self):
        self.world.rng = FixedRandom(0.99)
        fight(self.world, self.challenger, self.ruler)

        self.assertTrue(self.worker.alive)

    def test_a_guard_likely_to_win_fights_first_for_its_ruler(self):
        guard = add_human(self.world, 10, 11, armed=True, employer=self.ruler.id, strength=1.5)
        self.world.rng = FixedRandom(0.0)

        fight(self.world, self.challenger, self.ruler)

        self.assertFalse(guard.alive)
        self.assertFalse(self.ruler.alive)

    def test_a_guard_who_stands_aside_is_sent_away(self):
        guard = add_human(self.world, 10, 11, armed=True, employer=self.ruler.id)
        self.challenger.strength = 10
        self.world.rng = FixedRandom(0.99)

        self.assertIs(fight(self.world, self.challenger, self.ruler), self.ruler)
        self.assertTrue(guard.alive)
        self.assertIsNone(guard.employer)
        self.assertTrue(guard.aspiring)

    def test_a_weak_human_stays_out(self):
        bystander = add_human(self.world, 9, 10, strength=0.5)
        self.world.rng = FixedRandom(0.0)

        fight(self.world, self.challenger, self.ruler)

        self.assertTrue(bystander.alive)
        self.assertIsNone(bystander.employer)

    def test_a_free_human_joins_the_side_that_would_keep_it_and_serves_it(self):
        self.ruler.strength = 3
        ally = add_human(self.world, 9, 10, armed=True, strength=1.2)
        self.world.rng = FixedRandom(0.99)

        fight(self.world, self.challenger, self.ruler)

        self.assertTrue(ally.alive)
        self.assertEqual(ally.employer, self.ruler.id)


class GuardTest(unittest.TestCase):
    def setUp(self):
        self.world = World(30, 30, seed=1)
        self.ruler = add_human(self.world, 10, 10, armed=True, strength=1.5)
        self.territory = self.world.territories.claim(self.ruler.id, Item.STONE, (10, 10))
        self.worker = add_human(self.world, 12, 12, employer=self.ruler.id, strength=0.5)

    def test_a_ruler_arms_a_weaker_worker(self):
        self.ruler.inventory.add(Item.SPEAR, 1)

        self.ruler._arm_guard(self.world)

        self.assertTrue(self.worker.guard)
        self.assertEqual(self.ruler.inventory.count(Item.SPEAR), 1)

    def test_a_ruler_does_not_arm_a_stronger_worker(self):
        self.worker.strength = 1.5
        self.ruler.inventory.add(Item.SPEAR, 1)

        self.assertFalse(self.ruler._arm_guard(self.world))
        self.assertFalse(self.worker.armed)

    def test_the_spear_comes_from_the_store(self):
        self.territory.store.add(Item.STONE, 1)
        self.territory.store.add(Item.WOOD, 1)

        self.assertTrue(self.ruler._arm_guard(self.world))
        run(self.world, 10)

        self.assertTrue(self.worker.guard)
        self.assertFalse(self.territory.store.has(Item.STONE))

    def test_a_guard_escorts_its_ruler(self):
        self.worker.inventory.add(Item.SPEAR, 1)
        self.ruler.x, self.ruler.y = 20, 20

        self.assertTrue(self.worker._escort(self.world))
        self.assertIs(self.worker.goal, Goal.ESCORT)

    def test_a_guard_keeps_watch(self):
        guard = add_human(self.world, 20, 20, armed=True, employer=self.ruler.id)
        defiant = add_human(self.world, 21, 20, employer=self.ruler.id, defiant=True)
        defiant.inventory.add(Item.WOOD, 1)

        self.assertTrue(defiant._risk(self.world))
        self.assertIsNone(defiant.employer)
        self.assertTrue(guard.guard)


class ChallengeTest(unittest.TestCase):
    def test_an_armed_worker_turns_on_its_ruler(self):
        world = World(30, 30, seed=1)
        ruler = add_human(world, 10, 10, armed=True)
        world.territories.claim(ruler.id, Item.STONE, (10, 10))
        worker = add_human(world, 12, 10, employer=ruler.id, defiant=True)
        worker.inventory.add(Item.STONE, 1)
        worker.inventory.add(Item.WOOD, 1)

        # Out of the ruler's sight while making the spear.
        ruler.x, ruler.y = 25, 25
        worker._defy(world)
        run(world, 6)

        self.assertTrue(worker.armed)
        self.assertEqual(worker.rival, ruler.id)

        run(world, 30)

        self.assertEqual(world.conflicts, 1)
        self.assertNotEqual(ruler.alive, worker.alive)

    def test_without_free_land_the_armed_challenge_a_ruler(self):
        world = World(10, 10, seed=1)
        ruler = add_human(world, 2, 2, armed=True)
        world.territories.claim(ruler.id, Item.WATER, (5, 5), size=10)
        landless = add_human(world, 8, 8, armed=True, aspiring=True)

        self.assertTrue(landless._pursue_ambition(world))
        self.assertEqual(landless.rival, ruler.id)


if __name__ == '__main__':
    unittest.main()
