'''
The history of the world, told from its events: every change to how
society is ordered, and the first time each ordinary thing happens.
Ordinary events after the first are left to the counters.
'''

import re
from dataclasses import dataclass, field

from i18n import Phrase, joined, render, she
from simulation.humanity.economy.items import Item
from simulation.world.events import Kind


# Told every time.
MILESTONES = (
    Kind.CLAIM,
    Kind.CONFLICT,
    Kind.OWNER_CHANGED,
    Kind.INHERITANCE,
    Kind.UNIFIED,
    Kind.BREAD_MONOPOLY,
    Kind.INSTITUTION,
    Kind.FINANCIAL,
    Kind.INSTITUTION_BUILT,
    Kind.DEFAULT,
    Kind.WORKER_BOUGHT,
    Kind.WORKER_TAKEN,
    Kind.BUILT,
    Kind.PREGNANCY,
    Kind.BIRTH,
)


@dataclass(frozen=True)
class Line:
    '''
    A line of the history: when, and what happened.
    '''

    time: float

    # The text as a phrase, shown in the current language.
    phrase: object

    # Territory each human named in the text belonged to when it was
    # told, as its ruler or a worker; free humans are left out.
    territories: dict = field(default_factory=dict)

    @property
    def text(self):
        '''
        The line in the current language.
        '''
        text = render(self.phrase)

        return text[0].upper() + text[1:]


# A human as the history shows it: a number or a display name.
LABEL = re.compile(r'[#\w-]+')


def clock(seconds):
    '''
    Seconds of the world as the history shows them.
    '''
    seconds = int(seconds)
    hours, rest = divmod(seconds, 3600)
    minutes, seconds = divmod(rest, 60)

    return f'{hours}:{minutes:02}:{seconds:02}' if hours else f'{minutes}:{seconds:02}'


def feminine(world, id):
    '''
    Whether a text about the human takes its feminine form.
    '''
    return she(next((h for h in world.humans if h.id == id), None))


class History:
    '''
    The story of a world, told from its events.
    '''

    def __init__(self):
        # Oldest first.
        self.lines = []
        self._read = 0
        self._firsts = set()

        # Humans told as rulers: a dead ruler may no longer have its land
        # when its death is told.
        self._rulers = set()

    def follow(self, world):
        '''
        Tells the events recorded since the last call.
        '''
        for event in world.events.since(self._read):
            phrase = self.tell(world, event)

            if phrase:
                self.lines.append(Line(event.time, phrase, self._belonging(world, render(phrase, 'en'))))

        self._read = len(world.events)

    def tell(self, world, event):
        '''
        Tells an event, if it is worth telling.
        '''
        kind, data = event.kind, event.data

        if kind in MILESTONES:
            return self._milestone(world, kind, data)

        if kind is Kind.DEATH:
            if data['human'] in self._rulers:
                self._rulers.discard(data['human'])
                return Phrase(
                    'Ruler {id} died.', feminine=feminine(world, data['human']), id=world.label(data['human'])
                )

            return self._first(kind, Phrase('First death: {who}.', who=self.who(world, data['human'])))

        if kind is Kind.JOINED:
            if data['bound']:
                return self._first(
                    'bound',
                    Phrase(
                        'First debtor put to work: {worker}, unable to pay, works for {who}.',
                        feminine=feminine(world, data['worker']),
                        worker=world.label(data['worker']),
                        who=self.who(world, data['ruler']),
                    ),
                )

            return self._first(
                kind,
                Phrase(
                    'First worker: {worker} works for {who} in exchange for food.',
                    feminine=feminine(world, data['worker']),
                    worker=world.label(data['worker']),
                    who=self.who(world, data['ruler']),
                ),
            )

        return self._first(kind, FIRSTS.get(kind, lambda *args: None)(self, world, data))

    @staticmethod
    def _belonging(world, text):
        territories = {}
        humans = {world.label(human.id): human for human in world.humans}

        for label in LABEL.findall(text):
            human = humans.get(label)

            if human is None:
                continue

            territory = world.territories.of(human.id)

            if territory is None and human.alive and human.employer is not None:
                territory = world.territories.of(human.employer)

            if territory is not None:
                territories[label] = territory.id

        return territories

    def _first(self, key, text):
        if key in self._firsts or text is None:
            return None

        self._firsts.add(key)

        return text

    def _milestone(self, world, kind, data):
        if kind is Kind.CLAIM:
            self._rulers.add(data['ruler'])
            return Phrase('{ruler} claimed land for {item}.', ruler=world.label(data['ruler']), item=data['item'].value)

        if kind is Kind.CONFLICT:
            return Phrase(
                '{challenger} challenged {who}.',
                challenger=world.label(data['challenger']),
                who=self.who(world, data['ruler']),
            )

        if kind is Kind.OWNER_CHANGED:
            self._rulers.discard(data['before'])
            self._rulers.add(data['after'])
            return Phrase(
                '{after} took the land of ruler {before}.',
                feminine=feminine(world, data['before']),
                after=world.label(data['after']),
                before=world.label(data['before']),
            )

        if kind is Kind.INHERITANCE:
            self._rulers.discard(data['ruler'])
            self._rulers.add(data['heir'])
            return Phrase(
                '{heir} inherited the land of ruler {ruler}.',
                feminine=feminine(world, data['ruler']),
                heir=world.label(data['heir']),
                ruler=world.label(data['ruler']),
            )

        if kind is Kind.UNIFIED:
            return Phrase(
                'Ruler {ruler} joined its lands into one.',
                feminine=feminine(world, data['ruler']),
                ruler=world.label(data['ruler']),
            )

        if kind is Kind.BREAD_MONOPOLY:
            # Those who claimed the wheat are the ones who try to keep it.
            claimed = sorted(t.owner for t in world.territories if Item.WHEAT in t.items)

            if len(claimed) == 1:
                text = '{who} planted its own wheat: ruler {names}, who claimed the wheat, now trades only bread.'
            else:
                text = '{who} planted its own wheat: rulers {names}, who claimed the wheat, now trade only bread.'

            return Phrase(
                text,
                feminine=all(feminine(world, id) for id in claimed),
                who=self.who(world, data['ruler']),
                names=joined([world.label(id) for id in claimed]),
            )

        if kind is Kind.INSTITUTION:
            founders = [world.label(id) for id in data['founders']]

            if len(founders) > 1:
                return Phrase(
                    'Rulers {names} founded the economic institution, to set prices by scarcity once it is built.',
                    feminine=all(feminine(world, id) for id in data['founders']),
                    names=joined(founders),
                )

            return Phrase(
                'Ruler {names} founded the economic institution, to set prices by scarcity once it is built.',
                feminine=feminine(world, data['founders'][0]),
                names=founders[0],
            )

        if kind is Kind.INSTITUTION_BUILT:
            founders = [world.label(id) for id in data['founders']]

            if len(founders) > 1:
                return Phrase(
                    'The institution of rulers {names} was built: prices now come from scarcity.',
                    feminine=all(feminine(world, id) for id in data['founders']),
                    names=joined(founders),
                )

            return Phrase(
                'The institution of ruler {names} was built: prices now come from scarcity.',
                feminine=feminine(world, data['founders'][0]),
                names=founders[0],
            )

        if kind is Kind.FINANCIAL:
            return Phrase('The economic institution took over credit.')

        if kind is Kind.DEFAULT:
            return Phrase(
                '{debtor} defaulted on its debt to the store of {owner}.',
                debtor=world.label(data['debtor']),
                owner=self._owner(world, data['territory']),
            )

        if kind is Kind.WORKER_BOUGHT:
            return Phrase(
                '{who} bought {worker} from {owner}.',
                who=self.who(world, data['by']),
                worker=world.label(data['worker']),
                owner=world.label(data['owner']),
            )

        if kind is Kind.PREGNANCY:
            return Phrase(
                '{mother} is pregnant by {father}.',
                mother=world.label(data['mother']),
                father=world.label(data['father']),
            )

        if kind is Kind.BIRTH:
            parents = dict(
                child=world.label(data['child']), mother=world.label(data['mother']), father=world.label(data['father'])
            )

            if data['father'] is None:
                return Phrase('{child} was born to {mother}.', **parents)

            if data.get('weaker'):
                return Phrase(
                    '{child} was born to {mother} and {father}, weaker for being of kin.',
                    feminine=feminine(world, data['child']),
                    **parents,
                )

            return Phrase('{child} was born to {mother} and {father}.', **parents)

        if kind is Kind.BUILT:
            return Phrase('{who} built its store.', who=self.who(world, data['ruler']))

        if kind is Kind.WORKER_TAKEN:
            return Phrase(
                '{who} took {worker} from {owner} by force.',
                who=self.who(world, data['by']),
                worker=world.label(data['worker']),
                owner=world.label(data['owner']),
            )

    def who(self, world, id):
        '''
        A human by role and number.
        '''
        territory = world.territories.of(id)

        if territory is not None:
            self._rulers.add(id)
            return Phrase('ruler {id}', feminine=feminine(world, id), id=world.label(id))

        human = next((h for h in world.humans if h.id == id), None)

        if human is not None and human.employer is not None:
            return Phrase(
                '{id}, worker of {employer}',
                feminine=feminine(world, id),
                id=world.label(id),
                employer=world.label(human.employer),
            )

        return world.label(id)

    def _owner(self, world, territory_id):
        territory = world.territories.get(territory_id)

        return self.who(world, territory.owner) if territory else Phrase('a closed territory')


FIRSTS = {
    Kind.TRADE: lambda history, world, data: Phrase('First trade, for {item}.', item=data['item'].value),
    Kind.CREDIT_SALE: lambda history, world, data: Phrase(
        'First sale on credit, to {human}.', human=world.label(data['human'])
    ),
    Kind.COLLECTION: lambda history, world, data: Phrase(
        'First debt collected by force, from {debtor}.', debtor=world.label(data['debtor'])
    ),
    Kind.RULE_BROKEN: lambda history, world, data: Phrase(
        'First rule broken, by {human} ({rule}).', human=world.label(data['human']), rule=data['rule']
    ),
    Kind.CAUGHT: lambda history, world, data: Phrase(
        'First worker caught: {human}, by {who}.',
        feminine=feminine(world, data['human']),
        human=world.label(data['human']),
        who=history.who(world, data['ruler']),
    ),
    Kind.SECRET_TRADE: lambda history, world, data: Phrase('First secret trade, for {item}.', item=data['item'].value),
    Kind.SHARED: lambda history, world, data: Phrase(
        'First help: {giver} gave {item} to {receiver}.',
        giver=world.label(data['giver']),
        item=data['item'].value,
        receiver=world.label(data['receiver']),
    ),
    Kind.SECRET_BUY: lambda history, world, data: Phrase(
        'First secret purchase at a store, by {human}.', human=world.label(data['human'])
    ),
    Kind.THEFT: lambda history, world, data: Phrase(
        'First theft: {human} took {item}.', human=world.label(data['human']), item=data['item'].value
    ),
    Kind.THIEF_CAUGHT: lambda history, world, data: Phrase(
        'First thief caught: {human}.', feminine=feminine(world, data['human']), human=world.label(data['human'])
    ),
    Kind.ARMS_BOUGHT: lambda history, world, data: Phrase(
        'A ruler bought arms for the first time: {who}.',
        feminine=feminine(world, data['ruler']),
        who=history.who(world, data['ruler']),
    ),
    Kind.GUARD_ARMED: lambda history, world, data: Phrase(
        'First armed guard: {guard}, for {who}.',
        feminine=feminine(world, data['guard']),
        guard=world.label(data['guard']),
        who=history.who(world, data['ruler']),
    ),
}
