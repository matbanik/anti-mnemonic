from __future__ import annotations

import pytest

from antimnemonic.generator import DuplicateCharsetError, generate


def test_default_charset_has_40320_distinct_plates() -> None:
    plates = generate("ZQXJKVB8")
    assert len(plates) == 40320
    assert len(set(plates)) == 40320
    assert all(len(plate) == 8 for plate in plates)


def test_spaces_and_case_are_normalized() -> None:
    assert generate("z q x j k v b 8") == generate("ZQXJKVB8")


def test_reject_duplicate_symbols() -> None:
    with pytest.raises(DuplicateCharsetError, match="duplicate"):
        generate("AABB")


def test_unique_policy_emits_distinct_multiset_permutations() -> None:
    plates = generate("AAB", duplicate_policy="unique")
    assert set(plates) == {"AAB", "ABA", "BAA"}
    assert len(plates) == 3


def test_empty_charset_rejected() -> None:
    with pytest.raises(ValueError, match="empty"):
        generate("   ")
