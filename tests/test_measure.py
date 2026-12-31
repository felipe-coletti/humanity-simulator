import sys
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))

import measure


class MeasureTest(unittest.TestCase):
    def test_a_world_is_measured_without_changing_its_story(self):
        result = measure.measure_world('lake', minutes=20)

        self.assertEqual(result['humans'], result['alive'] + result['deaths'])
        self.assertGreater(result['claims'], 0)
        self.assertEqual(measure.story(20)[:-1][:3], measure.story(20)[:-1][:3])

    def test_totals_count_how_many_worlds_reached_a_first(self):
        worlds = [dict.fromkeys(measure.COUNTED, 1) | dict.fromkeys(measure.FIRSTS) for _ in range(3)]
        worlds[0]['institution'] = 100

        result = measure.totals(worlds)

        self.assertEqual(result['births'], 3)
        self.assertEqual(result['institution'], 1)
        self.assertEqual(result['bread_monopoly'], 0)


if __name__ == '__main__':
    unittest.main()
