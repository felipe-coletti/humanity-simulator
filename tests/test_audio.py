import unittest

from audio.music import SeedMusic, menu_phrase
from audio.synth import RATE, mix, noise, to_bytes, tone
from simulation.world import generate_world


class SynthTest(unittest.TestCase):
    def test_a_tone_lasts_its_time_and_stays_in_range(self):
        samples = tone(440, 0.5, volume=0.5)

        self.assertEqual(len(samples), RATE // 2)
        self.assertLessEqual(max(abs(s) for s in samples), 0.5 + 1e-9)

    def test_noise_comes_from_its_own_seed(self):
        self.assertEqual(noise(0.1, seed=3), noise(0.1, seed=3))
        self.assertNotEqual(noise(0.1, seed=3), noise(0.1, seed=4))

    def test_parts_mixed_together(self):
        mixed = mix(tone(440, 0.1), (0.1, tone(660, 0.1)))

        self.assertEqual(len(mixed), int(0.1 * RATE) * 2)

    def test_samples_are_clipped_to_16_bits(self):
        self.assertEqual(len(to_bytes([2.0, -2.0, 0.0])), 6)


class MusicTest(unittest.TestCase):
    def test_a_seed_always_composes_the_same_music(self):
        first, second = SeedMusic(7), SeedMusic(7)

        self.assertEqual([first.phrase() for _ in range(3)], [second.phrase() for _ in range(3)])
        self.assertNotEqual(SeedMusic(7).phrase(), SeedMusic(8).phrase())

    def test_the_music_does_not_touch_the_world_draws(self):
        world = generate_world(20, 15, 5, 2)
        state = world.rng.getstate()
        SeedMusic(world.seed).phrase()

        self.assertEqual(world.rng.getstate(), state)

    def test_the_menu_track_is_fixed(self):
        self.assertEqual(menu_phrase(), menu_phrase())


if __name__ == '__main__':
    unittest.main()
