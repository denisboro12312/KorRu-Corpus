from collections import Counter


class CorpusStatistics:
    def __init__(self, corpus):
        self.corpus = corpus

    def get_sentences(self, language):
        if language not in ("ru", "ko"):
            raise ValueError("Неподдерживаемый язык")
        return [p.russian if language == "ru" else p.korean for p in self.corpus]

    def get_tokens(self, language):
        return [t for s in self.get_sentences(language) for t in s.analyze()]

    def frequency(self, language, field="text", limit=10):
        if field not in ("text", "lemma", "pos", "upos_hint"):
            raise ValueError("Неизвестный атрибут")
        counter = Counter()
        for token in self.get_tokens(language):
            if not any(c.isalnum() for c in token.text):
                continue
            value = getattr(token, field)
            if value is not None:
                counter[value] += 1
        return counter.most_common(limit)

    def relative_frequency(self, language, field="pos"):
        counts = self.frequency(language, field, limit=None)
        total = sum(count for _, count in counts)
        return [(value, count, round(count / total * 1000, 2)) for value, count in counts]

    def summary(self, analyze=True):
        ru = self.get_sentences("ru")
        ko = self.get_sentences("ko")
        result = {
            "pairs": len(self.corpus), "ru_sentences": len(ru), "ko_sentences": len(ko),
            "ru_words": sum(s.word_count() for s in ru),
            "ko_eojeols": sum(s.word_count() for s in ko),
        }
        if analyze:
            result["ru_tokens"] = len(self.get_tokens("ru"))
            result["ko_tokens"] = len(self.get_tokens("ko"))
        return result
