import re
from functools import lru_cache
from abc import ABC, abstractmethod

from .adapters import RussianTagAdapter, KoreanTagAdapter
from .decorators import cache_analysis
from .tokens import Token


class TextAnalyzer(ABC):
    language: str

    @abstractmethod
    def analyze(self, text: str) -> list[Token]:
        pass


class RussianTokenizer:
    """Выделяет слова и пунктуацию, сохраняя границы в исходной строке."""
    pattern = re.compile(r"\w+(?:[-‑]\w+)*|[^\w\s]")

    def tokenize(self, text: str):
        for match in self.pattern.finditer(text):
            yield match.group(), match.start(), match.end()


class RussianAnalyzer(TextAnalyzer):
    """Фасад для токенизации, словарного разбора и сопоставления тегов."""
    language = "ru"

    def __init__(self, morph=None, tokenizer=None, adapter=None):
        # Компоненты можно передать извне. Это позволяет проверять их независимо.
        if morph is None:
            import pymorphy3
            morph = pymorphy3.MorphAnalyzer()
        self._morph = morph
        self._tokenizer = RussianTokenizer() if tokenizer is None else tokenizer
        self._adapter = RussianTagAdapter() if adapter is None else adapter
        # Каждый анализатор работает со своим словарём и своим кешем словоформ.
        self.parse_word = lru_cache(maxsize=10000)(self._parse_word)

    def _parse_word(self, word: str):
        # Первый вариант словарного разбора может оказаться неверным в контексте.
        parsed = self._morph.parse(word)[0]
        return parsed.normal_form, parsed.tag.POS, str(parsed.tag)

    @cache_analysis
    def analyze(self, text: str) -> list[Token]:
        tokens = []
        for position, (word, start, end) in enumerate(self._tokenizer.tokenize(text)):
            lemma, pos, features = self.parse_word(word)
            # У одинаковых слов могут быть разные смещения. Создаём токен заново.
            token = Token(text=word, position=position, lemma=lemma, pos=pos,
                          features=features, start=start, end=end)
            tokens.append(self._adapter.adapt(token))
        return tokens


class KoreanAnalyzer(TextAnalyzer):
    language = "ko"
    adapter = KoreanTagAdapter()

    def __init__(self):
        from kiwipiepy import Kiwi
        self.kiwi = Kiwi()

    @cache_analysis
    def analyze(self, text):
        tokens = []
        for position, item in enumerate(self.kiwi.tokenize(text)):
            token = Token(
                text=item.form, position=position, pos=item.tag,
                start=item.start, end=item.start + item.len,
            )
            tokens.append(self.adapter.adapt(token))
        return tokens


class AnalyzerFactory:
    """Простая фабрика с повторным использованием экземпляров."""
    _types = {"ru": RussianAnalyzer, "ko": KoreanAnalyzer}
    _instances = {}

    @classmethod
    def create(cls, language):
        if language not in cls._types:
            raise ValueError(f"Неподдерживаемый язык: {language}")
        if language not in cls._instances:
            cls._instances[language] = cls._types[language]()
        return cls._instances[language]
