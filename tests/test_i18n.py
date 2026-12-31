import ast
import json
import string
import unittest
from pathlib import Path

import i18n
from i18n import CONSTANTS, FEMININE, WORDS, Phrase, joined, render


SOURCE = Path(i18n.__file__).resolve().parent


def texts_in_source():
    '''
    The English texts the code hands to the translator: the first
    argument of tr, _, P and Item, and the texts chosen for a blank
    phrase.
    '''
    found = set()

    def literal(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            found.add(node.value)
        elif isinstance(node, ast.IfExp):
            literal(node.body)
            literal(node.orelse)

    for path in SOURCE.rglob('*.py'):
        for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
            if isinstance(node, ast.Call) and node.args:
                name = getattr(node.func, 'id', None) or getattr(node.func, 'attr', None)

                if name in ('tr', '_', 'P', 'Item', 'Phrase'):
                    literal(node.args[0])

            if isinstance(node, ast.Assign) and any(getattr(t, 'id', None) == 'text' for t in node.targets):
                literal(node.value)

    return {text for text in found if text.strip()} | set(WORDS) | set(CONSTANTS)


def blanks(text):
    return sorted(name for _, name, _, _ in string.Formatter().parse(text) if name)


class CatalogTest(unittest.TestCase):
    def test_every_catalog_translates_every_text_and_keeps_its_blanks(self):
        texts = texts_in_source()

        for language in ('pt', 'es'):
            catalog = json.loads((SOURCE / 'locales' / f'{language}.json').read_text(encoding='utf-8'))

            with self.subTest(language=language):
                self.assertEqual(sorted(texts - set(catalog)), [])
                self.assertEqual(sorted(set(catalog) - texts - {text + FEMININE for text in texts}), [])

                for key, translated in catalog.items():
                    english = key.removesuffix(FEMININE)
                    self.assertEqual(blanks(english), blanks(translated), key)


class WordsTest(unittest.TestCase):
    def test_every_broken_rule_is_a_word(self):
        rules = set()

        for path in SOURCE.rglob('*.py'):
            for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
                if isinstance(node, ast.keyword) and node.arg == 'rule' and isinstance(node.value, ast.Constant):
                    rules.add(node.value.value)

        self.assertTrue(rules)
        self.assertEqual(sorted(rules - set(WORDS)), [])


class RenderTest(unittest.TestCase):
    def test_a_phrase_is_shown_in_the_language_asked(self):
        phrase = Phrase('{ruler} claimed land for {item}.', ruler='#3', item='wheat')

        self.assertEqual(render(phrase, 'en'), '#3 claimed land for wheat.')
        self.assertEqual(render(phrase, 'pt'), '#3 tomou posse de terra por trigo.')
        self.assertEqual(render(phrase, 'es'), '#3 reclamó tierra por trigo.')

    def test_an_article_joins_its_preposition(self):
        phrase = Phrase('{challenger} challenged {who}.', challenger='#5', who=Phrase('ruler {id}', id='#3'))

        self.assertEqual(render(phrase, 'es'), '#5 desafió al gobernante #3.')

        debt = Phrase(
            '{debtor} defaulted on its debt to the store of {owner}.', debtor='#4', owner=Phrase('ruler {id}', id='#3')
        )

        self.assertEqual(render(debt, 'pt'), '#4 deu calote na dívida com o armazém do governante #3.')

    def test_a_text_about_a_woman_takes_its_feminine_form(self):
        ruler = Phrase('ruler {id}', feminine=True, id='#1')
        built = Phrase('{debtor} defaulted on its debt to the store of {owner}.', debtor='#4', owner=ruler)

        self.assertEqual(render(built, 'pt'), '#4 deu calote na dívida com o armazém da governante #1.')
        self.assertEqual(
            render(Phrase('{challenger} challenged {who}.', challenger='#5', who=ruler), 'es'),
            '#5 desafió a la gobernante #1.',
        )
        self.assertEqual(render(ruler, 'en'), 'ruler #1')

    def test_names_are_listed(self):
        self.assertEqual(render(joined(['#1', '#2', '#3']), 'pt'), '#1, #2 e #3')
        self.assertEqual(render(joined(['#1']), 'es'), '#1')

    def test_an_unknown_language_stays_in_english(self):
        self.assertEqual(render('Settings', 'xx'), 'Settings')


if __name__ == '__main__':
    unittest.main()
