import unittest
from types import SimpleNamespace

from rendering.rain import DRY_SECONDS, RAIN_SECONDS, Rain, Weather


CAMERA = SimpleNamespace(x=0, y=0, view_size=(160, 160))


class WeatherTest(unittest.TestCase):
    def test_a_seed_rains_at_the_same_times(self):
        first, second = Weather(7), Weather(7)
        first.rain_at(20000)
        second.rain_at(20000)

        self.assertEqual(first.rains, second.rains)
        self.assertNotEqual(first.rains, (lambda w: (w.rain_at(20000), w.rains)[1])(Weather(8)))

    def test_dry_spells_and_rains_last_as_drawn(self):
        weather = Weather(3)
        weather.rain_at(50000)
        end = 0.0

        for start, stop in weather.rains:
            self.assertTrue(DRY_SECONDS[0] <= start - end <= DRY_SECONDS[1])
            self.assertTrue(RAIN_SECONDS[0] <= stop - start <= RAIN_SECONDS[1])
            end = stop


class RainTest(unittest.TestCase):
    def setUp(self):
        self.world = SimpleNamespace(seed=5, time=0.0)
        self.rain = Rain(4)
        self.weather = Weather(5)

    def _at(self, time):
        self.world.time = time
        self.rain.update(0.1, CAMERA, self.world)

    def test_it_rains_when_the_weather_says(self):
        start, end = self.weather.next_rain(0)
        self._at(start - 1)
        self.assertFalse(self.rain.active)
        self._at(start + 1)
        self.assertTrue(self.rain.active)
        self._at(end + 1)
        self.assertFalse(self.rain.active)

    def test_turned_off_it_holds_off_until_the_rain_ends(self):
        start, end = self.weather.next_rain(0)
        self._at(start + 1)
        self.rain.toggle(self.world)
        self._at(end - 1)
        self.assertFalse(self.rain.active)

        following, _ = self.weather.next_rain(end)
        self._at(following + 1)
        self.assertTrue(self.rain.active)

    def test_turned_on_it_falls_as_long_as_a_drawn_rain(self):
        self._at(1)
        start, end = self.weather.next_rain(1)
        self.rain.toggle(self.world)
        self._at(1 + end - start - 1)
        self.assertTrue(self.rain.active)
        self._at(1 + end - start + 1)
        self.assertFalse(self.rain.active)


if __name__ == '__main__':
    unittest.main()
