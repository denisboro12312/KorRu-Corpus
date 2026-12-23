from functools import lru_cache, wraps


def cache_analysis(func):
    """Кеширует разбор по экземпляру анализатора и исходному тексту."""

    @lru_cache(maxsize=10000)
    def cached(self, text):
        return tuple(func(self, text))

    @wraps(func)
    def wrapper(self, text):
        # Токены неизменяемые, а список у каждого вызова свой.
        return list(cached(self, text))

    wrapper.cache_info = cached.cache_info
    wrapper.cache_clear = cached.cache_clear
    return wrapper
