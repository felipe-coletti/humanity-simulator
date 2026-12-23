import unittest

from simulation.agents import Human
from simulation.humanity.economy import Item
from simulation.humanity.economy.prices import force_value, regulated, value
from simulation.humanity.institutions import Institution
from simulation.humanity.institutions.building import deliver, found, inherit_part, settle, split
from simulation.humanity.territory.buildings import INSTITUTION_COST
from simulation.world import World
from simulation.world.events import Kind


class SplitTest(unittest.TestCase):
    def test_parts_follow_the_gains_and_add_up(self):
        parts = split(45, {1: 0.03, 2: 0.01, 3: 0.005})

        self.assertEqual(sum(parts.values()), 45)
        self.assertGreater(parts[1], parts[2])
        self.assertGreater(parts[2], parts[3])

    def test_with_no_gain_the_parts_are_even(self):
        self.assertEqual(split(45, {1: 0, 2: 0, 3: 0}), {1: 15, 2: 15, 3: 15})


class BuildingTest(unittest.TestCase):
    def setUp(self):
        self.world = World(40, 30, seed=1)
        self.rulers = []

        for i, center in enumerate(((6, 6), (30, 6), (18, 22))):
            ruler = Human(i, *center)
            ruler.inventory.add(Item.SPEAR, 1)
            self.world.humans.append(ruler)
            self.world.territories.claim(ruler.id, (Item.STONE, Item.WOOD, Item.WATER)[i], center)
            self.rulers.append(ruler)

        self.world.institution = Institution(0.0, (0, 1, 2))
        found(self.world, self.world.institution)

    def test_the_cost_is_split_and_the_pile_is_on_free_land(self):
        institution = self.world.institution

        self.assertEqual(sum(institution.owed.values()), INSTITUTION_COST)
        self.assertIsNone(self.world.territories.at(*institution.pile))

    def test_prices_stay_by_force_until_it_is_built(self):
        self.assertFalse(regulated(self.world))
        self.assertEqual(value(self.world, Item.STONE), force_value(self.world, Item.STONE))

        for id, units in list(self.world.institution.owed.items()):
            deliver(self.world, id, units)

        settle(self.world)

        self.assertTrue(regulated(self.world))
        self.assertEqual(self.world.events.count(Kind.INSTITUTION_BUILT), 1)

    def test_it_is_built_outside_every_territory_and_none_can_claim_it(self):
        for id, units in list(self.world.institution.owed.items()):
            deliver(self.world, id, units)

        settle(self.world)
        sx, sy = self.world.institution.site
        tiles = {(sx + dx, sy + dy) for dx in range(3) for dy in range(3)}

        self.assertFalse(any(self.world.territories.at(*tile) for tile in tiles))
        self.assertFalse(self.world.territories.annex(self.world.territories.of(0), tiles))
        self.assertIn((sx, sy + 2), self.world.territories.blocked)
        self.assertNotIn((sx, sy), self.world.territories.blocked)
        self.assertEqual(self.world.institution.door, (sx + 1, sy + 3))

    def test_no_more_than_the_part_is_taken(self):
        owed = self.world.institution.owed[0]

        self.assertEqual(deliver(self.world, 0, owed + 10), owed)
        self.assertEqual(deliver(self.world, 0, 5), 0)

    def test_an_heir_inherits_the_part(self):
        owed = self.world.institution.owed[0]
        inherit_part(self.world, 0, 7)

        self.assertEqual(self.world.institution.owed[7], owed)
        self.assertNotIn(0, self.world.institution.owed)

    def test_the_part_of_a_founder_who_no_longer_rules_goes_to_the_others(self):
        self.world.territories.release(self.world.territories.of(0))
        settle(self.world)

        self.assertNotIn(0, self.world.institution.owed)
        self.assertEqual(sum(self.world.institution.owed.values()), INSTITUTION_COST)

    def test_who_carries(self):
        ruler = self.rulers[0]
        territory = self.world.territories.of(ruler.id)
        guard = Human(10, 6, 7)
        guard.employer = ruler.id
        guard.inventory.add(Item.SPEAR, 1)
        worker = Human(11, 6, 8)
        worker.employer = ruler.id
        self.world.humans += [guard, worker]

        # A store that cannot keep them: the ruler carries.
        self.assertIs(ruler._carrier(self.world, ruler.id), ruler)

        territory.store.add(Item.BREAD, 5)
        territory.store.add(Item.WATER, 5)
        self.assertIs(ruler._carrier(self.world, ruler.id), worker)

        worker.alive = False
        self.assertIs(ruler._carrier(self.world, ruler.id), guard)

    def test_founders_carry_the_wood_from_their_stores(self):
        for territory in self.world.territories:
            territory.store.add(Item.WOOD, 60)
            territory.store.add(Item.BREAD, 40)
            territory.store.add(Item.WATER, 40)

        for _ in range(6000):
            self.world.update(0.1)

            if self.world.institution.built:
                break

        self.assertTrue(self.world.institution.built)


if __name__ == '__main__':
    unittest.main()
