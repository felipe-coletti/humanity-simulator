import sys
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))

import save_shape

from storage import SAVE_VERSION


class SaveShapeTest(unittest.TestCase):
    def test_what_a_save_holds_keeps_the_shape_recorded_for_its_version(self):
        recorded = save_shape.recorded().get(str(SAVE_VERSION))

        self.assertIsNotNone(recorded, f'no shape recorded for SAVE_VERSION {SAVE_VERSION}: run scripts/save_shape.py')

        now = save_shape.shape()

        if now != recorded:
            changed = sorted(
                name
                for kind in ('classes', 'enums')
                for name in set(now[kind]) | set(recorded[kind])
                if now[kind].get(name) != recorded[kind].get(name)
            )
            self.fail(
                'what a save holds changed shape (' + ', '.join(changed) + '): '
                'raise SAVE_VERSION in src/storage.py and run scripts/save_shape.py'
            )

    def test_the_walk_finds_attributes_and_members(self):
        from simulation.agents import Human
        from simulation.agents.common import Facing

        human = Human(0, 1, 1)
        found = save_shape.walk([[human]])

        self.assertIn('id', found['classes']['simulation.agents.human.Human'])
        self.assertEqual(found['enums']['simulation.agents.common.Facing'], sorted(Facing.__members__))


if __name__ == '__main__':
    unittest.main()
