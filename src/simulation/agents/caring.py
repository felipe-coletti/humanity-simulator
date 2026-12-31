'''
Caring for kin, as a mindset may have it (see simulation.mindsets).
A human who counts the children it raises walks at their pace, waiting
for a child left behind, checks before a trip that what it carries
lasts them too, and lets them eat and drink first. An adult who sees
someone its mindset gives to short of food or water it carries beyond
its reserve may go and give them a unit.
'''

from simulation.agents.common import FOODS, FULL, RESERVE, WALK_SPEED, Goal
from simulation.mindsets import decide
from simulation.world.events import Kind
from simulation.world.pathfinding import find_path


# Tiles within which a child eats and drinks from what its raiser
# carries (see family.feed), and kin are given to.
CHILD_REACH = 2

# Longest a raiser waits, at a time, for a child left behind.
CHILD_WAIT = 10.0

# How much longer a walk takes at a child's pace, for the trip check.
CHILD_PACE = 2.0


class Caring:
    '''
    Caring for kin and giving to others, as a mindset may have it.
    '''

    def _children(self, world):
        '''
        The children it raises, on any day.
        '''
        if world is None:
            return []

        return [h for h in world.humans if h.alive and h.child and h.raised_by == self.id]

    def _reserve(self, attribute, world=None):
        '''
        Units it keeps for a need: its own reserve and one more for each
        child it raises, who eats and drinks from what it carries.
        '''
        return RESERVE[attribute] + len(self._children(world))

    def _go_to_hungry_child(self, world):
        '''
        On Christmas, a child it raises out of reach, hungry or thirsty,
        brings it back with what the child lacks.
        '''
        if not decide(world, self, 'cares_for_children'):
            return False

        for child in self._children(world):
            if max(abs(child.tile[0] - self.tile[0]), abs(child.tile[1] - self.tile[1])) <= CHILD_REACH:
                continue

            for attribute, goods in FOODS.items():
                if getattr(child, attribute) > FULL / 2:
                    continue

                good = next((good for good in goods if self.inventory.has(good)), None)

                if good is None:
                    continue

                cx, cy = child.tile
                path = find_path(world, self.tile, lambda x, y, cx=cx, cy=cy: abs(x - cx) <= 1 and abs(y - cy) <= 1)

                if path is None:
                    continue

                self.goal = Goal.SHARE
                self.target_item = good
                self.share_with = child.id
                self.path = path

                if not path:
                    self._give(world)

                return True

        return False

    def _raised_children(self, world):
        if world is None or not decide(world, self, 'cares_for_children'):
            return []

        return self._children(world)

    def _waits_for_child(self, dt, world):
        '''
        Walking, it stops while a child it raises is out of reach,
        CHILD_WAIT seconds at most at a time.
        '''
        behind = any(
            max(abs(child.tile[0] - self.tile[0]), abs(child.tile[1] - self.tile[1])) > CHILD_REACH
            for child in self._raised_children(world)
        )

        if not behind:
            self.waited_for_child = 0.0
            return False

        if self.waited_for_child >= CHILD_WAIT:
            return False

        self.waited_for_child += dt

        return True

    def _walk_seconds(self, path, world):
        seconds = len(path) / WALK_SPEED

        return seconds * CHILD_PACE if self._raised_children(world) else seconds

    def _feed_children(self, world):
        '''
        Children it raises within reach eat and drink from what it
        carries before it does.
        '''
        from simulation.agents.family import feed

        for child in self._raised_children(world):
            feed(world, child)

    def _share(self, world):
        '''
        An adult who sees someone its mindset gives to in need of what
        it carries beyond its reserve may go and give them a unit: once
        per need, with a chance of 1 minus its ambition.
        '''
        if self.child:
            return False

        for other in world.humans:
            if other is self or not other.alive or other.child:
                continue

            if not decide(world, self, 'gives_to', other):
                continue

            for attribute in ('satiety', 'hydration'):
                key = (other.id, attribute)

                if attribute not in other._missing_needs():
                    self.share_drawn.discard(key)
                    continue

                if key in self.share_drawn or not self._sees(*other.tile):
                    continue

                if self._supply(attribute) <= self._reserve(attribute, world):
                    continue

                self.share_drawn.add(key)

                if world.rng.random() >= 1 - self.ambition:
                    continue

                ox, oy = other.tile
                path = find_path(world, self.tile, lambda x, y, ox=ox, oy=oy: abs(x - ox) <= 1 and abs(y - oy) <= 1)

                if path is None:
                    continue

                self.goal = Goal.SHARE
                self.target_item = next(good for good in FOODS[attribute] if self.inventory.has(good))
                self.share_with = other.id
                self.path = path

                if not path:
                    self._give(world)

                return True

        return False

    def _give(self, world):
        other = next((h for h in world.humans if h.id == self.share_with), None)
        self.share_with = None

        if other is None or not other.alive:
            return False

        if max(abs(other.tile[0] - self.tile[0]), abs(other.tile[1] - self.tile[1])) > CHILD_REACH:
            return False

        if not self.inventory.remove(self.target_item):
            return False

        other.inventory.add(self.target_item, 1)
        other._consume()
        world.record(Kind.SHARED, giver=self.id, receiver=other.id, item=self.target_item)

        return True
