import unittest
from korru import (
    RussianSentence, KoreanSentence, AnalyzerFactory, SentencePair,
    ParallelCorpus, CorpusStatistics,
)


class TestMorphology(unittest.TestCase):
    def test_russian_lemma(self):
        s = RussianSentence("Я люблю Корею.")
        self.assertIn("любить", [t.lemma for t in s.analyze()])

    def test_korean_morpheme(self):
        s = KoreanSentence("저는 한국을 좋아해요.")
        self.assertIn("을", [t.text for t in s.analyze()])

    def test_eojeols(self):
        e = KoreanSentence("저는 한국을 좋아해요.").get_eojeols()
        self.assertEqual(len(e), 3)
        self.assertEqual(e[1].text, "한국을")
        self.assertIn("을", [t.text for t in e[1].morphemes])

    def test_factory(self):
        self.assertIs(AnalyzerFactory.create("ru"), AnalyzerFactory.create("ru"))

    def test_morphological_search(self):
        pair = SentencePair(RussianSentence("Я люблю Корею."),
                            KoreanSentence("저는 한국을 좋아해요."), "test")
        c = ParallelCorpus([pair])
        self.assertEqual(c.search_morphology("ru", lemma="любить"), [pair])
        self.assertEqual(c.search_morphology("ko", text="을", pos="JKO"), [pair])

    def test_frequency(self):
        pair = SentencePair(RussianSentence("кот кот"), KoreanSentence("고양이"), "test")
        s = CorpusStatistics(ParallelCorpus([pair]))
        self.assertEqual(s.frequency("ru", "lemma"), [("кот", 2)])
        self.assertEqual(s.relative_frequency("ru", "lemma"), [("кот", 2, 1000.0)])
