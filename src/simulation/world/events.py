'''
What happens in the world, in order: each event has the time, its kind
and the ids of who and what took part. The HUD counts them, tests and
measurements read them, and a history of the world can be told from
them.
'''

from collections import Counter
from dataclasses import dataclass, field
from enum import Enum


class Kind(Enum):
    '''
    Kinds of event the world records.
    '''

    # Economy.
    TRADE = 'trade'
    CREDIT_SALE = 'credit sale'
    COLLECTION = 'collection'
    DEFAULT = 'default'
    ARMS_BOUGHT = 'arms bought'

    # Disobedience.
    RULE_BROKEN = 'rule broken'
    CAUGHT = 'caught'
    SECRET_TRADE = 'secret trade'
    SECRET_BUY = 'secret buy'
    THEFT = 'theft'
    THIEF_CAUGHT = 'thief caught'

    # Power.
    CLAIM = 'claim'
    CONFLICT = 'conflict'
    OWNER_CHANGED = 'owner changed'
    GUARD_ARMED = 'guard armed'
    WORKER_BOUGHT = 'worker bought'
    WORKER_TAKEN = 'worker taken'
    JOINED = 'joined'
    SHARED = 'shared'

    # Life.
    PREGNANCY = 'pregnancy'
    BIRTH = 'birth'
    DEATH = 'death'
    INHERITANCE = 'inheritance'
    UNIFIED = 'unified'

    # Buildings.
    BUILT = 'built'

    # Institutions and the bread monopoly.
    INSTITUTION = 'institution'
    FINANCIAL = 'financial institution'
    INSTITUTION_BUILT = 'institution built'
    BREAD_MONOPOLY = 'bread monopoly'


@dataclass(frozen=True)
class Event:
    '''
    Something that happened, when, and to whom.
    '''

    time: float
    kind: Kind
    data: dict = field(default_factory=dict)


class Events:
    '''
    The world's events, oldest first, and how many of each kind.
    '''

    def __init__(self):
        self._events = []
        self._counts = Counter()

    def record(self, time, kind, **data):
        '''
        Records an event and returns it.
        '''
        event = Event(time, kind, data)
        self._events.append(event)
        self._counts[kind] += 1

        return event

    def count(self, kind):
        '''
        How many events of the kind happened.
        '''
        return self._counts[kind]

    def of(self, kind):
        '''
        The events of the kind, oldest first.
        '''
        return [event for event in self._events if event.kind is kind]

    def since(self, index):
        '''
        The events recorded from the index on, to follow the log.
        '''
        return self._events[index:]

    def __iter__(self):
        return iter(self._events)

    def __len__(self):
        return len(self._events)
