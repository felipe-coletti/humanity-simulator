import unittest

from simulation.agents import Human
from simulation.agents.common import SEEK_THRESHOLD, WANDER_DISTANCE, Facing, Goal
from simulation.agents.knowledge import HOME_AFTER, HOME_REACH, SCARCITY_WINDOW, SIGHT_BACK, SIGHT_FRONT, SIGHT_SIDE
from simulation.humanity.economy import Item
from simulation.world import GROWTH, ResourceKind, Terrain, World


RIPE = GROWTH[ResourceKind.WHEAT].stages - 1


def add_human(world, x, y, **attributes):
    human = Human(len(world.humans), x, y, **attributes)
    world.humans.append(human)

    return human


class SightTest(unittest.TestCase):
    def setUp(self):
        self.world = World(80, 10, seed=1)

        for x in range(80):
            self.world.set_terrain(x, 0, Terrain.WATER)

    def test_it_goes_for_wheat_it_sees_ahead(self):
        self.world.add_resource(ResourceKind.WHEAT, 1 + SIGHT_FRONT, 5, RIPE)
        human = add_human(self.world, 1, 5, satiety=SEEK_THRESHOLD - 1, facing=Facing.RIGHT)
        self.world.update(0.1)

        self.assertIs(human.goal, Goal.GATHER)
        self.assertEqual(human.path[-1], (1 + SIGHT_FRONT, 5))

    def test_it_does_not_go_for_wheat_it_never_saw(self):
        self.world.add_resource(ResourceKind.WHEAT, 2 + SIGHT_FRONT, 5, RIPE)
        human = add_human(self.world, 1, 5, satiety=SEEK_THRESHOLD - 1, facing=Facing.RIGHT)
        self.world.update(0.1)

        self.assertIsNot(human.target_item, Item.WHEAT)

    def test_it_sees_less_far_behind_and_to_the_sides(self):
        human = add_human(self.world, 40, 5, facing=Facing.LEFT)

        self.assertTrue(human._sees(40 - SIGHT_FRONT, 5))
        self.assertTrue(human._sees(40 + SIGHT_BACK, 5))
        self.assertFalse(human._sees(41 + SIGHT_BACK, 5))
        self.assertTrue(human._sees(40, 5 + SIGHT_SIDE))
        self.assertFalse(human._sees(40, 6 + SIGHT_SIDE))

    def test_it_remembers_wheat_it_saw(self):
        self.world.add_resource(ResourceKind.WHEAT, 5, 5, RIPE)
        human = add_human(self.world, 5, 5)
        human._look(self.world)
        human.x = 40
        human._look(self.world)

        self.assertEqual(human._believed(self.world, 5, 5), (ResourceKind.WHEAT, True))

    def test_it_does_not_learn_of_a_harvest_out_of_sight(self):
        node = self.world.add_resource(ResourceKind.WHEAT, 5, 5, RIPE)
        human = add_human(self.world, 5, 5)
        human._look(self.world)
        human.x = 40
        human._look(self.world)
        node.stage = 0

        self.assertEqual(human._believed(self.world, 5, 5), (ResourceKind.WHEAT, True))

        human.x = 6
        human._look(self.world)

        self.assertEqual(human._believed(self.world, 5, 5), (ResourceKind.WHEAT, False))

    def test_it_expects_green_wheat_it_saw_to_ripen(self):
        node = self.world.add_resource(ResourceKind.WHEAT, 5, 5, RIPE - 1)
        human = add_human(self.world, 5, 5)
        human._look(self.world)
        human.x = 40
        human._look(self.world)

        self.assertEqual(human._believed(self.world, 5, 5), (ResourceKind.WHEAT, False))

        self.world.time += human._ripe_in_believed(self.world, 5, 5) + 1

        self.assertEqual(human._believed(self.world, 5, 5), (ResourceKind.WHEAT, True))
        self.assertFalse(node.mature)

    def test_it_knows_a_store_only_once_seen(self):
        ruler = add_human(self.world, 60, 5)
        territory = self.world.territories.claim(ruler.id, Item.STONE, (60, 5))
        human = add_human(self.world, 1, 5)

        self.assertNotIn(territory, human._known_territories(self.world))

        human.x = 60 - SIGHT_SIDE
        human._look(self.world)

        self.assertIn(territory, human._known_territories(self.world))


class StoreTest(unittest.TestCase):
    def setUp(self):
        self.world = World(80, 10, seed=1)
        self.world.set_terrain(72, 5, Terrain.WATER)
        self.ruler = add_human(self.world, 10, 8)
        self.ruler.inventory.add(Item.SPEAR, 1)
        territory = self.world.territories.claim(self.ruler.id, Item.STONE, (10, 5))
        territory.store.add(Item.WATER, 5)

    def worker(self, hydration):
        worker = add_human(self.world, 70, 5, employer=self.ruler.id, hydration=hydration)
        worker.learn_map(self.world)
        self.world.update(0.1)

        return worker

    def test_thirsty_far_from_the_store_it_drinks_nearby(self):
        worker = self.worker(hydration=10)

        self.assertIs(worker.goal, Goal.GATHER)
        self.assertIs(worker.target_item, Item.WATER)

    def test_with_water_enough_to_reach_it_it_goes_to_the_store(self):
        worker = self.worker(hydration=SEEK_THRESHOLD - 1)

        self.assertIs(worker.goal, Goal.HOME)


class RivalTest(unittest.TestCase):
    def test_at_the_rival_store_without_the_rival_it_stops_looking(self):
        world = World(80, 10, seed=1)
        rival = add_human(world, 70, 5)
        rival.inventory.add(Item.SPEAR, 1)
        territory = world.territories.claim(rival.id, Item.STONE, (40, 5))
        challenger = add_human(world, *territory.door)
        challenger.inventory.add(Item.SPEAR, 1)
        challenger.rival = rival.id

        self.assertFalse(challenger._go_challenge(world, only_rival=True))


class ExploringTest(unittest.TestCase):
    def setUp(self):
        self.world = World(80, 40, seed=1)

    def test_an_ambitious_human_walks_where_it_never_was(self):
        human = add_human(self.world, 40, 20, ambition=1.0)
        human._look(self.world)
        human._wander(self.world)

        self.assertIs(human.goal, Goal.WANDER)
        self.assertFalse(human._seen(self.world, *human.path[-1]))

    def test_in_need_and_knowing_nowhere_it_explores_without_ambition(self):
        human = add_human(self.world, 40, 20, ambition=0.0, hydration=SEEK_THRESHOLD - 1)
        self.world.update(0.1)

        self.assertIs(human.goal, Goal.WANDER)
        self.assertFalse(human._seen(self.world, *human.path[-1]))

    def test_in_need_it_explores_rather_than_walk_to_wheat_it_would_not_reach(self):
        self.world.add_resource(ResourceKind.WHEAT, 40 + SIGHT_SIDE, 20, RIPE)
        human = add_human(self.world, 40, 20, ambition=0.0, satiety=3)
        human._look(self.world)
        human._gather_path(Item.WHEAT, self.world)

        self.assertIsNone(human._gather_path(Item.WHEAT, self.world))

    def test_it_needs_hunger_to_last_the_harvest_and_a_second_past_arriving(self):
        # 20 tiles: 8 seconds of walking, 6.4 satiety; then 2 seconds to
        # harvest and 1 more, 2.4 satiety.
        self.world.add_resource(ResourceKind.WHEAT, 40 + SIGHT_SIDE, 20, RIPE)
        short = add_human(self.world, 40, 20, satiety=8.7)
        enough = add_human(self.world, 40, 20, satiety=8.9)

        for human in (short, enough):
            human._look(self.world)

        self.assertIsNone(short._gather_path(Item.WHEAT, self.world))
        self.assertIsNotNone(enough._gather_path(Item.WHEAT, self.world))

    def test_knowing_the_whole_map_it_walks_to_far_wheat_anyway(self):
        self.world.add_resource(ResourceKind.WHEAT, 40 + SIGHT_SIDE, 20, RIPE)
        human = add_human(self.world, 40, 20, ambition=0.0, satiety=3)
        human.learn_map(self.world)

        self.assertIsNotNone(human._gather_path(Item.WHEAT, self.world))

    def test_an_ambitious_human_not_well_fed_does_not_explore_idle(self):
        human = add_human(self.world, 40, 20, ambition=1.0, satiety=60, hydration=60)
        human._look(self.world)

        for _ in range(10):
            human._wander(self.world)
            end = human.path[-1] if human.path else human.tile

            self.assertLessEqual(max(abs(end[0] - 40), abs(end[1] - 20)), WANDER_DISTANCE)

    def test_a_human_without_ambition_stays_near_home(self):
        human = add_human(self.world, 40, 20, ambition=0.0)
        human._look(self.world)
        human.x, human.y = 70, 20

        for _ in range(10):
            human._wander(self.world)
            end = human.path[-1] if human.path else human.tile

            self.assertLessEqual(max(abs(end[0] - 40), abs(end[1] - 20)), WANDER_DISTANCE)


class HomeTest(unittest.TestCase):
    def setUp(self):
        self.world = World(80, 40, seed=1)

    def test_long_away_its_home_is_where_it_was_last_well_fed(self):
        human = add_human(self.world, 40, 20, satiety=90, hydration=90)
        human._look(self.world)
        human.x, human.y = 10, 10
        human._settle(self.world)
        self.world.time += HOME_AFTER - 1
        human._settle(self.world)

        self.assertEqual(human.home, (40, 20))

        self.world.time += 1
        human._settle(self.world)

        self.assertEqual(human.home, (10, 10))

    def test_freed_without_a_home_it_settles_again(self):
        human = add_human(self.world, 40, 20, satiety=90, hydration=90)
        human._settle(self.world)
        human.home = None
        human.away_since = None
        human._settle(self.world)
        self.world.time += HOME_AFTER
        human._settle(self.world)

        self.assertEqual(human.home, (40, 20))

    def far_gatherer(self):
        human = add_human(self.world, 40, 20)
        human._look(self.world)
        human.goal = Goal.GATHER
        human.gather_from = (40 + HOME_REACH + 1, 20)

        return human

    def test_one_long_trip_for_food_keeps_home(self):
        human = self.far_gatherer()

        for _ in range(round(SCARCITY_WINDOW * 0.3)):
            human._leave_home(1.0, self.world)

        self.assertEqual(human.home, (40, 20))
        self.assertGreater(human.scarcity, 0)

    def test_going_far_for_food_long_enough_unmarks_home(self):
        human = self.far_gatherer()

        for _ in range(SCARCITY_WINDOW):
            human._leave_home(1.0, self.world)

        self.assertIsNone(human.home)

    def test_a_worker_keeps_its_home_however_far_it_goes(self):
        human = self.far_gatherer()
        human.employer = add_human(self.world, 30, 30).id

        for _ in range(SCARCITY_WINDOW):
            human._leave_home(1.0, self.world)

        self.assertEqual(human.home, (40, 20))
        self.assertEqual(human.scarcity, 0)

    def test_without_a_home_it_makes_one_where_it_was_last_well_fed(self):
        human = add_human(self.world, 40, 20, satiety=90, hydration=90)
        human._look(self.world)
        human.home = None
        human.away_since = self.world.time
        human._settle(self.world)
        human.x, human.y = 60, 20
        human.satiety = 60
        self.world.time += HOME_AFTER
        human._settle(self.world)

        self.assertEqual(human.home, (40, 20))

    def test_back_home_the_time_away_starts_again(self):
        human = add_human(self.world, 40, 20, satiety=90, hydration=90)
        human._look(self.world)
        human.x, human.y = 10, 10
        human._settle(self.world)
        self.world.time += HOME_AFTER - 1
        human.x, human.y = 40, 20
        human._settle(self.world)
        human.x, human.y = 10, 10
        self.world.time += 1
        human._settle(self.world)

        self.assertEqual(human.home, (40, 20))


if __name__ == '__main__':
    unittest.main()
