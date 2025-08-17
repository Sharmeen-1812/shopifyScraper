# cache_store.py

CACHE = {}

def get_from_cache(key: str):
    return CACHE.get(key)

def save_to_cache(key: str, value: dict):
    CACHE[key] = value
