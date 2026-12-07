from __future__ import annotations

from snippets.java_catalog import JAVA_SNIPPETS
from snippets.python_catalog import PYTHON_SNIPPETS

LANGUAGE_LABELS = {"java": "Java", "python": "Python"}
LANGUAGE_SNIPPETS = {"java": JAVA_SNIPPETS, "python": PYTHON_SNIPPETS}


def snippet(language: str, pattern_id: str) -> str:
    try:
        return LANGUAGE_SNIPPETS[language][pattern_id]
    except KeyError as exc:
        raise ValueError(f"No {language} snippet for {pattern_id!r}") from exc
