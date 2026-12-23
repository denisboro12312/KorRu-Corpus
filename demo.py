"""Как отличить совместную встречаемость от соответствия внутри одной связи."""
from pathlib import Path
from korru import AlignedQuery, CorpusIO


def main():
    path = Path(__file__).resolve().parent / "data" / "corpus.json"
    corpus = CorpusIO.load_json(path)
    corpus.pairs[0].show()
    for expression in (
        "RU[книга,NOUN,Acc] <-> KO[을,JKO]",
        "RU[студент,NOUN,Nom] <-> KO[을,JKO]",
        "RU[*,NOUN,Acc] <-> KO[*,JKO]",
    ):
        query = AlignedQuery.parse(expression)
        print(expression, len(corpus.search_aligned(query)))


if __name__ == "__main__":
    main()
