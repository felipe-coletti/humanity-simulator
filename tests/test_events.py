import unittest

from simulation.world import generate_world
from simulation.world.events import Kind
from simulation.world.world import STEP


def history(frame, seconds=2000):
    world = generate_world(80, 60, 1, 12)
    frames = round(seconds / frame)

    for _ in range(frames):
        world.advance(frame)

    return world, [(round(event.time, 6), event.kind, event.data) for event in world.events]


class StepTest(unittest.TestCase):
    def test_a_seed_tells_the_same_story_at_any_frame_rate(self):
        slow, slow_events = history(0.05)
        fast, fast_events = history(1 / 60)

        self.assertGreaterEqual(len({event[1] for event in slow_events}), 5)
        self.assertAlmostEqual(slow.time, fast.time, delta=STEP)
        steps = round(min(slow.time, fast.time) / STEP)
        cut = steps * STEP + 1e-6

        self.assertEqual(
            [event for event in slow_events if event[0] <= cut],
            [event for event in fast_events if event[0] <= cut],
        )
        self.assertEqual(
            [(h.id, h.alive) for h in slow.humans if h.born_at <= cut],
            [(h.id, h.alive) for h in fast.humans if h.born_at <= cut],
        )

    def test_the_world_advances_only_in_whole_steps(self):
        world = generate_world(20, 20, 1, 2)

        self.assertEqual(world.advance(STEP / 2), 0)
        self.assertEqual(world.time, 0)
        self.assertEqual(world.advance(STEP / 2), 1)
        self.assertAlmostEqual(world.time, STEP)


class EventsTest(unittest.TestCase):
    def test_counts_come_from_the_events(self):
        world = generate_world(40, 30, 3, 6)

        for _ in range(3000):
            world.update(STEP)

        self.assertEqual(world.trades, len(world.events.of(Kind.TRADE)))
        self.assertEqual(world.births, len(world.events.of(Kind.BIRTH)))
        self.assertEqual(
            len(world.events.of(Kind.DEATH)),
            sum(1 for human in world.humans if not human.alive),
        )
        self.assertEqual(sorted(event.time for event in world.events), [event.time for event in world.events])


if __name__ == '__main__':
    unittest.main()
