import unittest
from types import SimpleNamespace
from korru import RussianAnalyzer, RussianTokenizer, QueryError, AlignedQuery


class CountingDictionary:
    """Упрощённый словарь позволяет увидеть все обращения к нему."""
    def __init__(self):
        self.calls = []

    def parse(self, word):
        self.calls.append(word)
        return [SimpleNamespace(normal_form=word.lower(), tag=SimpleNamespace(POS="NOUN"))]


class TestComponents(unittest.TestCase):
    def setUp(self):
        self.dictionary = CountingDictionary()
        self.analyzer = RussianAnalyzer(morph=self.dictionary)

    def test_positions(self):
        tokens = self.analyzer.analyze("кот кот")
        self.assertEqual(self.dictionary.calls, ["кот"])
        self.assertEqual([(t.position, t.start, t.end) for t in tokens], [(0, 0, 3), (1, 4, 7)])

    def test_different_sentences(self):
        self.analyzer.analyze("кот")
        self.analyzer.analyze("дом кот")
        self.assertEqual(self.dictionary.calls, ["кот", "дом"])

    def test_separate_instances(self):
        self.analyzer.analyze("кот")
        other = CountingDictionary()
        RussianAnalyzer(morph=other).analyze("кот")
        self.assertEqual(other.calls, ["кот"])

    def test_tokenizer(self):
        self.assertEqual(list(RussianTokenizer().tokenize("кто-то!")),
                         [("кто-то", 0, 6), ("!", 6, 7)])

    def test_supplied_tokenizer(self):
        class WholeLine:
            def tokenize(self, text):
                yield text, 0, len(text)
        analyzer = RussianAnalyzer(morph=self.dictionary, tokenizer=WholeLine())
        self.assertEqual(analyzer.analyze("два слова")[0].text, "два слова")

    def test_query_location(self):
        with self.assertRaises(QueryError) as caught:
            AlignedQuery.parse("RU[книга]")
        self.assertEqual((caught.exception.line, caught.exception.column), (1, 9))
