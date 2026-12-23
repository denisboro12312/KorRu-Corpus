"""Сборка индекса. Импорт модуля не запускает обработку корпуса."""
import logging
from configparser import ConfigParser, Error
from dataclasses import asdict
from pathlib import Path
import json
from korru import CorpusIO, CorpusStatistics


def make_record(pair):
    return {
        "id": pair.external_id if pair.external_id is not None else pair.id,
        "ru": pair.russian.text,
        "ko": pair.korean.text,
        "ru_tokens": [asdict(t) for t in pair.russian.analyze()],
        "ko_tokens": [asdict(t) for t in pair.korean.analyze()],
        "eojeols": [asdict(e) for e in pair.korean.get_eojeols()],
        "original": pair.original_record,
    }


def build_web_index(corpus, output, top=12):
    stats = CorpusStatistics(corpus)
    records = [make_record(pair) for pair in corpus]
    result = {
        "summary": stats.summary(),
        "frequencies": {
            "ru_lemma": stats.frequency("ru", "lemma", top),
            "ru_pos": stats.frequency("ru", "pos", top),
            "ko_text": stats.frequency("ko", "text", top),
            "ko_pos": stats.frequency("ko", "pos", top),
        },
        "records": records,
    }
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")),
                      encoding="utf-8")


def main():
    root = Path(__file__).resolve().parent
    config = ConfigParser()
    with (root / "korru.ini").open(encoding="utf-8") as stream:
        config.read_file(stream)
    logging.basicConfig(level=config["logging"]["level"], format="%(levelname)s %(message)s")
    settings = config["corpus"]
    source = root / settings["source"]
    output = root / settings["index"]
    top = settings.getint("top")
    if top is None or top < 1 or source.resolve() == output.resolve():
        raise ValueError("Проверьте top и пути входного и выходного файлов")
    corpus = CorpusIO.load_json(source)
    logging.info("Загружено пар — %d", len(corpus))
    build_web_index(corpus, output, top)
    logging.info("Индекс записан в %s", output)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, Error) as error:
        logging.error("Сборка прервана. %s", error)
        raise SystemExit(1) from error
