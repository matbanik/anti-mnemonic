from __future__ import annotations

from itertools import permutations


class DuplicateCharsetError(ValueError):
    """Raised when duplicate_charset is reject and the input has repeated symbols."""


def normalize_charset(characters: str) -> str:
    stripped = characters.strip().replace(" ", "").replace("-", "")
    if not stripped:
        raise ValueError("character set must not be empty")
    return stripped.upper()


def generate(characters: str, *, duplicate_policy: str = "reject") -> tuple[str, ...]:
    """Return distinct permutation strings of the charset.

    M1 policy `reject`: duplicate input symbols are an error.
    `unique` (future): emit distinct strings of a multiset.
    """
    charset = normalize_charset(characters)
    if duplicate_policy not in {"reject", "unique"}:
        raise ValueError(f"unknown duplicate_charset policy: {duplicate_policy}")
    if duplicate_policy == "reject" and len(set(charset)) != len(charset):
        raise DuplicateCharsetError(
            f"duplicate symbols are not allowed (policy=reject): {charset!r}"
        )
    seen: set[str] = set()
    ordered: list[str] = []
    for parts in permutations(charset):
        plate = "".join(parts)
        if plate in seen:
            continue
        seen.add(plate)
        ordered.append(plate)
    return tuple(ordered)
