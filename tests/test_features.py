from __future__ import annotations

from dataclasses import replace

from antimnemonic.features.digit_position import DigitPositionFeature
from antimnemonic.features.keyboard import KeyboardFeature
from antimnemonic.features.patterns import PatternAbsenceFeature
from antimnemonic.features.visual import VisualFeature
from antimnemonic.normalize import normalize_unit
from tests.conftest import default_config


def test_normalize_clips_and_zero_variance() -> None:
    assert normalize_unit(5, 0, 10) == 0.5
    assert normalize_unit(-1, 0, 10) == 0.0
    assert normalize_unit(99, 0, 10) == 1.0
    assert normalize_unit(3, 3, 3) == 0.0


def test_digit_position_uses_yaml_table_not_hardcoded_middle() -> None:
    config = default_config()
    by_index = {index: 0.0 for index in range(8)}
    by_index[0] = 1.0
    feature = DigitPositionFeature(
        replace(config, digit_by_index=by_index, digit_no_digit=0.0, digit_extra_index=0.0)
    )
    start = feature.score("8ABCDEFG")
    end = feature.score("ABCDEFG8")
    assert start.normalized == 1.0
    assert end.normalized == 0.0


def test_keyboard_adjacent_pair_is_less_irregular() -> None:
    feature = KeyboardFeature(default_config())
    adjacent = feature.score("WE")
    far = feature.score("QZ")
    assert adjacent.normalized < far.normalized
    assert adjacent.raw == 0.0
    assert far.raw == 1.0


def test_palindrome_lowers_pattern_absence() -> None:
    feature = PatternAbsenceFeature(default_config(), chunks=())
    hooked = feature.score("ABBA")
    plain = feature.score("ABCD")
    assert hooked.normalized < plain.normalized
    assert plain.normalized == 1.0


def test_chunk_is_a_memory_hook() -> None:
    feature = PatternAbsenceFeature(default_config(), chunks=("THE",))
    hooked = feature.score("QZTHEJK")
    plain = feature.score("QZXJKVB")
    assert hooked.normalized < plain.normalized


def test_visual_closer_confusable_pair_scores_higher() -> None:
    feature = VisualFeature(default_config())
    close = feature.score("B8XXXXXX")
    far = feature.score("BXXXXXX8")
    assert close.normalized > far.normalized
