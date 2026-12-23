"""Поиск по исходным связям между словоформами KO и токенами RU."""
from dataclasses import dataclass
from functools import lru_cache

from .exceptions import CorpusFormatError


class QueryError(ValueError):
    """Пользователь ошибся при записи запроса."""


    def __init__(self, line: int, column: int):
        self.line = line
        self.column = column
        super().__init__(line, column)

    def __str__(self):
        return (f"Ошибка в строке {self.line}, столбце {self.column}. "
                "Пример запроса RU[книга,NOUN,Acc] <-> KO[을,JKO]")


# Грамматика описывает порядок частей запроса. Звёздочка означает любое значение.
# Пример: RU[книга,NOUN,Acc] <-> KO[을,JKO]
GRAMMAR = r"""
    start: "RU" "[" atom "," atom "," atom "]" "<->" "KO" "[" atom "," atom "]"
    atom: VALUE
    VALUE: /[^,\[\]\s]+/
    %import common.WS
    %ignore WS
"""


@lru_cache(maxsize=1)
def query_parser():
    from lark import Lark
    return Lark(GRAMMAR, parser="lalr")


@dataclass(frozen=True)
class AlignedQuery:
    lemma: str
    upos: str
    case: str
    morph: str
    tag: str

    @classmethod
    def parse(cls, expression):
        """Сначала проверяем синтаксис, затем создаём объект запроса."""
        from lark.exceptions import UnexpectedInput
        try:
            tree = query_parser().parse(expression)
        except UnexpectedInput as error:
            raise QueryError(error.line, error.column) from error
        values = [str(atom.children[0]) for atom in tree.children]
        return cls(*values)

    def matches_ru(self, token):
        # Все признаки должны встретиться у одного русского токена.
        return (
            (self.lemma == "*" or token.get("lemma") == self.lemma)
            and (self.upos == "*" or token.get("upos") == self.upos)
            and (self.case == "*" or token.get("feats", {}).get("Case") == self.case)
        )

    def matches_ko(self, word):
        if self.morph == self.tag == "*":
            return True
        # Нельзя взять форму от одной морфемы, а тег от соседней.
        for part in word.get("morphemes", []):
            if self.morph != "*" and part["form"] != self.morph:
                continue
            if self.tag == "*" or part["tag"] == self.tag:
                return True
        return False

    def matches(self, pair):
        record = pair.original_record
        if not record or not record.get("alignment"):
            return False
        if (pair.korean.text, pair.russian.text) != (record["source"], record["target"]):
            raise CorpusFormatError(f"{pair.external_id} — текст изменён после разметки")
        try:
            ru = {t["id"]: t for t in record["ru"]["tokens"]}
            ko = {w["id"]: w for w in record["ko"]["words"]}
            found = False
            for link in record["alignment"]:
                # Сначала разрешаем все ссылки, чтобы обнаружить и повреждённые ID.
                targets = [ru[key] for key in link["target_token_ids"]]
                sources = [ko[key] for key in link["source_word_ids"]]
                if (any(self.matches_ru(t) for t in targets)
                        and any(self.matches_ko(w) for w in sources)):
                    found = True
            return found
        except (KeyError, TypeError, AttributeError) as error:
            raise CorpusFormatError(f"{pair.external_id} — ошибка выравнивания {error}") from error
