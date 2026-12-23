from abc import ABC, abstractmethod
from dataclasses import replace
from .tokens import Token


class TagAdapter(ABC):
    """Предварительное сопоставление тегов, не полноценная UD-разметка."""

    @abstractmethod
    def map_pos(self, token: Token):
        pass

    def adapt(self, token: Token):
        return replace(token, upos_hint=self.map_pos(token))


class RussianTagAdapter(TagAdapter):
    mapping = {
        "NOUN": "NOUN", "ADJF": "ADJ", "ADJS": "ADJ",
        "VERB": "VERB", "INFN": "VERB", "ADVB": "ADV",
        "NPRO": "PRON", "NUMR": "NUM", "PREP": "ADP",
        "PRCL": "PART", "INTJ": "INTJ",
    }

    def map_pos(self, token):
        features = (token.features or "").replace(",", " ").split()
        if token.pos == "NOUN" and any(
            x in features for x in ("Name", "Surn", "Patr", "Geox")
        ):
            return "PROPN"
        if "PNCT" in features:
            return "PUNCT"
        return self.mapping.get(token.pos)


class KoreanTagAdapter(TagAdapter):
    mapping = {
        "NNG": "NOUN", "NNP": "PROPN", "NP": "PRON",
        "NR": "NUM", "VV": "VERB", "MAG": "ADV",
        "IC": "INTJ", "SF": "PUNCT", "SP": "PUNCT",
    }

    def map_pos(self, token):
        # Не приписываем связанным морфемам статус синтаксического слова.
        return self.mapping.get(token.pos)
