import unittest
from dataclasses import FrozenInstanceError
from korru import (
    Token, TextAnalyzer, RussianSentence, KoreanSentence, SentencePair,
    LanguageMismatchError, RussianTagAdapter, KoreanTagAdapter, cache_analysis,
)


class TestModels(unittest.TestCase):
    def setUp(self):
        self.ru = RussianSentence("Я люблю Корею.")

    def test_language(self):
        self.assertEqual(self.ru.language, "ru")
        self.assertEqual(self.ru.info(), "Я люблю Корею. [RU]")

    def test_contains(self):
        self.assertTrue(self.ru.contains("Корею"))
        self.assertFalse(self.ru.contains("Японию"))

    def test_word_count(self):
        self.assertEqual(self.ru.word_count(), 3)

    def test_slots(self):
        self.assertFalse(hasattr(self.ru, "__dict__"))

    def test_abstract(self):
        with self.assertRaises(TypeError):
            TextAnalyzer()

    def test_immutable_token(self):
        with self.assertRaises(FrozenInstanceError):
            Token("я", 0).text = "ты"

    def test_wrong_analyzer(self):
        class FakeAnalyzer:
            language = "ru"
        with self.assertRaises(LanguageMismatchError):
            KoreanSentence("안녕").analyze(FakeAnalyzer())

    def test_wrong_pair(self):
        with self.assertRaises(LanguageMismatchError):
            SentencePair(KoreanSentence("안녕"), self.ru, "test")

    def test_russian_tag(self):
        token = Token("я", 0, pos="NPRO")
        self.assertEqual(RussianTagAdapter().adapt(token).upos_hint, "PRON")
        self.assertIsNone(token.upos_hint)

    def test_korean_tag(self):
        self.assertEqual(KoreanTagAdapter().adapt(Token("저", 0, pos="NP")).upos_hint, "PRON")

    def test_unknown_tag(self):
        self.assertIsNone(KoreanTagAdapter().adapt(Token("을", 0, pos="JKO")).upos_hint)

    def test_cache(self):
        class FakeAnalyzer:
            def __init__(self):
                self.calls = 0

            @cache_analysis
            def analyze(self, text):
                self.calls += 1
                return [Token(text, 0)]

        a = FakeAnalyzer()
        first = a.analyze("Корея")
        first.clear()
        self.assertEqual(len(a.analyze("Корея")), 1)
        self.assertEqual(a.calls, 1)
        a.analyze("Россия")
        self.assertEqual(a.calls, 2)
