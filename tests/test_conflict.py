import random
import unittest

from simulation.agents import Human
from simulation.economy import Item
from simulation.territory.conflict import fight, strength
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


class FightTest(unittest.TestCase):
    def setUp(self):
        self.world = World(30, 30, seed=1)
        self.ruler = add_human(self.world, 10, 10, armed=True)
        self.territory = self.world.territories.claim(self.ruler.id, Item.WATER, (10, 10))
        self.territory.store.add(Item.WATER, 7)
        self.worker = add_human(self.world, 12, 12, employer=self.ruler.id)
        self.challenger = add_human(self.world, 11, 10, armed=True)

    def test_strength_is_the_spear_plus_armed_supporters(self):
        self.assertEqual(strength(self.world, self.ruler), 1)

        add_human(self.world, 5, 5, armed=True, employer=self.ruler.id)
        self.assertEqual(strength(self.world, self.ruler), 2)
        self.assertEqual(strength(self.world, self.worker), 0)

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
