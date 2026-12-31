import unittest

from simulation.agents import Human
from simulation.agents.common import HARDSHIP_LIMIT, HARDSHIP_WINDOW, SEEK_THRESHOLD, Goal, offers_keep
from simulation.humanity.economy import Inventory, Item
from simulation.humanity.territory import may_gather
from simulation.world import GROWTH, ResourceKind, Terrain, World


def run(world, seconds, step=0.1):
    for _ in range(round(seconds / step)):
        world.update(step)


def add_human(world, x, y, **attributes):
    human = Human(len(world.humans), x, y, **attributes)
    world.humans.append(human)

    return human


class LaborTest(unittest.TestCase):
    def setUp(self):
        # Everything belongs to one ruler: wheat, water, every tile.
        self.world = World(10, 10, seed=1)

        for x in range(10):
            self.world.set_terrain(x, 0, Terrain.WATER)

        for x in range(2, 8):
            self.world.add_resource(ResourceKind.WHEAT, x, 5, GROWTH[ResourceKind.WHEAT].stages - 1)

        self.ruler = add_human(self.world, 9, 9)
        self.ruler.inventory.add(Item.SPEAR, 1)
        self.territory = self.world.territories.claim(self.ruler.id, Item.WHEAT, (5, 5), size=20)
        self.territory.store.add(Item.WHEAT, 10)
        self.territory.store.add(Item.WATER, 10)

    def test_with_nothing_left_the_unarmed_offer_to_work(self):
        worker = add_human(self.world, 0, 9, satiety=SEEK_THRESHOLD - 1)

        # Already in debt, not yet due: no more credit.
        self.territory.ledger[worker.id] = -1
        self.territory.due[worker.id] = 10**9

        run(self.world, 15)

        self.assertEqual(worker.employer, self.ruler.id)
        self.assertGreater(worker.satiety, SEEK_THRESHOLD - 1)

    def test_hardship_is_the_share_of_time_spent_paying(self):
        # Armed, so it never joins and its hardship is never reset.
        human = add_human(self.world, 0, 9)
        human.inventory.add(Item.SPEAR, 1)

        # Paying all the time for a whole window.
        for _ in range(round(HARDSHIP_WINDOW * 10)):
            human.satiety = human.hydration = 100
            human.paying = True
            human.update(0.1, self.world)

        self.assertGreater(human.hardship, HARDSHIP_LIMIT)

    def _pay_for_a_window(self, human):
        for _ in range(round(HARDSHIP_WINDOW * 10)):
            # Busy paying the whole time: it decides nothing else.
            human.satiety = human.hydration = 100
            human.rest_time = 1.0
            human.paying = True
            human.update(0.1, self.world)

    def test_a_worker_s_first_shortage_adds_no_hardship(self):
        # The store has nothing to keep it with.
        self.territory.store.remove(Item.WHEAT, 10)
        self.territory.store.remove(Item.WATER, 10)
        worker = add_human(self.world, 5, 5, employer=self.ruler.id, grace=self.ruler.id)
        self._pay_for_a_window(worker)

        self.assertEqual(worker.hardship, 0.0)
        self.assertTrue(worker.in_grace)

    def test_once_kept_again_a_shortage_adds_hardship(self):
        worker = add_human(self.world, 5, 5, employer=self.ruler.id, grace=self.ruler.id, in_grace=True)

        # Inside the territory, it takes its keep from the store.
        worker._tend_store(self.world)

        self.assertIsNone(worker.grace)
        self._pay_for_a_window(worker)
        self.assertGreater(worker.hardship, HARDSHIP_LIMIT)

    def test_after_hardship_they_accept_an_offer(self):
        self.world.territories.claim(99, Item.STONE, (0, 0), size=1)
        human = add_human(self.world, 0, 9, hardship=HARDSHIP_LIMIT)
        human.inventory.add(Item.WOOD, 5)

        run(self.world, 15)

        self.assertEqual(human.employer, self.ruler.id)
        self.assertEqual(human.hardship, 0)

    def test_without_hardship_they_keep_buying(self):
        self.world.territories.claim(99, Item.STONE, (0, 0), size=1)
        human = add_human(self.world, 0, 9, hardship=HARDSHIP_LIMIT - 0.1)

        human.update(0.1, self.world)

        self.assertIsNone(human.employer)
        self.assertFalse(human._accept_offer(self.world))

    def test_an_offer_needs_food_and_water(self):
        store = Inventory()
        store.add(Item.WHEAT, 3)
        self.assertFalse(offers_keep(store))

        store.add(Item.WATER, 1)
        self.assertTrue(offers_keep(store))

    def test_with_something_to_pay_they_buy_instead(self):
        self.world.territories.claim(99, Item.STONE, (0, 0), size=1)
        buyer = add_human(self.world, 0, 9, satiety=SEEK_THRESHOLD - 1)
        buyer.inventory.add(Item.WOOD, 5)

        run(self.world, 15)

        self.assertIsNone(buyer.employer)
        self.assertGreater(self.world.trades, 0)

    def test_the_armed_never_offer_to_work(self):
        armed = add_human(self.world, 0, 9, satiety=SEEK_THRESHOLD - 1)
        armed.inventory.add(Item.SPEAR, 1)

        run(self.world, 15)

        self.assertIsNone(armed.employer)

    def test_work_goes_to_the_ruler(self):
        worker = add_human(self.world, 5, 6, employer=self.ruler.id)
        store = self.territory.store

        def stocked():
            # Bread is a wheat and a water, baked by the ruler from the
            # store.
            return store.count(Item.WHEAT) + store.count(Item.WATER) + 2 * store.count(Item.BREAD)

        # The ruler first takes its own reserve from the store.
        self.world.update(0.1)
        before = stocked()

        run(self.world, 20)

        # The land has wheat and, by the water, water: the worker
        # gathers both for the store.
        self.assertGreater(stocked(), before)
        self.assertFalse(worker.inventory.has(Item.WHEAT) and worker.inventory.count(Item.WHEAT) > 2)

    def test_the_keep_is_only_the_reserve(self):
        worker = add_human(self.world, 5, 5, employer=self.ruler.id)

        self.world.update(0.1)

        self.assertLessEqual(worker.inventory.count(Item.WHEAT) + worker.inventory.count(Item.BREAD), 2)
        self.assertLessEqual(worker.inventory.count(Item.WATER), 2)

    def test_workers_gather_inside_only_for_the_ruler(self):
        worker = add_human(self.world, 5, 5, employer=self.ruler.id)

        self.assertFalse(may_gather(self.world, worker, 5, 5))
        self.assertTrue(may_gather(self.world, worker, 5, 5, for_ruler=True))

        stranger = add_human(self.world, 5, 5)
        self.assertFalse(may_gather(self.world, stranger, 5, 5, for_ruler=True))

    def test_ruler_stops_working_with_workers(self):
        add_human(self.world, 5, 6, employer=self.ruler.id)
        self.territory.store.remove(Item.WHEAT, 10)

        run(self.world, 20)

        self.assertEqual(self.ruler.deposit_to, None)
        self.assertNotIn('work', self.ruler.activity)

    def test_workers_are_freed_when_the_ruler_dies(self):
        worker = add_human(self.world, 5, 6, employer=self.ruler.id)
        self.ruler.die()

        self.world.update(0.1)

        self.assertIsNone(worker.employer)
        self.assertEqual(len(self.world.territories), 0)

    def test_workers_do_not_seek_power(self):
        worker = add_human(self.world, 5, 6, employer=self.ruler.id, aspiring=True, ambition=1.0)

        run(self.world, 30)

        self.assertFalse(worker.armed)
        self.assertIsNone(self.world.territories.of(worker.id))


class HarvestTest(unittest.TestCase):
    def test_workers_harvest_wheat_planted_in_their_rulers_land(self):
        world = World(20, 20, seed=1)
        ruler = add_human(world, 1, 1)
        ruler.inventory.add(Item.SPEAR, 1)
        territory = world.territories.claim(ruler.id, Item.STONE, (10, 10))
        world.add_resource(ResourceKind.WHEAT, 8, 10, GROWTH[ResourceKind.WHEAT].stages - 1)
        worker = add_human(world, 10, 10, employer=ruler.id)
        # Fed, so neither eats the wheat.
        worker.satiety = worker.hydration = ruler.satiety = ruler.hydration = 100

        self.assertTrue(worker._work(world))
        self.assertIs(worker.target_item, Item.WHEAT)

        run(world, 6)

        # Harvested, then carried to the store's door; the ruler and the
        # worker may take their reserve from it.
        self.assertEqual(world.resource_at(8, 10).stage, 0)
        self.assertEqual(
            sum(holder.count(Item.WHEAT) for holder in (territory.store, ruler.inventory, worker.inventory)), 2
        )


class CarryTest(unittest.TestCase):
    def setUp(self):
        self.world = World(20, 20, seed=1)
        self.ruler = add_human(self.world, 1, 1)
        self.territory = self.world.territories.claim(self.ruler.id, Item.WOOD, (10, 10))
        self.worker = add_human(self.world, 12, 12, employer=self.ruler.id)
        self.worker.satiety = self.worker.hydration = 100

    def test_what_is_gathered_for_the_store_is_carried_to_its_door(self):
        self.worker.load_for = self.territory.id
        self.worker.load.add(Item.WOOD, 6)

        self.assertEqual(self.territory.wood, 0)
        self.assertTrue(self.worker._haul(self.world, now=True))

        for _ in range(60):
            self.world.advance(0.1)

        self.assertEqual(self.territory.wood, 6)
        self.assertEqual(self.worker.load.total, 0)

    def test_the_load_shares_the_hands_with_its_own_goods(self):
        self.worker.inventory.add(Item.WATER, 2)
        self.worker.deposit_to = self.territory.id
        self.worker.goal = Goal.GATHER
        self.worker.target_item = Item.WOOD
        ripe = GROWTH[ResourceKind.TREE].stages - 1
        self.world.add_resource(ResourceKind.TREE, 12, 12, ripe)

        # Three trees' wood, 3 each: only 8 fit beside its 2 water.
        for _ in range(3):
            self.world.resource_at(12, 12).stage = ripe
            self.worker._finish_gathering(self.world)
            self.worker.deposit_to = self.territory.id
            self.worker.goal = Goal.GATHER
            self.worker.target_item = Item.WOOD

        self.assertEqual(self.worker.load.total + self.worker.inventory.total, 10)
        self.assertEqual(self.worker.inventory.space, 0)

    def test_it_goes_once_it_has_what_the_building_takes(self):
        self.territory.wood = 17
        self.worker.load_for = self.territory.id
        self.worker.load.add(Item.WOOD, 2)

        self.assertFalse(self.worker._haul(self.world))

        self.worker.load.add(Item.WOOD, 1)

        self.assertTrue(self.worker._haul(self.world))


if __name__ == '__main__':
    unittest.main()
