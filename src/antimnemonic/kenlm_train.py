from __future__ import annotations

import re
import unicodedata

_PG_START = re.compile(r"\*\*\*\s*START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*\*\*\*", re.I)
_PG_END = re.compile(r"\*\*\*\s*END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*\*\*\*", re.I)
_TOKEN_KEEP = re.compile(r"[^A-Z0-9]+")


def strip_project_gutenberg(text: str) -> str:
    """Keep book text between PG start/end markers when present."""
    start = _PG_START.search(text)
    end = _PG_END.search(text)
    if start and end and end.start() > start.end():
        return text[start.end() : end.start()]
    return text


def tokenize_prose(text: str, *, min_token_len: int = 2) -> str:
    """NFC, uppercase, keep A-Z0-9 per whitespace token; one word per line.

    Each kept word becomes space-separated characters so KenLM trains
    character-level n-grams without a word-space token.
    """
    body = strip_project_gutenberg(text)
    normalized = unicodedata.normalize("NFC", body).upper()
    lines: list[str] = []
    for raw_token in normalized.split():
        kept = _TOKEN_KEEP.sub("", raw_token)
        if len(kept) < min_token_len:
            continue
        lines.append(" ".join(kept))
    return "\n".join(lines) + ("\n" if lines else "")
