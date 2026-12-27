'''
The default mindset: how humans think on any day. It answers every
question; other mindsets answer only what they change (see
simulation.mindsets).
'''


class Default:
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
        Whether it plants on graves, where wheat grows faster, before any
        other tile; if not, it plants on a grave only when it knows no
        other tile to plant.
        '''
        return True

    def uses_flowers(self, world, human):
        '''
        Whether it makes fertilizer from flowers and plants with it.
        '''
        return True
