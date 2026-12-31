import random
import tempfile
import unittest
from pathlib import Path

from simulation.world import ResourceKind, Terrain, generate_world
from simulation.world.scenario import (
    blank,
    build,
    capture,
    erase,
    generate_scenario,
    load,
    name_human,
    paint,
    place,
    place_human,
    save,
)


SCENARIOS = Path(__file__).resolve().parent.parent / 'scenarios'


def story(world, steps=3000):
    for _ in range(steps):
        world.update(0.1)

    return [(e.time, e.kind, e.data) for e in world.events], [(h.id, h.tile, round(h.satiety, 3)) for h in world.humans]


class ScenarioTest(unittest.TestCase):
    def test_a_seed_saved_unchanged_tells_the_seed_story(self):
        seed = generate_world(80, 60, 966467917, 12)
        saved = build(capture(generate_world(80, 60, 966467917, 12), generated=12))

        self.assertEqual(story(seed), story(saved))

    def test_a_scenario_tells_the_same_story_every_time(self):
        def run():
            return story(generate_scenario(SCENARIOS / 'lake.json'), 600)

        self.assertEqual(run(), run())

    def test_a_scenario_is_named_after_its_file_and_keeps_its_seed(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'empty.json'
            save(blank(30, 20, 7), path)
            world = generate_scenario(path)

        self.assertEqual(world.seed, 7)
        self.assertEqual(world.scenario, 'empty')
        self.assertEqual((world.width, world.height), (30, 20))
        self.assertEqual(load(SCENARIOS / 'lake.json')['seed'], 966467917)

    def test_a_saved_map_comes_back_the_same(self):
        world = blank(10, 8, 3)
        paint(world, 2, 2, Terrain.WATER)
        paint(world, 3, 2, Terrain.DIRT)
        place(world, ResourceKind.WHEAT, 4, 4, ripe=False)
        place(world, ResourceKind.TREE, 5, 4)
        human = place_human(world, 6, 6, random.Random(1))
        human.ambition = 0.5

        self.assertEqual(capture(build(capture(world))), capture(world))


class KeptTest(unittest.TestCase):
    '''
    The lake map keeps its humans' numbers, parents and goods, and the
    land its ruler starts with.
    '''

    def setUp(self):
        self.world = generate_scenario(SCENARIOS / 'lake.json')

    def test_numbers_parents_and_goods_are_kept(self):
        humans = {h.id: h for h in self.world.humans}

        self.assertEqual(sorted(humans), [1, 2, 3, 5, 11, 12])
        self.assertEqual((humans[12].mother, humans[12].father), (3, 2))
        self.assertTrue(humans[1].armed)

    def test_the_ruler_starts_with_its_land(self):
        territory = self.world.territories.of(1)

        self.assertEqual(len(territory.tiles), 100)
        self.assertIs(self.world.territories.at(*territory.center), territory)

    def test_the_next_born_follows_the_highest_number(self):
        self.assertEqual(self.world.next_human_id, 13)

    def test_the_map_comes_back_the_same(self):
        self.assertEqual(capture(build(load(SCENARIOS / 'lake.json'))), load(SCENARIOS / 'lake.json'))

    def test_taking_a_human_away_keeps_the_others_names_parents_and_land(self):
        mother = next(h for h in self.world.humans if h.display_name == '#3')
        ruler = next(h for h in self.world.humans if h.display_name == '#1')
        erase(self.world, *next(h for h in self.world.humans if h.display_name == '#2').tile)

        child = next(h for h in self.world.humans if h.display_name == '#12')

        self.assertEqual([h.display_name for h in self.world.humans], ['#1', '#3', '#5', '#11', '#12'])
        self.assertEqual(child.mother, mother.id)
        self.assertIsNone(child.father)
        self.assertIsNotNone(self.world.territories.of(ruler.id))
        self.assertEqual(self.world.next_human_id, 13)

    def test_numbers_skip_the_names_written_as_numbers(self):
        human = place_human(self.world, 30, 30, random.Random(1))

        self.assertEqual(self.world.label(human.id), '#13')
        self.assertIsNone(name_human(self.world, human, 'Ana'))
        self.assertEqual(self.world.label(human.id), 'Ana')
        self.assertIsNotNone(name_human(self.world, human, '#5'))
        self.assertIsNotNone(name_human(self.world, human, 'a name too long'))
        self.assertIsNone(name_human(self.world, human, ''))
        self.assertNotIn(self.world.label(human.id), ['#1', '#2', '#3', '#5', '#11', '#12'])


class EditingTest(unittest.TestCase):
    def setUp(self):
        self.world = blank(10, 8, 3)

    def test_water_takes_away_what_stands_on_it(self):
        place(self.world, ResourceKind.STONE, 2, 2)
        place_human(self.world, 2, 2, random.Random(1))
        paint(self.world, 2, 2, Terrain.WATER)

        self.assertIsNone(self.world.resource_at(2, 2))
        self.assertEqual(self.world.humans, [])

    def test_nothing_is_placed_on_water(self):
        paint(self.world, 2, 2, Terrain.WATER)

        self.assertIsNone(place(self.world, ResourceKind.STONE, 2, 2))
        self.assertIsNone(place_human(self.world, 2, 2, random.Random(1)))

    def test_a_plant_is_placed_grown_or_green(self):
        self.assertTrue(place(self.world, ResourceKind.TREE, 1, 1).mature)
        self.assertEqual(place(self.world, ResourceKind.WHEAT, 2, 1, ripe=False).stage, 0)

    def test_erasing_takes_the_humans_first_and_numbers_the_rest(self):
        place(self.world, ResourceKind.STONE, 3, 3)
        place_human(self.world, 1, 1, random.Random(1))
        place_human(self.world, 3, 3, random.Random(2))
        place_human(self.world, 5, 5, random.Random(3))
        erase(self.world, 3, 3)

        self.assertEqual([(h.id, h.tile) for h in self.world.humans], [(0, (1, 1)), (1, (5, 5))])
        self.assertIsNotNone(self.world.resource_at(3, 3))

        erase(self.world, 3, 3)

        self.assertIsNone(self.world.resource_at(3, 3))


if __name__ == '__main__':
    unittest.main()
