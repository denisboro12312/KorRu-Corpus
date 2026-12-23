import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from korru import (
    RussianSentence, KoreanSentence, SentencePair, ParallelCorpus,
    CorpusIO, CorpusStatistics, CorpusFormatError,
)


class TestCorpus(unittest.TestCase):
    def setUp(self):
        self.pair1 = SentencePair(RussianSentence("Я люблю Корею."),
                                  KoreanSentence("저는 한국을 좋아해요."), "test")
        self.pair2 = SentencePair(RussianSentence("Я учусь."),
                                  KoreanSentence("저는 공부해요."), "test")
        self.corpus = ParallelCorpus([self.pair1, self.pair2])

    def test_pair_count(self):
        self.assertEqual(len(self.corpus), 2)

    def test_search(self):
        self.assertEqual(self.corpus.search("Корею"), [self.pair1])

    def test_empty_search(self):
        self.assertEqual(self.corpus.search("Япония"), [])

    def test_add(self):
        a = ParallelCorpus([self.pair1])
        b = ParallelCorpus([self.pair2])
        self.assertEqual(len(a+b), 2)
        self.assertEqual(len(a), 1)
        self.assertEqual(len(b), 1)

    def test_iadd(self):
        a = ParallelCorpus([self.pair1])
        original = a
        a += ParallelCorpus([self.pair2])
        self.assertIs(a, original)
        self.assertEqual(len(a), 2)

    def test_independent_lists(self):
        self.assertEqual(len(ParallelCorpus()), 0)
        self.assertEqual(len(ParallelCorpus([self.pair1])), 1)

    def test_summary(self):
        self.assertEqual(CorpusStatistics(self.corpus).summary(False)["ru_words"], 5)

    def test_real_dataset(self):
        path = Path(__file__).resolve().parents[1] / "data" / "corpus.json"
        c = CorpusIO.load_json(path)
        self.assertEqual(len(c), 300)
        self.assertEqual(c.pairs[0].external_id, "SYNTH.1.1")
        self.assertIn("alignment", c.pairs[0].original_record)
        self.assertTrue(c.metadata["synthetic"])

    def test_json_roundtrip(self):
        with TemporaryDirectory() as folder:
            f = Path(folder) / "corpus.json"
            original = {"metadata": {"synthetic": True}, "parallel": [
                {"id": "test.1", "source": "안녕", "target": "Привет", "alignment": []}
            ]}
            f.write_text(json.dumps(original, ensure_ascii=False), encoding="utf-8")
            c = CorpusIO.load_json(f)
            out = Path(folder) / "out.json"
            CorpusIO.save_json(c, out)
            self.assertEqual(json.loads(out.read_text())["parallel"], original["parallel"])
            c.pairs[0].korean.text = "안녕하세요"
            with self.assertRaises(CorpusFormatError):
                CorpusIO.save_json(c, out)

    def test_csv_export(self):
        with TemporaryDirectory() as folder:
            f = Path(folder) / "test.csv"
            CorpusIO.save_csv(self.corpus, f)
            self.assertIn("저는", f.read_text(encoding="utf-8-sig"))
            self.assertEqual(len(CorpusIO.to_dataframe(self.corpus)), 2)
