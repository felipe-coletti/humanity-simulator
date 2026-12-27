import unittest

from simulation.agents import Human, Sex
from simulation.agents.family import CHILDHOOD, _fears, _mate, heir_of, inherit, worker_price
from simulation.humanity.economy.prices import value
from simulation.world.events import Kind
from simulation.humanity.economy import Item
from simulation.humanity.territory.conflict import take_sides
from simulation.world import World


def run(world, seconds, step=0.1):
    for _ in range(round(seconds / step)):
        world.update(step)


def add_human(world, x, y, armed=False, **attributes):
    human = Human(len(world.humans), x, y, **attributes)
    world.humans.append(human)

    if armed:
        human.inventory.add(Item.SPEAR, 1)

    return human


def add_child(world, mother, father, born_at, sex, x=None, y=None):
    child = add_human(
        world, x if x is not None else mother.x, y if y is not None else mother.y,
        sex=sex, mother=mother.id, father=father.id, born_at=born_at,
        grows_at=world.time + CHILDHOOD, raised_by=mother.id,
    )

    return child


class BirthTest(unittest.TestCase):
    def setUp(self):
        self.world = World(30, 30, seed=1)
        self.mother = add_human(self.world, 10, 10, sex=Sex.FEMALE, strength=1.0, ambition=0.2)
        self.father = add_human(self.world, 11, 10, sex=Sex.MALE, strength=1.4, ambition=0.6)

        # Fed with what they carry, so they stay well fed and close.
        for human in (self.mother, self.father):
            human.inventory.add(Item.WHEAT, 4)
            human.inventory.add(Item.WATER, 4)

    def test_a_well_fed_pair_has_a_child_after_the_pregnancy(self):
        # Near each other, a well-fed pair conceives sooner or later.
        for _ in range(3000):
            self.mother.x, self.mother.y, self.father.x, self.father.y = 10, 10, 11, 10
            self.mother.satiety = self.mother.hydration = self.father.satiety = self.father.hydration = 90
            self.world.update(0.1)

            if self.mother.pregnant:
                break

        self.assertTrue(self.mother.pregnant)
        self.assertEqual(self.mother.pregnant_by, self.father.id)
        self.assertFalse(self.father.pregnant)

        self.mother.due_at = self.world.time
        self.world.update(0.1)

        child = self.world.humans[-1]
        self.assertEqual(self.world.births, 1)
        self.assertTrue(child.child)
        self.assertEqual((child.mother, child.father, child.raised_by), (self.mother.id, self.father.id, self.mother.id))
        self.assertAlmostEqual(child.strength, 1.2, delta=0.5)
        self.assertFalse(self.mother.pregnant)

    def test_a_pregnant_female_gets_hungry_faster(self):
        other = add_human(self.world, 20, 20, sex=Sex.FEMALE)
        self.mother.pregnant_by = self.father.id
        self.mother.due_at = 1000
        self.mother.inventory = type(self.mother.inventory)()
        self.mother.satiety = other.satiety = 90
        self.mother.update(1.0, self.world)
        other.update(1.0, self.world)

        self.assertLess(self.mother.satiety, other.satiety)

    def test_the_hungry_have_no_children(self):
        self.mother.satiety = 50
        self.mother.inventory.remove(Item.WHEAT, 4)
        self.world.update(0.1)

        self.assertFalse(self.mother.pregnant)

    def test_two_females_have_no_children(self):
        self.father.sex = Sex.FEMALE
        self.world.update(0.1)

        self.assertFalse(self.mother.pregnant or self.father.pregnant)

    def test_a_child_eats_from_whoever_raises_it_and_grows_into_its_place(self):
        ruler = add_human(self.world, 1, 1, armed=True)
        self.world.territories.claim(ruler.id, Item.WATER, (25, 25))
        self.mother.employer = ruler.id
        child = add_child(self.world, self.mother, self.father, 0, Sex.MALE, 10, 11)
        child.satiety = 20
        wheat = self.mother.inventory.count(Item.WHEAT)

        self.world.update(0.1)

        self.assertLess(self.mother.inventory.count(Item.WHEAT), wheat)
        self.assertGreater(child.satiety, 20)

        child.grows_at = self.world.time
        self.world.update(0.1)

        self.assertFalse(child.child)
        self.assertEqual(child.employer, ruler.id)

    def test_children_and_the_pregnant_stay_out_of_fights(self):
        ruler = add_human(self.world, 20, 20, armed=True)
        self.world.territories.claim(ruler.id, Item.WATER, (20, 20))
        challenger = add_human(self.world, 21, 20, armed=True)
        child = add_child(self.world, self.mother, self.father, 0, Sex.MALE, 20, 21)
        pregnant = add_human(self.world, 19, 20, armed=True, sex=Sex.FEMALE, pregnant_by=self.father.id, due_at=99)

        attack, defense = take_sides(self.world, challenger, ruler)

        self.assertNotIn(child, attack + defense)
        self.assertNotIn(pregnant, attack + defense)
        self.assertFalse(pregnant._pursue_ambition(self.world))


class HeirTest(unittest.TestCase):
    def setUp(self):
        self.world = World(40, 30, seed=1)
        self.ruler = add_human(self.world, 5, 5, armed=True, sex=Sex.MALE)
        self.territory = self.world.territories.claim(self.ruler.id, Item.STONE, (5, 5))
        self.other = add_human(self.world, 30, 20, armed=True, sex=Sex.MALE)
        self.world.territories.claim(self.other.id, Item.WATER, (30, 20))
        self.mother = add_human(self.world, 30, 22, sex=Sex.FEMALE, employer=self.other.id)
        self.ruler.learn_map(self.world)

    def test_a_stronger_ruler_takes_the_mother_of_its_heir(self):
        self.ruler.strength = 1.5
        self.other.strength = 0.5
        daughter = add_child(self.world, self.mother, self.ruler, 0, Sex.FEMALE)

        self.world.update(0.1)

        self.assertEqual(self.ruler.heir, daughter.id)
        self.assertEqual(self.mother.employer, self.ruler.id)
        self.assertEqual(daughter.raised_by, self.mother.id)
        self.assertEqual(len(self.world.events.of(Kind.WORKER_TAKEN)), 1)

    def test_a_weaker_ruler_pays_for_the_mother_of_its_heir(self):
        self.ruler.strength = 0.5
        self.other.strength = 1.5
        own = self.territory
        theirs = self.world.territories.of(self.other.id)
        own.store.add(Item.STONE, 40)
        price = worker_price(self.world, theirs)
        before = own.store.count(Item.STONE)
        add_child(self.world, self.mother, self.ruler, 0, Sex.FEMALE)

        self.world.update(0.1)

        self.assertEqual(self.mother.employer, self.ruler.id)
        self.assertGreaterEqual((before - own.store.count(Item.STONE)) * value(self.world, Item.STONE), price)
        self.assertEqual(len(self.world.events.of(Kind.WORKER_BOUGHT)), 1)

    def test_an_adult_heir_of_another_ruler_is_paid_for_too(self):
        self.ruler.strength = 0.5
        self.other.strength = 1.5
        heir = add_human(self.world, 30, 21, sex=Sex.MALE, father=self.ruler.id, employer=self.other.id)

        self.world.update(0.1)

        self.assertEqual(heir.employer, self.other.id)

        self.territory.store.add(Item.STONE, 40)
        self.world.update(0.1)

        self.assertEqual(heir.employer, self.ruler.id)
        self.assertEqual(len(self.world.events.of(Kind.WORKER_BOUGHT)), 1)

    def test_a_ruler_who_cannot_pay_leaves_the_mother_where_she_is(self):
        self.ruler.strength = 0.5
        self.other.strength = 1.5
        add_child(self.world, self.mother, self.ruler, 0, Sex.FEMALE)

        self.world.update(0.1)

        self.assertEqual(self.mother.employer, self.other.id)

    def test_a_son_takes_the_place_of_an_elder_daughter(self):
        self.ruler.strength = 1.5
        daughter = add_child(self.world, self.mother, self.ruler, 0, Sex.FEMALE)
        self.world.update(0.1)
        son = add_child(self.world, self.mother, self.ruler, 5, Sex.MALE)
        self.world.update(0.1)

        self.assertIs(heir_of(self.world, self.ruler), son)
        self.assertEqual(self.ruler.heir, son.id)
        self.assertNotEqual(self.ruler.heir, daughter.id)

    def test_an_adult_armed_heir_inherits(self):
        heir = add_human(self.world, 6, 6, armed=True, sex=Sex.MALE, father=self.ruler.id, employer=self.ruler.id)
        worker = add_human(self.world, 7, 7, employer=self.ruler.id)
        self.world.update(0.1)

        self.ruler.die()
        self.world.update(0.1)

        self.assertIs(self.world.territories.of(heir.id), self.territory)
        self.assertIsNone(heir.employer)
        self.assertEqual(worker.employer, heir.id)
        self.assertEqual(self.world.inheritances, 1)

    def test_a_child_heir_does_not_inherit(self):
        heir = add_child(self.world, self.mother, self.ruler, 0, Sex.MALE)
        self.world.update(0.1)

        self.assertFalse(inherit(self.world, self.territory, self.ruler))

        self.ruler.die()
        self.world.update(0.1)

        self.assertIsNone(self.world.territories.of(heir.id))
        self.assertIsNone(self.world.territories.of(self.ruler.id))

    def test_the_heir_is_armed_first(self):
        heir = add_human(self.world, 6, 6, sex=Sex.MALE, father=self.ruler.id, employer=self.ruler.id, strength=1.5)
        self.ruler.strength = 0.5
        self.ruler.inventory.add(Item.SPEAR, 1)
        self.world.update(0.1)

        self.ruler._arm_guard(self.world)

        self.assertTrue(heir.guard)

    def test_the_ruler_buys_the_stone_it_cannot_gather(self):
        heir = add_human(self.world, 6, 6, sex=Sex.MALE, father=self.ruler.id, employer=self.ruler.id)
        self.ruler.inventory.remove(Item.SPEAR)
        self.ruler.inventory.add(Item.SPEAR, 1)
        self.ruler.inventory.add(Item.WOOD, 1)
        self.ruler.inventory.add(Item.WATER, 4)
        self.territory.store.remove(Item.STONE, self.territory.store.count(Item.STONE))
        seller = self.world.territories.of(self.other.id)
        seller.store.add(Item.STONE, 2)
        self.world.update(0.1)

        for _ in range(3000):
            self.world.update(0.1)

            if heir.guard:
                break

        self.assertEqual(self.world.arms_bought, 1)
        self.assertTrue(heir.guard)

    def test_with_no_stone_for_sale_the_ruler_buys_a_spear(self):
        heir = add_human(self.world, 6, 6, sex=Sex.MALE, father=self.ruler.id, employer=self.ruler.id)
        self.ruler.inventory.add(Item.WOOD, 1)
        self.ruler.inventory.add(Item.WATER, 4)
        self.territory.store.remove(Item.STONE, self.territory.store.count(Item.STONE))
        self.world.territories.of(self.other.id).store.add(Item.SPEAR, 1)

        for _ in range(3000):
            self.world.update(0.1)

            if heir.guard:
                break

        self.assertEqual(self.world.arms_bought, 1)
        self.assertTrue(heir.guard)


class FatherTest(unittest.TestCase):
    def test_the_strong_and_ambitious_father_more_children(self):
        from simulation.agents.family import _choose_father
        world = World(10, 10, seed=1)
        strong, weak = Human(0, 1, 1), Human(1, 1, 1)
        strong.strength, strong.ambition = 1.0, 0.9
        weak.strength, weak.ambition = 0.4, 0.2
        fathers = [_choose_father(world, [weak, strong]) for _ in range(1000)]

        # 0.9 against 0.08: about 92 in 100.
        self.assertGreater(fathers.count(strong), 850)
        self.assertGreater(fathers.count(weak), 30)

    def test_low_ambition_mates_with_the_first_male_nearby(self):
        from simulation.agents.family import _choose_father
        world = World(10, 10, seed=1)
        first, strong = Human(0, 1, 1), Human(1, 1, 1)
        first.strength, first.ambition = 0.5, 0.1
        strong.strength, strong.ambition = 1.5, 1.0
        woman = Human(2, 1, 1)
        woman.ambition = 0.3

        self.assertEqual({_choose_father(world, [first, strong], woman).id for _ in range(50)}, {0})

        woman.ambition = 0.7
        self.assertIn(1, {_choose_father(world, [first, strong], woman).id for _ in range(50)})

    def test_with_no_ambition_any_may_father(self):
        from simulation.agents.family import _choose_father
        world = World(10, 10, seed=1)
        men = [Human(i, 1, 1) for i in range(2)]

        for man in men:
            man.ambition = 0.0

        self.assertEqual({_choose_father(world, men).id for _ in range(200)}, {0, 1})

class KinTest(unittest.TestCase):
    def setUp(self):
        from simulation.agents.family import CHILDHOOD
        self.world = World(20, 20, seed=1)
        self.mother = Human(0, 5, 5)
        self.son = Human(1, 5, 5)
        self.son.sex = Sex.MALE
        self.son.mother = 0
        self.son.raiser = 0
        self.son.born_at = 0.0
        self.mother.born_at = -1000.0
        self.son.grew_at = CHILDHOOD
        self.world.humans += [self.mother, self.son]

    def test_kin_are_waiting_for_a_childhood_after_growing_up(self):
        from simulation.agents.family import KIN_WAIT, _waiting, kin

        self.assertTrue(kin(self.mother, self.son))
        self.world.time = self.son.grew_at + KIN_WAIT - 1
        self.assertTrue(_waiting(self.world, self.mother, self.son))
        self.world.time = self.son.grew_at + KIN_WAIT + 1
        self.assertFalse(_waiting(self.world, self.mother, self.son))

    def test_whoever_raised_a_child_is_only_waiting(self):
        from simulation.agents.family import KIN_WAIT, _waiting, _refuses, kin
        raiser = Human(2, 5, 5)
        raiser.born_at = -1000.0
        child = Human(3, 5, 5)
        child.raiser = 2
        child.grew_at = 300.0
        self.world.time = 300.0 + KIN_WAIT - 1

        self.assertFalse(kin(raiser, child))
        self.assertTrue(_waiting(self.world, raiser, child))
        self.assertFalse(any(_refuses(self.world, raiser, child) for _ in range(50)))

    def test_a_ruler_with_no_heir_always_refuses_kin(self):
        from simulation.agents.family import _refuses
        self.mother.inventory.add(Item.SPEAR, 1)
        self.world.territories.claim(self.mother.id, Item.STONE, (5, 5))

        self.assertTrue(all(_refuses(self.world, self.mother, self.son) for _ in range(50)))

    def test_others_refuse_kin_now_and_then(self):
        from simulation.agents.family import _refuses
        refusals = sum(_refuses(self.world, self.mother, self.son) for _ in range(2000))

        # 12.5% of the time.
        self.assertGreater(refusals, 150)
        self.assertLess(refusals, 350)

class FirstLoverTest(unittest.TestCase):
    def setUp(self):
        self.world = World(20, 20, seed=1)
        self.ruler = add_human(self.world, 5, 5, sex=Sex.MALE, strength=1.0)
        self.world.territories.claim(self.ruler.id, Item.WATER, (5, 5))
        self.lover = add_human(self.world, 6, 5, sex=Sex.FEMALE, strength=1.0)
        self.other = add_human(self.world, 4, 5, sex=Sex.FEMALE, strength=1.0)
        self.ruler.first_lover = self.lover.id

    def test_a_ruler_who_would_lose_to_its_first_lover_armed_keeps_to_them(self):
        self.assertTrue(_fears(self.world, self.ruler, self.other))
        self.assertFalse(_fears(self.world, self.ruler, self.lover))

    def test_with_guards_enough_it_takes_another(self):
        for x in (3, 7):
            add_human(self.world, x, 6, armed=True, employer=self.ruler.id, strength=1.0)

        self.assertFalse(_fears(self.world, self.ruler, self.other))

    def test_a_dead_first_lover_is_no_threat(self):
        self.lover.alive = False

        self.assertFalse(_fears(self.world, self.ruler, self.other))

    def test_a_female_ruler_counts_herself_pregnant(self):
        world = World(20, 20, seed=1)
        ruler = add_human(world, 5, 5, armed=True, sex=Sex.FEMALE, strength=1.0)
        world.territories.claim(ruler.id, Item.WATER, (5, 5))
        lover = add_human(world, 6, 5, sex=Sex.MALE, strength=1.0)
        other = add_human(world, 4, 5, sex=Sex.MALE, strength=1.0)
        ruler.first_lover = lover.id

        # Armed she would beat him at full strength, not pregnant.
        self.assertTrue(_fears(world, ruler, other))
        self.assertFalse(_fears(world, ruler, lover))

    def test_the_first_child_makes_the_first_lover(self):
        world = World(20, 20, seed=1)
        female = add_human(world, 5, 5, sex=Sex.FEMALE)
        male = add_human(world, 6, 5, sex=Sex.MALE)

        # Fed and side by side, drawn until she conceives.
        for _ in range(3000):
            for human in (female, male):
                human.satiety = human.hydration = 100

            _mate(world, 1.0)

            if female.pregnant:
                break

        self.assertEqual((female.first_lover, male.first_lover), (male.id, female.id))

    def test_a_dead_first_lover_leaves_the_place_to_the_next(self):
        world = World(20, 20, seed=1)
        female = add_human(world, 5, 5, sex=Sex.FEMALE)
        dead = add_human(world, 9, 9, sex=Sex.MALE)
        dead.alive = False
        male = add_human(world, 6, 5, sex=Sex.MALE)
        female.first_lover = dead.id

        for _ in range(3000):
            for human in (female, male):
                human.satiety = human.hydration = 100

            _mate(world, 1.0)

            if female.pregnant:
                break

        self.assertEqual(female.first_lover, male.id)


if __name__ == '__main__':
    unittest.main()


class HardshipTest(unittest.TestCase):
    def setUp(self):
        self.world = World(20, 20, seed=1)
        self.female = Human(0, 5, 5)
        self.male = Human(1, 5, 5)
        self.male.sex = Sex.MALE

    def test_without_hardship_nothing_is_drawn(self):
        from simulation.agents.family import _strained
        state = self.world.rng.getstate()

        self.assertFalse(_strained(self.world, self.female, self.male))
        self.assertEqual(self.world.rng.getstate(), state)

    def test_full_hardship_on_either_side_refuses(self):
        from simulation.agents.family import _strained

        self.male.hardship = 1.0
        self.assertTrue(all(_strained(self.world, self.female, self.male) for _ in range(50)))
        self.male.hardship, self.female.hardship = 0.0, 1.0
        self.assertTrue(all(_strained(self.world, self.female, self.male) for _ in range(50)))

    def test_refusal_follows_hardship(self):
        from simulation.agents.family import _strained

        self.female.hardship = 0.3
        refused = sum(_strained(self.world, self.female, self.male) for _ in range(2000))
        self.assertTrue(500 < refused < 700)
