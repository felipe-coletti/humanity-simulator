import unittest

from simulation.agents import Human
from simulation.agents.common import SEEK_THRESHOLD
from simulation.humanity.economy import Item
from simulation.humanity.territory import CLAIM_SIZE, Territories, may_claim, may_gather
from simulation.world import GROWTH, ResourceKind, Terrain, World


def run(world, seconds, step=0.1):
    for _ in range(round(seconds / step)):
        world.update(step)


def add_human(world, x, y, **attributes):
    human = Human(len(world.humans), x, y, **attributes)
    world.humans.append(human)

    return human


class TerritoriesTest(unittest.TestCase):
    def test_claims_a_square_around_the_center(self):
        territories = Territories(40, 40)
        territory = territories.claim(0, Item.STONE, (20, 20))

        self.assertEqual(len(territory.tiles), CLAIM_SIZE * CLAIM_SIZE)
        self.assertIs(territories.at(20, 20), territory)
        self.assertIs(territories.of(0), territory)
        self.assertEqual(territories.ruled(Item.STONE), 1)

    def test_clipped_by_the_map_edge(self):
        territories = Territories(40, 40)
        territory = territories.claim(0, Item.STONE, (0, 0))

        self.assertEqual(len(territory.tiles), (CLAIM_SIZE // 2) ** 2)

    def test_does_not_overlap_another_claim(self):
        territories = Territories(40, 40)
        first = territories.claim(0, Item.STONE, (20, 20))

        self.assertIsNone(territories.claim(1, Item.WOOD, (27, 20)))
        self.assertIsNone(territories.claim(2, Item.WHEAT, (20, 20)))
        self.assertEqual(len(first.tiles), CLAIM_SIZE * CLAIM_SIZE)

        # Side by side is fine.
        second = territories.claim(1, Item.WOOD, (30, 20))
        self.assertEqual(len(second.tiles), CLAIM_SIZE * CLAIM_SIZE)

    def test_extend_adds_a_square_without_overlap(self):
        territories = Territories(60, 40)
        mine = territories.claim(0, Item.STONE, (10, 10))
        other = territories.claim(1, Item.WOOD, (30, 10))

        # Over its own land is fine, over someone else's is not.
        self.assertIsNone(territories.extend(mine, (24, 10)))
        added = territories.extend(mine, (17, 10))

        self.assertEqual(len(added), 70)
        self.assertFalse(mine.tiles & other.tiles)
        self.assertIs(territories.at(21, 10), mine)
        self.assertEqual(mine.center, (10, 10))

    def test_attached_extension_fits_between_territories(self):
        territories = Territories(60, 40)
        mine = territories.claim(0, Item.STONE, (10, 10))
        territories.claim(1, Item.WOOD, (24, 10))

        # A 4-tile strip (x 15 to 18) between the two: no whole square
        # fits, but a rectangle attached to mine does.
        tiles = territories.attached_extension(mine, (16, 10))

        self.assertEqual({x for x, _ in tiles}, {15, 16, 17, 18})
        self.assertEqual(len(tiles), 40)
        self.assertTrue(territories.annex(mine, tiles))
        self.assertIs(territories.at(18, 10), mine)
        self.assertIs(territories.at(19, 10).owner, 1)

    def test_attached_extension_needs_to_touch(self):
        territories = Territories(60, 40)
        mine = territories.claim(0, Item.STONE, (10, 10))

        self.assertIsNone(territories.attached_extension(mine, (30, 10)))
        self.assertIsNone(territories.attached_extension(mine, (10, 10)))
        self.assertEqual(len(territories.attached_extension(mine, (16, 10))), 60)

    def test_annex_refuses_taken_tiles(self):
        territories = Territories(40, 40)
        mine = territories.claim(0, Item.STONE, (10, 10))
        territories.claim(1, Item.WOOD, (30, 30))

        self.assertFalse(territories.annex(mine, {(30, 30), (20, 20)}))
        self.assertIsNone(territories.at(20, 20))

    def test_release_frees_the_tiles(self):
        territories = Territories(40, 40)
        territory = territories.claim(0, Item.STONE, (20, 20))
        territories.release(territory)

        self.assertIsNone(territories.at(20, 20))
        self.assertEqual(len(territories), 0)

    def test_transfer(self):
        territories = Territories(40, 40)
        territory = territories.claim(0, Item.STONE, (20, 20))
        territories.transfer(territory, 1)

        self.assertIs(territories.of(1), territory)
        self.assertIsNone(territories.of(0))


class RulesTest(unittest.TestCase):
    def test_only_the_owner_gathers_inside(self):
        world = World(20, 20)
        owner = add_human(world, 0, 0)
        other = add_human(world, 1, 0)
        world.territories.claim(owner.id, Item.STONE, (10, 10))

        self.assertTrue(may_gather(world, owner, 10, 10))
        self.assertFalse(may_gather(world, other, 10, 10))
        self.assertTrue(may_gather(world, other, 0, 0))

    def test_only_the_armed_claim_and_only_once(self):
        world = World(20, 20)
        human = add_human(world, 0, 0)

        self.assertFalse(may_claim(world, human))

        human.inventory.add(Item.SPEAR, 1)
        self.assertTrue(may_claim(world, human))

        world.territories.claim(human.id, Item.STONE, (10, 10))
        self.assertFalse(may_claim(world, human))

    def test_territory_ends_with_its_ruler(self):
        world = World(20, 20)
        ruler = add_human(world, 0, 0, hydration=0.5)
        world.territories.claim(ruler.id, Item.STONE, (10, 10))

        run(world, 1)

        self.assertFalse(ruler.alive)
        self.assertEqual(len(world.territories), 0)


class ClaimingTest(unittest.TestCase):
    def setUp(self):
        self.world = World(30, 10, seed=1)
        self.world.set_terrain(29, 0, Terrain.WATER)
        self.world.add_resource(ResourceKind.STONE, 5, 5)
        self.world.add_resource(ResourceKind.TREE, 10, 5, GROWTH[ResourceKind.TREE].stages - 1)
        self.world.add_resource(ResourceKind.STONE, 20, 5)

    def test_ambitious_human_arms_and_claims_stone_first(self):
        human = add_human(self.world, 0, 5, aspiring=True)
        human.learn_map(self.world)

        # Keeping a water reserve comes first, and the water is far.
        run(self.world, 90)

        territory = self.world.territories.of(human.id)
        self.assertTrue(human.armed)
        self.assertIsNotNone(territory)
        self.assertIs(territory.item, Item.STONE)
        self.assertFalse(human.aspiring)

    def test_ruler_grows_over_another_source_of_their_resource(self):
        ruler = add_human(self.world, 5, 5, ambition=1.0, expanding=True)
        ruler.inventory.add(Item.SPEAR, 1)
        territory = self.world.territories.claim(ruler.id, Item.STONE, (5, 5))

        # Reserves and the store come first, and the water is far.
        run(self.world, 120)

        self.assertIs(self.world.territories.at(20, 5), territory)
        self.assertFalse(ruler.expanding)

    def test_without_ambition_nobody_arms(self):
        human = add_human(self.world, 0, 5)

        run(self.world, 40)

        self.assertFalse(human.armed)
        self.assertEqual(len(self.world.territories), 0)

    def test_the_hungry_do_not_harvest_in_another_territory(self):
        wheat = self.world.add_resource(ResourceKind.WHEAT, 25, 5, GROWTH[ResourceKind.WHEAT].stages - 1)
        ruler = add_human(self.world, 0, 0)
        self.world.territories.claim(ruler.id, Item.WHEAT, (25, 5))
        hungry = add_human(self.world, 24, 9, satiety=SEEK_THRESHOLD - 1)

        run(self.world, 10)

        self.assertEqual(wheat.stage, GROWTH[ResourceKind.WHEAT].stages - 1)
        self.assertFalse(hungry.inventory.has(Item.WHEAT))
        self.assertFalse(hungry.inventory.has(Item.BREAD))


if __name__ == '__main__':
    unittest.main()
