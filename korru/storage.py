import json
from pathlib import Path
from .corpus import ParallelCorpus
from .models import RussianSentence, KoreanSentence, SentencePair
from .exceptions import CorpusFormatError


class CorpusIO:
    """Импорт и экспорт отдельно от модели корпуса."""

    @staticmethod
    def load_json(filename):
        try:
            with open(filename, encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError as error:
            raise CorpusFormatError(f"Ошибка JSON в строке {error.lineno}") from error
        if not isinstance(data, dict) or not isinstance(data.get("parallel"), list):
            raise CorpusFormatError("Ожидается объект JSON со списком parallel")
        corpus = ParallelCorpus()
        corpus.metadata = data.get("metadata", {})
        if not isinstance(corpus.metadata, dict):
            raise CorpusFormatError("metadata должна быть словарём")
        info = corpus.metadata.get("language_info")
        if info is not None and not isinstance(info, dict):
            raise CorpusFormatError("language_info должна быть словарём")
        if info and (info.get("source_language"), info.get("target_language")) != ("ko", "ru"):
            raise CorpusFormatError("Поддерживается направление ko → ru")
        seen = set()
        for i, record in enumerate(data["parallel"], 1):
            try:
                external_id = record["id"]
                if type(external_id) not in (str, int) or external_id in seen:
                    raise ValueError("Повторный или некорректный id")
                pair = SentencePair(
                    RussianSentence(record["target"]),
                    KoreanSentence(record["source"]),
                    source=str(filename), external_id=external_id,
                    original_record=record,
                )
                seen.add(external_id)
                corpus.add_pair(pair)
            except (KeyError, TypeError, ValueError) as e:
                raise CorpusFormatError(f"Запись {i}: {e}") from e
        return corpus

    @staticmethod
    def to_dataframe(corpus):
        import pandas as pd
        rows = [
            {"id": p.external_id if p.external_id is not None else p.id,
             "russian": p.russian.text, "korean": p.korean.text, "source": p.source}
            for p in corpus
        ]
        return pd.DataFrame(rows, columns=["id", "russian", "korean", "source"])

    @staticmethod
    def save_csv(corpus, filename):
        CorpusIO.to_dataframe(corpus).to_csv(filename, index=False, encoding="utf-8-sig")

    @staticmethod
    def save_json(corpus, filename):
        records = []
        seen = set()
        for p in corpus:
            if p.original_record is not None:
                record = p.original_record
                if (record["source"], record["target"]) != (p.korean.text, p.russian.text):
                    raise CorpusFormatError("Текст изменён: исходное выравнивание может быть устаревшим")
            else:
                record = {
                    "id": p.external_id if p.external_id is not None else f"LOCAL.{p.id}",
                    "source": p.korean.text, "target": p.russian.text,
                }
            if record["id"] in seen:
                raise CorpusFormatError(f"Повторный id: {record['id']}")
            seen.add(record["id"])
            records.append(record)
        metadata = corpus.metadata.copy()
        metadata["record_count"] = len(records)
        data = {"metadata": metadata, "parallel": records}
        Path(filename).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
