import unittest

from simulation.humanity.territory.buildings import STORE_COST, build

from simulation.agents import Human, Sex
from simulation.agents.common import RULER_SIGHT, Goal
from simulation.humanity.economy import Item
from simulation.world import GROWTH, ResourceKind, World


def run(world, seconds, step=0.1):
    for _ in range(round(seconds / step)):
        world.update(step)


def add_human(world, x, y, **attributes):
    human = Human(len(world.humans), x, y, **attributes)
    world.humans.append(human)

    return human


class DisobedienceTest(unittest.TestCase):
    def setUp(self):
        self.world = World(60, 20, seed=1)
        self.ruler = add_human(self.world, 55, 15)
        self.ruler.inventory.add(Item.SPEAR, 1)
        self.territory = self.world.territories.claim(self.ruler.id, Item.STONE, (10, 10), size=20)
        self.world.add_resource(ResourceKind.STONE, 12, 10)
        self.worker = add_human(self.world, 10, 10, employer=self.ruler.id, defiant=True)

    def test_a_defiant_worker_hides_stone(self):
        self.worker.deposit_to = self.territory.id
        self.worker._go_gather_for(self.territory, Item.STONE, self.world)

        run(self.world, 6)

        self.assertTrue(self.worker.inventory.has(Item.STONE))
        self.assertGreater(self.world.broken_rules, 0)

    def test_the_ruler_catches_what_it_sees(self):
        self.worker.inventory.add(Item.STONE, 2)
        self.ruler.x, self.ruler.y = 10 + RULER_SIGHT, 10

        self.assertTrue(self.worker._risk(self.world))
        self.assertIsNone(self.worker.employer)
        self.assertFalse(self.worker.defiant)
        self.assertFalse(self.worker.inventory.has(Item.STONE))
        self.assertEqual(self.territory.store.count(Item.STONE), 2)
        self.assertEqual(self.world.caught, 1)

    def test_out_of_sight_nothing_happens(self):
        self.ruler.x, self.ruler.y = 10 + RULER_SIGHT + 1, 10

        self.assertFalse(self.worker._risk(self.world))
        self.assertEqual(self.worker.employer, self.ruler.id)

    def test_armed_a_worker_leaves_and_seeks_power(self):
        self.worker.inventory.add(Item.STONE, 1)
        self.worker.inventory.add(Item.WOOD, 1)

        self.assertTrue(self.worker._defy(self.world))

        run(self.world, 6)

        self.assertTrue(self.worker.armed)
        self.assertIsNone(self.worker.employer)
        self.assertTrue(self.worker.aspiring)

    def test_a_defiant_worker_gathers_for_itself(self):
        self.world.add_resource(ResourceKind.WHEAT, 8, 10, GROWTH[ResourceKind.WHEAT].stages - 1)

        self.assertTrue(self.worker._may_gather_at(self.world, 8, 10, Item.WHEAT, for_ruler=False))

        self.worker.defiant = False
        self.assertFalse(self.worker._may_gather_at(self.world, 8, 10, Item.WHEAT, for_ruler=False))

    def test_trade_in_secret_with_another_rulers_worker(self):
        other_ruler = add_human(self.world, 55, 5)
        self.world.territories.claim(other_ruler.id, Item.WOOD, (40, 10))
        partner = add_human(self.world, 11, 10, employer=other_ruler.id)
        partner.inventory.add(Item.WOOD, 2)
        self.worker.inventory.add(Item.STONE, 3)

        # Neither ruler is near.
        self.assertTrue(self.worker._go_trade_in_secret(self.world, Item.WOOD))
        run(self.world, 1)

        self.assertTrue(self.worker.inventory.has(Item.WOOD))
        self.assertTrue(partner.inventory.has(Item.STONE))

    def test_loyal_workers_do_not_defy_without_ambition_or_hardship(self):
        loyal = add_human(self.world, 9, 9, employer=self.ruler.id)

        for _ in range(100):
            self.assertFalse(loyal._defy(self.world))

        self.assertFalse(loyal.defiant)


class PregnantGuardTest(unittest.TestCase):
    def setUp(self):
        self.world = World(60, 20, seed=1)
        self.ruler = add_human(self.world, 30, 10)
        self.ruler.inventory.add(Item.SPEAR, 1)
        self.world.territories.claim(self.ruler.id, Item.STONE, (30, 10))
        self.guard = add_human(self.world, 31, 10, employer=self.ruler.id, pregnant_by=self.ruler.id, ambition=1.0)
        self.guard.inventory.add(Item.SPEAR, 1)
        # Every draw turns the guard on its ruler.
        self.world.rng.random = lambda: 0.0

    def test_pregnant_it_waits_to_turn_on_its_ruler(self):
        self.guard._defy(self.world)

        self.assertEqual(self.guard.employer, self.ruler.id)
        self.assertEqual(self.guard.revolt_against, self.ruler.id)

    def test_once_the_child_is_born_it_turns_on_its_ruler(self):
        self.guard._defy(self.world)
        self.guard.pregnant_by = None
        self.world.rng.random = lambda: 0.99
        self.guard._defy(self.world)

        self.assertIsNone(self.guard.employer)
        self.assertEqual(self.guard.rival, self.ruler.id)

    def test_the_decision_ends_with_the_service(self):
        self.guard._defy(self.world)
        self.guard.employer = None
        self.guard._defy(self.world)

        self.assertIsNone(self.guard.revolt_against)


class FatherGuardTest(unittest.TestCase):
    def setUp(self):
        self.world = World(60, 20, seed=1)
        self.ruler = add_human(self.world, 30, 10, sex=Sex.FEMALE)
        self.ruler.inventory.add(Item.SPEAR, 1)
        self.world.territories.claim(self.ruler.id, Item.STONE, (30, 10))
        self.guard = add_human(self.world, 31, 10, sex=Sex.MALE, employer=self.ruler.id, ambition=1.0)
        self.guard.inventory.add(Item.SPEAR, 1)
        self.ruler.pregnant_by = self.guard.id
        self.world.rng.random = lambda: 0.0

    def test_it_waits_for_the_birth_of_its_child_to_turn_on_its_ruler(self):
        self.guard._defy(self.world)

        self.assertEqual(self.guard.employer, self.ruler.id)
        self.assertEqual(self.guard.revolt_against, self.ruler.id)

    def test_pregnant_with_another_s_child_she_is_not_spared(self):
        self.ruler.pregnant_by = 99
        self.guard._defy(self.world)

        self.assertIsNone(self.guard.employer)
        self.assertEqual(self.guard.rival, self.ruler.id)

    def test_after_the_birth_it_turns_on_her(self):
        self.guard._defy(self.world)
        self.ruler.pregnant_by = None
        self.guard._defy(self.world)

        self.assertIsNone(self.guard.employer)


class SmugglingTest(unittest.TestCase):
    def setUp(self):
        self.world = World(60, 20, seed=1)
        self.ruler = add_human(self.world, 5, 15)
        self.ruler.inventory.add(Item.SPEAR, 1)
        self.world.territories.claim(self.ruler.id, Item.STONE, (10, 10))
        self.other = add_human(self.world, 55, 15)
        self.other.inventory.add(Item.SPEAR, 1)
        self.woods = self.world.territories.claim(self.other.id, Item.WOOD, (40, 10))
        self.worker = add_human(self.world, 10, 10, employer=self.ruler.id, defiant=True, strength=1.5)
        self.worker.inventory.add(Item.STONE, 1)
        self.worker.learn_map(self.world)

    def test_buys_wood_in_secret_from_another_store(self):
        self.woods.store.add(Item.WOOD, 3)
        self.worker.inventory.add(Item.WATER, 5)

        self.assertTrue(self.worker._defy(self.world))
        self.assertIs(self.worker.goal, Goal.SMUGGLE)

        run(self.world, 30)

        self.assertEqual(self.world.secret_buys, 1)
        self.assertTrue(self.worker.inventory.has(Item.STONE) or self.worker.armed)

    def thief_setup(self):
        # The store sells wood, but the worker has nothing to pay with
        # and its owner, weak, gives it no credit. A full store also
        # keeps the owner from gathering the tree itself.
        self.woods.store.add(Item.WOOD, 30)
        self.other.strength = 0.5

        # Built, so its owner wants no wood for the building either.
        self.woods.wood = STORE_COST
        build(self.world, self.woods)
        self.world.add_resource(ResourceKind.TREE, 36, 10, GROWTH[ResourceKind.TREE].stages - 1)
        self.worker.learn_map(self.world)

    def test_steals_wood_when_nothing_else_works(self):
        self.thief_setup()

        self.assertTrue(self.worker._defy(self.world))
        self.assertTrue(self.worker.stealing)

        run(self.world, 20)

        self.assertEqual(self.world.thefts, 1)

    def test_a_thief_seen_by_the_owner_loses_what_it_stole(self):
        self.thief_setup()
        self.other.x, self.other.y = 38, 10
        # The owner stays put, watching, rather than wandering off.
        self.other.goal = Goal.REST
        self.other.rest_time = 30

        self.worker._defy(self.world)
        run(self.world, 20)

        self.assertEqual(self.world.thieves_caught, 1)
        self.assertFalse(self.worker.inventory.has(Item.WOOD))

    def test_a_guard_who_bakes_does_not_turn_on_its_ruler(self):
        guard = add_human(self.world, 6, 15, employer=self.ruler.id)
        guard.inventory.add(Item.SPEAR, 1)
        guard.inventory.add(Item.WHEAT, 1)
        guard.inventory.add(Item.WATER, 2)

        guard.start_crafting(Item.BREAD)
        guard._finish_crafting(self.world)

        self.assertEqual(guard.employer, self.ruler.id)
        self.assertIsNone(guard.rival)


if __name__ == '__main__':
    unittest.main()
