'''
The history of the world, told from its events: every change to how
society is ordered, and the first time each ordinary thing happens.
Ordinary events after the first are left to the counters.
'''

import re
from dataclasses import dataclass, field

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
    Kind.BIRTH
)


@dataclass(frozen=True)
class Line:
    time: float
    text: str

    # Territory each human named in the text belonged to when it was
    # told, as its ruler or a worker; free humans are left out.
    territories: dict = field(default_factory=dict)


NUMBER = re.compile(r'#(\d+)')


def clock(seconds):
    seconds = int(seconds)
    hours, rest = divmod(seconds, 3600)
    minutes, seconds = divmod(rest, 60)

    return f'{hours}:{minutes:02}:{seconds:02}' if hours else f'{minutes}:{seconds:02}'


class History:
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
            text = self.tell(world, event)

            if text:
                text = text[0].upper() + text[1:]
                self.lines.append(Line(event.time, text, self._belonging(world, text)))

        self._read = len(world.events)

    def tell(self, world, event):
        kind, data = event.kind, event.data

        if kind in MILESTONES:
            return self._milestone(world, kind, data)

        if kind is Kind.DEATH:
            if data['human'] in self._rulers:
                self._rulers.discard(data['human'])
                return f'Ruler #{data["human"]} died.'

            return self._first(kind, f'First death: {self.who(world, data["human"])}.')

        if kind is Kind.JOINED:
            if data['bound']:
                return self._first(
                    'bound',
                    f'First debtor put to work: #{data["worker"]}, unable to pay, works for {self.who(world, data["ruler"])}.'
                )

            return self._first(kind, f'First worker: #{data["worker"]} works for {self.who(world, data["ruler"])} in exchange for food.')

        return self._first(kind, FIRSTS.get(kind, lambda *args: None)(self, world, data))

    @staticmethod
    def _belonging(world, text):
        territories = {}

        for number in NUMBER.findall(text):
            id = int(number)
            territory = world.territories.of(id)
            human = next((h for h in world.humans if h.id == id), None)

            if territory is None and human is not None and human.alive and human.employer is not None:
                territory = world.territories.of(human.employer)

            if territory is not None:
                territories[id] = territory.id

        return territories

    def _first(self, key, text):
        if key in self._firsts or text is None:
            return None

        self._firsts.add(key)

        return text

    def _milestone(self, world, kind, data):
        if kind is Kind.CLAIM:
            self._rulers.add(data['ruler'])
            return f'#{data["ruler"]} claimed land for {data["item"].value}.'

        if kind is Kind.CONFLICT:
            return f'#{data["challenger"]} challenged {self.who(world, data["ruler"])}.'

        if kind is Kind.OWNER_CHANGED:
            self._rulers.discard(data['before'])
            self._rulers.add(data['after'])
            return f'#{data["after"]} took the land of ruler #{data["before"]}.'

        if kind is Kind.INHERITANCE:
            self._rulers.discard(data['ruler'])
            self._rulers.add(data['heir'])
            return f'#{data["heir"]} inherited the land of ruler #{data["ruler"]}.'

        if kind is Kind.UNIFIED:
            return f'Ruler #{data["ruler"]} joined its lands into one.'

        if kind is Kind.BREAD_MONOPOLY:
            # Those who claimed the wheat are the ones who try to keep it.
            claimed = sorted(t.owner for t in world.territories if Item.WHEAT in t.claimed)
            names = ' and '.join(f'#{id}' for id in claimed)

            if len(claimed) == 1:
                holders = f'ruler {names}, who claimed the wheat, now trades'
            else:
                holders = f'rulers {names}, who claimed the wheat, now trade'

            return f'{self.who(world, data["ruler"])} planted its own wheat: {holders} only bread.'

        if kind is Kind.INSTITUTION:
            founders = [f'#{id}' for id in data['founders']]
            names = ' and '.join([', '.join(founders[:-1]), founders[-1]] if len(founders) > 1 else founders)
            return f'Ruler{"s" if len(founders) > 1 else ""} {names} founded the economic institution, to set prices by scarcity once it is built.'

        if kind is Kind.INSTITUTION_BUILT:
            founders = [f'#{id}' for id in data['founders']]
            names = ' and '.join([', '.join(founders[:-1]), founders[-1]] if len(founders) > 1 else founders)
            return f'The institution of ruler{"s" if len(founders) > 1 else ""} {names} was built: prices now come from scarcity.'

        if kind is Kind.FINANCIAL:
            return 'The economic institution took over credit.'

        if kind is Kind.DEFAULT:
            return f'#{data["debtor"]} defaulted on its debt to the store of {self._owner(world, data["territory"])}.'

        if kind is Kind.WORKER_BOUGHT:
            return f'{self.who(world, data["by"])} bought #{data["worker"]} from #{data["owner"]}.'

        if kind is Kind.PREGNANCY:
            return f'#{data["mother"]} is pregnant by #{data["father"]}.'

        if kind is Kind.BIRTH:
            father = f' and #{data["father"]}' if data['father'] is not None else ''
            weaker = ', weaker for being of kin' if data.get('weaker') else ''
            return f'#{data["child"]} was born to #{data["mother"]}{father}{weaker}.'

        if kind is Kind.BUILT:
            return f'{self.who(world, data["ruler"])} built its store.'

        if kind is Kind.WORKER_TAKEN:
            return f'{self.who(world, data["by"])} took #{data["worker"]} from #{data["owner"]} by force.'

    def who(self, world, id):
        '''
        A human by role and number.
        '''
        territory = world.territories.of(id)

        if territory is not None:
            self._rulers.add(id)
            return f'ruler #{id}'

        human = next((h for h in world.humans if h.id == id), None)

        if human is not None and human.employer is not None:
            return f'#{id}, worker of #{human.employer}'

        return f'#{id}'

    def _owner(self, world, territory_id):
        territory = world.territories.get(territory_id)

        return self.who(world, territory.owner) if territory else 'a closed territory'


FIRSTS = {
    Kind.TRADE: lambda history, world, data: f'First trade, for {data["item"].value}.',
    Kind.CREDIT_SALE: lambda history, world, data: f'First sale on credit, to #{data["human"]}.',
    Kind.COLLECTION: lambda history, world, data: f'First debt collected by force, from #{data["debtor"]}.',
    Kind.RULE_BROKEN: lambda history, world, data: f'First rule broken, by #{data["human"]} ({data["rule"]}).',
    Kind.CAUGHT: lambda history, world, data: f'First worker caught: #{data["human"]}, by {history.who(world, data["ruler"])}.',
    Kind.SECRET_TRADE: lambda history, world, data: f'First secret trade, for {data["item"].value}.',
    Kind.SECRET_BUY: lambda history, world, data: f'First secret purchase at a store, by #{data["human"]}.',
    Kind.THEFT: lambda history, world, data: f'First theft: #{data["human"]} took {data["item"].value}.',
    Kind.THIEF_CAUGHT: lambda history, world, data: f'First thief caught: #{data["human"]}.',
    Kind.ARMS_BOUGHT: lambda history, world, data: f'A ruler bought arms for the first time: {history.who(world, data["ruler"])}.',
    Kind.GUARD_ARMED: lambda history, world, data: f'First armed guard: #{data["guard"]}, for {history.who(world, data["ruler"])}.',
}
