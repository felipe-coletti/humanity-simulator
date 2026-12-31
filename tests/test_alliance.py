import unittest

from simulation.agents import Human, Sex
from simulation.humanity.economy import Item
from simulation.humanity.economy.credit import may_owe
from simulation.humanity.territory.alliance import allied
from simulation.humanity.territory.conflict import take_sides
from simulation.world import World
from simulation.world.events import Kind


def add_human(world, x, y, armed=False, **attributes):
    human = Human(len(world.humans), x, y, **attributes)
    world.humans.append(human)

    if armed:
        human.inventory.add(Item.SPEAR, 1)

    return human


class AllianceTest(unittest.TestCase):
    def setUp(self):
        self.world = World(40, 30, seed=1)
        self.father = add_human(self.world, 5, 5, armed=True, sex=Sex.MALE)
        self.mother = add_human(self.world, 9, 5, armed=True, sex=Sex.FEMALE)
        self.west = self.world.territories.claim(self.father.id, Item.STONE, (5, 5))
        self.east = self.world.territories.claim(self.mother.id, Item.WATER, (20, 5))
        self.heir = add_human(
            self.world,
            9,
            6,
            sex=Sex.MALE,
            mother=self.mother.id,
            father=self.father.id,
            employer=self.mother.id,
        )
        self.world.update(0.1)

    def test_rulers_with_the_same_heir_are_allies(self):
        self.assertEqual((self.father.heir, self.mother.heir), (self.heir.id, self.heir.id))
        self.assertTrue(allied(self.world, self.father, self.mother))

    def test_allies_leave_their_heir_where_it_is(self):
        self.father.strength = 1.5
        self.west.store.add(Item.STONE, 100)

        for _ in range(20):
            self.world.update(0.1)

        self.assertEqual(self.heir.employer, self.mother.id)
        self.assertFalse(self.world.events.of(Kind.WORKER_BOUGHT) or self.world.events.of(Kind.WORKER_TAKEN))

    def test_an_ally_defends_the_other(self):
        challenger = add_human(self.world, 10, 5, armed=True)

        _, defense = take_sides(self.world, challenger, self.mother)

        self.assertIn(self.father, defense)

    def test_allies_buy_from_each_other_on_credit(self):
        self.assertTrue(may_owe(self.world, self.east, self.father, owing=1))

        stranger = add_human(self.world, 30, 20, armed=True)
        self.world.territories.claim(stranger.id, Item.WOOD, (30, 20))

        self.assertFalse(may_owe(self.world, self.east, stranger, owing=1))

    def test_the_heir_inherits_both_lands_as_one(self):
        self.heir.inventory.add(Item.SPEAR, 1)
        self.mother.die()
        self.world.update(0.1)

        self.assertIs(self.world.territories.of(self.heir.id), self.east)

        self.west.store.add(Item.STONE, 5)
        self.west.ledger[99] = -2.0
        west_tiles = set(self.west.tiles)
        self.father.die()
        self.world.update(0.1)

        # One territory: both pieces, both resources, one store.
        owned = [t for t in self.world.territories if t.owner == self.heir.id]
        self.assertEqual(owned, [self.east])
        self.assertEqual(self.east.items, (Item.WATER, Item.STONE))
        self.assertTrue(west_tiles <= self.east.tiles)
        self.assertIs(self.world.territories.at(5, 5), self.east)
        self.assertGreaterEqual(self.east.store.count(Item.STONE), 5)
        self.assertEqual(self.east.ledger[99], -2.0)
        self.assertEqual(len(self.world.events.of(Kind.UNIFIED)), 1)

    def test_workers_of_a_joined_land_gather_what_the_store_lacks(self):
        from simulation.agents.labor import needed

        self.east.more_items = (Item.STONE,)
        self.east.store.add(Item.WATER, 50)

        self.assertIs(needed(self.world, self.east), Item.STONE)

    def test_a_territory_produces_what_lies_inside_it(self):
        from simulation.humanity.territory.territory import refresh_found
        from simulation.world import ResourceKind

        self.world.add_resource(ResourceKind.TREE, 6, 6, 99)
        refresh_found(self.world, self.west)

        self.assertIn(Item.WOOD, self.west.items)
        self.assertNotIn(Item.WOOD, self.west.claimed)
        self.assertEqual(self.world.territories.ruled(Item.WOOD), 1)

    def test_rulers_whose_heirs_are_of_one_line_are_allies(self):
        # The heir's own child becomes another ruler's heir.
        grandchild = add_human(self.world, 30, 20, mother=self.heir.id)
        self.father.heir = self.heir.id
        self.mother.heir = grandchild.id

        self.assertTrue(allied(self.world, self.father, self.mother))
        self.assertTrue(allied(self.world, self.mother, self.father))

        grandchild.die()
        self.assertFalse(allied(self.world, self.father, self.mother))

    def test_the_alliance_ends_with_the_heir(self):
        self.heir.die()
        self.world.update(0.1)

        self.assertFalse(allied(self.world, self.father, self.mother))


if __name__ == '__main__':
    unittest.main()
