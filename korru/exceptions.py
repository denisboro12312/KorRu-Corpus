class LanguageMismatchError(ValueError):
    """Язык предложения не совпадает с языком анализатора."""


class CorpusFormatError(ValueError):
    """Некорректная структура корпуса или устаревшая разметка."""
