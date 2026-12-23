from dataclasses import dataclass, field


@dataclass(frozen=True)
class Token:
    """Результат автоматического анализа. Смещения — индексы Python."""

    text: str
    position: int
    lemma: str | None = None
    pos: str | None = None
    features: str | None = None
    start: int | None = None
    end: int | None = None
    upos_hint: str | None = None


@dataclass
class Eojeol:
    """Исходная непробельная единица корейского текста и её морфемы."""

    text: str
    position: int
    start: int
    end: int
    morphemes: list[Token] = field(default_factory=list)

    def morpheme_count(self):
        return len(self.morphemes)
