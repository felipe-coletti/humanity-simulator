'''
The default mindset: how humans think on any day. It answers every
question; other mindsets answer only what they change (see
simulation.mindsets).
'''


class Default:
    '''
    The mindset of every day, which answers every question.
    '''

    name = 'default'

    # Power and force.

    def weighs_betrayal(self, world, human):
        '''
        Whether a worker or guard weighs turning on its ruler, breaking
        its rules, stealing or smuggling.
        '''
        return True

    def weighs_force(self, world, human):
        '''
        Whether a human weighs force: challenging for land, taking a
        worker or collecting a debt.
        '''
        return True

    def keeps_bread_monopoly(self, world, human=None):
        '''
        Whether the rulers start the bread monopoly and keep it.
        '''
        return True

    def leaves_surplus(self, world, human):
        '''
        Whether, at the store it serves, it leaves there whatever it
        carries beyond its reserve and what it pays with: a ruler does,
        a worker does not.
        '''
        return world.territories.of(human.id) is not None

    # Family.

    def weighs_mate(self, world, human, other):
        '''
        Whether a human is drawn for conception with another at all.
        '''
        return True

    def cares_for_children(self, world, human):
        '''
        Whether it walks at the pace of the children it raises, counts
        them in its trip check and lets them eat first.
        '''
        return False

    def gives_to(self, world, human, other):
        '''
        Whether it gives food or water it can spare to another in need.
        '''
        return False

    # Planting.

    def graves_first(self, world, human):
        '''
        Whether it turns to graves before anything else it knows: to
        plant on them, where wheat grows faster, and to take what the
        dead left in them. If not, it turns to them only when it knows
        no other way.
        '''
        return True

    def uses_flowers(self, world, human):
        '''
        Whether it makes fertilizer from flowers and plants with it.
        '''
        return True

    def eats_past_full(self, world, human):
        '''
        Whether, carrying more food or water than its reserve, it eats
        or drinks it until full, what goes past 100 lost.
        '''
        return True
