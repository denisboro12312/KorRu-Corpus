import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from korru import (AlignedQuery, QueryError, CorpusIO, CorpusFormatError,
                   ParallelCorpus, SentencePair, RussianSentence, KoreanSentence)


class TestAlignment(unittest.TestCase):
    def setUp(self):
        self.pair = SentencePair(RussianSentence("Студент прочитал книгу."),
                                 KoreanSentence("학생이 책을 읽었다."), "test")
        self.pair.original_record = {
            "source": self.pair.korean.text, "target": self.pair.russian.text,
            "ru": {"tokens": [
                {"id": "r1", "lemma": "студент", "upos": "NOUN", "feats": {"Case": "Nom"}},
                {"id": "r2", "lemma": "книга", "upos": "NOUN", "feats": {"Case": "Acc"}}]},
            "ko": {"words": [
                {"id": "k1", "morphemes": [{"form": "이", "tag": "JKS"}]},
                {"id": "k2", "morphemes": [{"form": "책", "tag": "NNG"},
                                             {"form": "을", "tag": "JKO"}]}]},
            "alignment": [{"source_word_ids": ["k1"], "target_token_ids": ["r1"]},
                          {"source_word_ids": ["k2"], "target_token_ids": ["r2"]}]}
        self.query = AlignedQuery.parse("RU[книга,NOUN,Acc] <-> KO[을,JKO]")

    def test_match(self):
        self.assertTrue(self.query.matches(self.pair))

    def test_same_sentence_wrong_link(self):
        query = AlignedQuery.parse("RU[студент,NOUN,Nom] <-> KO[을,JKO]")
        self.assertFalse(query.matches(self.pair))

    def test_same_word_wrong_morpheme(self):
        query = AlignedQuery.parse("RU[*,*,*] <-> KO[책,JKO]")
        self.assertFalse(query.matches(self.pair))

    def test_duplicate_link(self):
        links = self.pair.original_record["alignment"]
        links.append(links[1])
        self.assertEqual(ParallelCorpus([self.pair]).search_aligned(self.query), [self.pair])

    def test_missing_annotation(self):
        self.pair.original_record = None
        self.assertFalse(self.query.matches(self.pair))

    def test_changed_text(self):
        self.pair.russian.text = "Другая строка."
        with self.assertRaises(CorpusFormatError):
            self.query.matches(self.pair)

    def test_broken_id(self):
        self.pair.original_record["alignment"][0]["source_word_ids"] = ["missing"]
        with self.assertRaises(CorpusFormatError):
            self.query.matches(self.pair)

    def test_bad_syntax(self):
        with self.assertRaises(QueryError):
            AlignedQuery.parse("RU[книга]")

    def test_bad_json(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "broken.json"
            for value in ('{', '{"metadata":{"language_info":1},"parallel":[]}'):
                with self.subTest(value=value):
                    path.write_text(value, encoding="utf-8")
                    with self.assertRaises(CorpusFormatError):
                        CorpusIO.load_json(path)
