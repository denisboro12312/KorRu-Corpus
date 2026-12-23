import re
from .analyzers import AnalyzerFactory
from .exceptions import LanguageMismatchError
from .tokens import Eojeol


class Sentence:
    """Базовая модель текста. Автоматический разбор хранится отдельно."""
    __slots__ = ("text", "language", "tokens")

    def __init__(self, text, language):
        if not isinstance(text, str):
            raise TypeError("Текст должен быть строкой")
        self.text = text
        self.language = language
        self.tokens = []

    def info(self):
        return self.text

    def __str__(self):
        return self.text

    def contains(self, word):
        return word in self.text

    def length(self):
        return len(self.text)

    def word_count(self):
        # Это счётчик непробельных единиц, а не морфем.
        return len(self.text.split())

    def analyze(self, analyzer=None):
        if analyzer is None:
            analyzer = AnalyzerFactory.create(self.language)
        if analyzer.language != self.language:
            raise LanguageMismatchError(
                f"Предложение: {self.language}; анализатор: {analyzer.language}"
            )
        self.tokens = analyzer.analyze(self.text)
        return self.tokens

    def find_token(self, word):
        return next((t for t in self.analyze() if t.text == word), None)

    def find_all_tokens(self, word):
        return self.find_by_morphology(text=word)

    def find_by_morphology(self, text=None, lemma=None, pos=None, upos_hint=None):
        criteria = {"text": text, "lemma": lemma, "pos": pos, "upos_hint": upos_hint}
        return [
            token for token in self.analyze()
            if all(value is None or getattr(token, key) == value
                   for key, value in criteria.items())
        ]


class RussianSentence(Sentence):
    __slots__ = ()

    def __init__(self, text):
        super().__init__(text, "ru")

    def info(self):
        return f"{super().info()} [RU]"


class KoreanSentence(Sentence):
    __slots__ = ()

    def __init__(self, text):
        super().__init__(text, "ko")

    def info(self):
        return f"{super().info()} [KO]"

    def get_eojeols(self):
        tokens = self.analyze()
        eojeols = [
            Eojeol(m.group(), i, m.start(), m.end())
            for i, m in enumerate(re.finditer(r"\S+", self.text))
        ]
        for token in tokens:
            if token.start is None or token.end is None:
                continue
            if token.start == token.end:
                # Нулевой диапазон: сначала ищем единицу слева.
                candidates = [e for e in eojeols if e.start < token.start <= e.end]
                if not candidates:
                    candidates = [e for e in eojeols if e.start == token.start]
                if candidates:
                    candidates[0].morphemes.append(token)
            else:
                # Морфемы с пересекающимися диапазонами остаются в каждой группе.
                for e in eojeols:
                    if token.start < e.end and token.end > e.start:
                        e.morphemes.append(token)
        return eojeols


class SentencePair:
    counter = 0

    def __init__(self, russian, korean, source, external_id=None, original_record=None):
        if russian.language != "ru" or korean.language != "ko":
            raise LanguageMismatchError("Пара должна содержать RU и KO в этом порядке")
        SentencePair.counter += 1
        self.id = SentencePair.counter
        self.russian = russian
        self.korean = korean
        self.source = source
        self.external_id = external_id
        self.original_record = original_record

    def show(self):
        print("RU:", self.russian.text)
        print("KO:", self.korean.text)
        print("Source:", self.source)

    def contains(self, word):
        return self.russian.contains(word) or self.korean.contains(word)

    def word_count(self):
        return self.russian.word_count() + self.korean.word_count()

    def __str__(self):
        return f"{self.external_id or self.id}. {self.russian.text} | {self.korean.text}"

    def __repr__(self):
        return str(self)
