'''
The game's languages. A text is written in English, with its blanks as
{names}; each other language has a catalog in locales/, from the English
text to its translation, and a text a catalog lacks stays in English.

A text about a woman can have a feminine form of its own, kept in the
catalog under the English text followed by |female: "the ruler" is one
text in English and two in Portuguese. A phrase says whether it is about
a woman with feminine=True.

A Phrase keeps a text and what fills its blanks, and is translated when
shown, so the history told in one language reads in another once the
language changes. A blank filled with a word the catalog knows, such as
an item's name, is translated too.
'''

import json

from resources import ROOT


LOCALES = ROOT / 'src' / 'locales'

# Added to a text's key for its feminine form.
FEMININE = '|female'

_catalogs = {}
_language = 'en'

# A blank can bring an article next to a preposition, as in "de" and "o
# governante": joined as the language joins them.
CONTRACTIONS = {
    'pt': (
        (' de o ', ' do '),
        (' por o ', ' pelo '),
        (' em o ', ' no '),
        (' a o ', ' ao '),
        (' de a ', ' da '),
        (' por a ', ' pela '),
        (' em a ', ' na '),
        (' a a ', ' à '),
    ),
    'es': ((' de el ', ' del '), (' a el ', ' al ')),
}


def _catalog(language):
    if language not in _catalogs:
        path = LOCALES / f'{language}.json'
        _catalogs[language] = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}

    return _catalogs[language]


def set_language(language):
    '''
    Shows the texts in that language from now on.
    '''
    global _language
    _language = language


def language():
    '''
    The code of the language the texts are shown in.
    '''
    return _language


class Phrase:
    '''
    A text and what fills its blanks, translated when shown.
    '''

    def __init__(self, template, feminine=False, **params):
        self.template = template
        self.feminine = feminine
        self.params = params

    def __str__(self):
        return render(self)

    def __eq__(self, other):
        return isinstance(other, Phrase) and (self.template, self.feminine, self.params) == (
            other.template,
            other.feminine,
            other.params,
        )

    def __repr__(self):
        return f'Phrase({self.template!r}, {self.params!r})'


def render(value, language=None):
    '''
    A phrase, or a word, in the language (the current one by default).
    '''
    language = language or _language
    catalog = _catalog(language) if language != 'en' else {}

    if isinstance(value, Phrase):
        params = {name: render(param, language) for name, param in value.params.items()}

        template = catalog.get(value.template, value.template)

        if value.feminine:
            template = catalog.get(value.template + FEMININE, template)

        text = template.format(**params)

        for apart, joined_ in CONTRACTIONS.get(language, ()):
            text = text.replace(apart, joined_)

        return text

    if isinstance(value, str):
        return catalog.get(value, value)

    if isinstance(value, Word):
        return catalog.get(value.word + FEMININE if value.feminine else value.word, catalog.get(value.word, value.word))

    return str(value)


def _(template, feminine=False, **params):
    '''
    A text, translated and filled in now.
    '''
    return render(Phrase(template, feminine, **params))


class Word:
    '''
    A word about someone, as "dead": feminine for a woman.
    '''

    def __init__(self, word, feminine=False):
        self.word = word
        self.feminine = feminine


def she(human):
    '''
    Whether texts about the human take their feminine form.
    '''
    return human is not None and getattr(human.sex, 'value', None) == 'female'


def joined(names):
    '''
    Names joined as "a, b and c", each still a phrase.
    '''
    names = list(names)

    if len(names) == 1:
        return names[0]

    rest = names[0]

    for name in names[1:-1]:
        rest = Phrase('{a}, {b}', a=rest, b=name)

    return Phrase('{rest} and {last}', rest=rest, last=names[-1])


# Words the simulation names that reach the screen alone or in a blank:
# items, resources, terrain, sexes, goals, broken rules and editor tools.
WORDS = (
    'stone',
    'wood',
    'wheat',
    'water',
    'bread',
    'spear',
    'flower',
    'fertilizer',
    'tree',
    'grass',
    'dirt',
    'female',
    'male',
    'rest',
    'wander',
    'gather',
    'craft',
    'claim',
    'trade',
    'home',
    'join',
    'plant',
    'seeds',
    'secret',
    'escort',
    'collect',
    'smuggle',
    'arm',
    'challenge',
    'raise',
    'wait',
    'secret buy',
    'secret trade',
    'hidden',
    'gathered',
    'green wheat',
    'ripe wheat',
    'human',
    'eraser',
)

# Texts kept in constants.
CONSTANTS = (
    'Paused',
    'WASD move · Shift fast · wheel/+- zoom · click focus · Space pause · I info · H history · R rain · '
    'Tab decoration · Esc menu',
    'History (H to close, wheel to scroll)',
    'Info (I to close)',
)
