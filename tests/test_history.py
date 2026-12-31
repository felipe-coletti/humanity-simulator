import unittest

from simulation.humanity.economy import Item
from simulation.world import World, generate_world
from simulation.world.events import Kind
from simulation.world.history import History, clock


class HistoryTest(unittest.TestCase):
    def test_clock(self):
        self.assertEqual(clock(65), '1:05')
        self.assertEqual(clock(3725), '1:02:05')

    def test_ordinary_events_are_told_only_the_first_time(self):
        world = World(10, 10, seed=1)
        history = History()

        for _ in range(3):
            world.record(Kind.TRADE, item=Item.WATER, buyer=None, seller=None, between_rulers=False)

        history.follow(world)

        self.assertEqual([line.text for line in history.lines], ['First trade, for water.'])

    def test_milestones_are_told_every_time(self):
        world = World(10, 10, seed=1)
        history = History()
        world.record(Kind.CLAIM, ruler=1, territory=0, item=Item.STONE)
        world.record(Kind.CLAIM, ruler=2, territory=1, item=Item.WOOD)
        history.follow(world)

        self.assertEqual(len(history.lines), 2)

    def test_a_ruler_is_told_as_one_even_after_losing_its_land(self):
        world = World(10, 10, seed=1)
        history = History()
        world.record(Kind.CLAIM, ruler=1, territory=0, item=Item.STONE)
        world.record(Kind.DEATH, human=1, child=False)
        history.follow(world)

        self.assertEqual(history.lines[-1].text, 'Ruler #1 died.')

    def test_humans_keep_the_territory_they_belonged_to(self):
        world = World(20, 20, seed=1)
        from simulation.agents import Human

        ruler, worker, free = Human(0, 2, 2), Human(1, 3, 3, employer=0), Human(2, 4, 4)
        world.humans += [ruler, worker, free]
        territory = world.territories.claim(ruler.id, Item.STONE, (5, 5))
        history = History()
        world.record(Kind.JOINED, worker=1, ruler=0, bound=False)
        world.record(Kind.THEFT, human=2, territory=territory.id, item=Item.STONE)
        history.follow(world)

        # By how the line shows them: their number, or a display name.
        self.assertEqual(history.lines[0].territories, {'#0': territory.id, '#1': territory.id})
        self.assertEqual(history.lines[1].territories, {})

    def test_a_display_name_is_told_and_keeps_its_territory(self):
        world = World(20, 20, seed=1)
        from simulation.agents import Human

        ruler = Human(0, 2, 2)
        ruler.display_name = 'Ana'
        world.humans.append(ruler)
        world.territories.claim(ruler.id, Item.STONE, (5, 5))
        world.record(Kind.CLAIM, ruler=0, territory=0, item=Item.STONE)
        history = History()
        history.follow(world)

        self.assertEqual(history.lines[0].text, 'Ana claimed land for stone.')
        self.assertEqual(history.lines[0].territories, {'Ana': 0})

    def test_every_pregnancy_and_birth_is_told(self):
        world = World(10, 10, seed=1)
        history = History()

        for child in (5, 6):
            world.record(Kind.PREGNANCY, mother=1, father=2)
            world.record(Kind.BIRTH, child=child, mother=1, father=2)

        history.follow(world)

        self.assertEqual(
            [line.text for line in history.lines],
            [
                '#1 is pregnant by #2.',
                '#5 was born to #1 and #2.',
                '#1 is pregnant by #2.',
                '#6 was born to #1 and #2.',
            ],
        )

    def test_a_long_world_tells_a_history(self):
        world = generate_world(80, 60, 3, 12)
        history = History()

        # Long enough for ordinary events to repeat, which are told once.
        for _ in range(12000):
            world.update(0.1)
            history.follow(world)

        texts = [line.text for line in history.lines]

        self.assertTrue(any('claimed land' in text for text in texts))
        # Ordinary events are told once each.
        firsts = [text.split(':')[0].split(',')[0] for text in texts if text.startswith('First')]
        self.assertEqual(len(firsts), len(set(firsts)))
        self.assertLess(len(texts), len(world.events))
        self.assertEqual([line.time for line in history.lines], sorted(line.time for line in history.lines))


if __name__ == '__main__':
    unittest.main()
