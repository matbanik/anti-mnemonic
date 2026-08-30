from __future__ import annotations

import csv
from pathlib import Path


def load_character_frequencies(path: Path) -> dict[str, float]:
    table: dict[str, float] = {}
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            char = row["char"].strip().upper()
            table[char] = float(row["frequency"])
    if not table:
        raise ValueError(f"empty character frequency table: {path}")
    return table


def load_ngram_frequencies(path: Path) -> dict[str, float]:
    table: dict[str, float] = {}
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            ngram = row["ngram"].strip().upper()
            table[ngram] = float(row["frequency"])
    if not table:
        raise ValueError(f"empty n-gram frequency table: {path}")
    return table


def load_chunks(path: Path) -> frozenset[str]:
    items: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip().upper()
        if not stripped or stripped.startswith("#"):
            continue
        items.add(stripped)
    return frozenset(items)
