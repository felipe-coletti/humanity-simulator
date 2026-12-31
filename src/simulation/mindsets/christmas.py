'''
Christmas: on 25 December, by the player's computer's date, the world
takes this mindset for the day, and snow falls instead of rain. It
answers only what changes; the rest is answered by the default.
'''

import datetime


# Month and day.
DAY = (12, 25)


def is_christmas(date=None):
    '''
    Whether the date, today by default, is Christmas.
    '''
    date = date or datetime.date.today()

    return (date.month, date.day) == DAY


class Christmas:
    '''
    The mindset of 25 December: only what changes on the day.
    '''

    name = 'christmas'

    def weighs_betrayal(self, world, human):
        '''
        Nobody so much as weighs it.
        '''
        return False

    def weighs_force(self, world, human):
        '''
        No challenges, no workers taken by force (they are paid for), no debts collected by force.
        '''
        return False

    def keeps_bread_monopoly(self, world, human=None):
        '''
        Not started, and one already begun holds off for the day.
        '''
        return False

    def leaves_surplus(self, world, human):
        '''
        Workers too.
        '''
        return True

    def weighs_mate(self, world, human, other):
        '''
        Each keeps to its living lover, and close kin have no child.
        '''
        from simulation.agents.family import close_kin, first_lover

        if close_kin(world, human, other):
            return False

        lover = first_lover(world, human)

        return lover is None or lover is other

    def cares_for_children(self, world, human):
        '''
        Everyone cares for the children it raises.
        '''
        return True

    def gives_to(self, world, human, other):
        '''
        Anyone to anyone.
        '''
        return True

    def graves_first(self, world, human):
        '''
        Graves are left alone while there is another way.
        '''
        return False

    def uses_flowers(self, world, human):
        '''
        Wheat can always be planted without them.
        '''
        return False

    def eats_past_full(self, world, human):
        '''
        Only what fits: nothing is wasted.
        '''
        return False


CHRISTMAS = Christmas()
