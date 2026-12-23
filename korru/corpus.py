from .models import SentencePair


class ParallelCorpus:
    """Хранилище пар и поиск по ним."""

    def __init__(self, pairs=None):
        self.pairs = []
        self.metadata = {}
        if pairs is not None:
            self.add_pairs(*pairs)

    def add_pair(self, pair):
        if not isinstance(pair, SentencePair):
            raise TypeError("Ожидается SentencePair")
        self.pairs.append(pair)

    def add_pairs(self, *pairs):
        for pair in pairs:
            self.add_pair(pair)

    def pair_count(self):
        return len(self.pairs)

    def word_count(self):
        return sum(pair.word_count() for pair in self.pairs)

    def search(self, word):
        return [pair for pair in self.pairs if pair.contains(word)]

    def search_morphology(self, language, text=None, lemma=None, pos=None, upos_hint=None):
        if language not in ("ru", "ko"):
            raise ValueError("Неподдерживаемый язык")
        results = []
        for pair in self.pairs:
            sentence = pair.russian if language == "ru" else pair.korean
            if sentence.find_by_morphology(text, lemma, pos, upos_hint):
                results.append(pair)
        return results

    def search_aligned(self, query):
        """Возвращает пару один раз, даже если нашлось несколько связей."""
        return [pair for pair in self.pairs if query.matches(pair)]

    def __len__(self):
        return self.pair_count()

    def __iter__(self):
        return iter(self.pairs)

    def __add__(self, other):
        if not isinstance(other, ParallelCorpus):
            return NotImplemented
        # Объединение списков, а не глубокое копирование пар.
        return ParallelCorpus(self.pairs + other.pairs)

    def __iadd__(self, other):
        if not isinstance(other, ParallelCorpus):
            return NotImplemented
        self.pairs += other.pairs
        # Метаданные отдельного исходного корпуса больше не описывают всё.
        self.metadata = {}
        return self
