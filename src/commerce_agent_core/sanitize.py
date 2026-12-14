"""Small defense-in-depth helper for keeping credentials out of evidence payloads."""

from __future__ import annotations

import re
from typing import Any

_SENSITIVE_KEY = re.compile(r"(api[_-]?key|authorization|cookie|password|secret|token|credential)", re.I)
_SENSITIVE_TEXT = re.compile(r"\b(api[_-]?key|authorization|cookie|password|secret|token)\b\s*[:=]\s*[^,\s;]+", re.I)


def sanitize_evidence(value: Any) -> Any:
    """Recursively redact common credential fields and inline assignments."""
    if isinstance(value, dict):
        return {
            key: "[REDACTED]" if _SENSITIVE_KEY.search(str(key)) else sanitize_evidence(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [sanitize_evidence(item) for item in value]
    if isinstance(value, tuple):
        return tuple(sanitize_evidence(item) for item in value)
    if isinstance(value, str):
        return _SENSITIVE_TEXT.sub(lambda match: f"{match.group(1)}=[REDACTED]", value)
    return value
