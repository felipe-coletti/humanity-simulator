import json
import tempfile
import unittest
from pathlib import Path

from simulation.world import ResourceKind, generate_world
from simulation.world.scenario import apply, generate_scenario, load


SCENARIOS = Path(__file__).resolve().parent.parent / 'scenarios'


class ScenarioTest(unittest.TestCase):
    def test_a_move_carries_the_resources_of_a_region(self):
        world = generate_world(80, 60, 966467917, 0)
        before = {p for p, n in world.resources.items() if n.kind is ResourceKind.STONE and 15 <= p[0] <= 23 and 37 <= p[1] <= 44}
        apply(world, [{'move': 'stone', 'from': [15, 37], 'to': [23, 44], 'by': [40, 0]}])

        self.assertFalse(any(world.resource_at(*p) for p in before))
        self.assertTrue(all(world.resource_at(x + 40, y).kind is ResourceKind.STONE for x, y in before))

    def test_a_scenario_tells_the_same_story_every_time(self):
        def story():
            world = generate_scenario(SCENARIOS / 'stones-east.json', 80, 60, 12)

            for _ in range(600):
                world.update(0.1)

            return [(h.id, h.tile, round(h.satiety, 3)) for h in world.humans]

        self.assertEqual(story(), story())

    def test_a_scenario_is_named_after_its_file_and_keeps_its_seed(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'empty.json'
            path.write_text(json.dumps({'seed': 7}))
            world = generate_scenario(path, 30, 20, 0)

        self.assertEqual(world.seed, 7)
        self.assertEqual(world.scenario, 'empty')
        self.assertEqual(load(SCENARIOS / 'stones-east.json')[0], 966467917)


if __name__ == '__main__':
    unittest.main()
