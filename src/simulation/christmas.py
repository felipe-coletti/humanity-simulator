'''
Christmas: on 25 December, by the player's computer's date, the world
runs by gentler rules for the day, and snow falls instead of rain.

Every rule of the day is here, on or off; the code elsewhere asks
holds(world, rule). Change a rule here to change the day. A rule that
bars a choice keeps it from being weighed at all: no chance is drawn
for it, as if nobody thought of it.
'''

import datetime

# Month and day.
DAY = (12, 25)

RULES = {
    # Nobody turns on its ruler, breaks its rules or so much as weighs
    # it: no defiance, theft, smuggling or revolt.
    'no betrayal': True,
    # Nobody attacks: no challenges for land, no workers taken by force,
    # no debts collected by force.
    'no attacks': True,
    # Every human counts the children it raises: it walks at their
    # pace, checks that what it carries lasts them too, and lets them
    # eat and drink first.
    'everyone cares for children': True,
    # An adult who sees whoever raised it, or kin, short of food or
    # water it carries beyond its reserve may go and give them a unit.
    'kin share': True,
    # Each keeps to one lover: whoever has a child by someone has no
    # child by anyone else while that one lives (see family.first_lover).
    'one lover': True,
    # No child between close kin: one descended from the other at any
    # depth, siblings or half siblings, aunt or uncle and niece or
    # nephew, or whoever raised a child and that child (see
    # family.close_kin).
    'no incest': True,
    # No bread monopoly: the rulers do not start one, and one already
    # begun holds off for the day, so stores sell wheat and nobody bakes
    # for them (see bread_monopoly).
    'no bread monopoly': True,
}


def is_christmas(date=None):
    date = date or datetime.date.today()

    return (date.month, date.day) == DAY


def bread_monopoly(world):
    '''
    Whether the bread monopoly holds now: once begun it holds for good,
    but on Christmas.
    '''
    return world.bread_monopoly is not None and not holds(world, 'no bread monopoly')


def holds(world, rule):
    '''
    Whether the rule of the day holds in the world now.
    '''
    return getattr(world, 'christmas', False) and RULES[rule]
