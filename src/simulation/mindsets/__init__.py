'''
Mindsets: how humans weigh their choices. Before weighing a choice the
code asks a question here, by name, with decide(); a choice ruled out
is never weighed, so no chance is drawn for it.

Each mindset answers only the questions it changes. The answer comes
from the first that has one, in this order: the human's own mindset,
the mindset of the day (the world's), and the default, which answers
every question.
'''

from simulation.mindsets.default import Default


DEFAULT = Default()


def sources(world, human=None):
    '''
    The mindsets asked, in order.
    '''
    own = getattr(human, 'mindset', None) if human is not None else None
    day = getattr(world, 'mindset', None)

    return [mindset for mindset in (own, day, DEFAULT) if mindset is not None]


def decide(world, human, question, *args):
    '''
    The answer to the question for the human (None for a question about
    the whole world), from the first mindset that answers it.
    '''
    for mindset in sources(world, human):
        answer = getattr(mindset, question, None)

        if answer is not None:
            return answer(world, human, *args)

    raise AttributeError(f'no mindset answers {question!r}')


def bread_monopoly(world):
    '''
    Whether the bread monopoly holds now: once begun it holds for good,
    while the mindset of the day keeps it.
    '''
    return world.bread_monopoly is not None and decide(world, None, 'keeps_bread_monopoly')
