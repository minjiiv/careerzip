"""Strict output checks: malformed AI data must never reach persistence."""
from .gms import AIServiceError


def object_with_fields(value, names):
    if not isinstance(value, dict) or set(value) != set(names):
        raise AIServiceError()
    return value


def text(value, maximum=10_000):
    if not isinstance(value, str) or not value.strip() or len(value) > maximum:
        raise AIServiceError()
    return value.strip()


def texts(value, maximum=20, item_length=500):
    if not isinstance(value, list) or len(value) > maximum:
        raise AIServiceError()
    return [text(item, item_length) for item in value]
