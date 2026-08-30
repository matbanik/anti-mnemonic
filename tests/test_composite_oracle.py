from __future__ import annotations

from dataclasses import replace

import pytest

from antimnemonic.config import ConfigError, load_config
from antimnemonic.paths import repo_root
from antimnemonic.scorer import CompositeScorer, contributions_match_total
from tests.conftest import fake_bundle


def _oracle_config(**weight_overrides: float):
    config = load_config(repo_root() / "config" / "baseline.yaml")
    weights = dict(config.weights)
    weights.update({
        "character_rarity": 0.0,
        "ngram_rarity": 0.0,
        "linguistic_rarity": 0.0,
        "unpronounceability": 0.0,
        "pattern_absence": 0.0,
        "keyboard_irregularity": 0.0,
        "digit_position": 0.0,
        "visual_confusability": 0.0,
    })
    weights.update(weight_overrides)
    return replace(config, weights=weights)


def test_exact_composite_and_order() -> None:
    config = _oracle_config(character_rarity=0.8, keyboard_irregularity=0.2)
    features = fake_bundle({"AB": 1.0, "BA": 0.0}, {"AB": 0.5, "BA": 0.5})
    scorer = CompositeScorer(config, features)
    ab = scorer.score("AB")
    ba = scorer.score("BA")
    assert ab.raw["character_rarity"] == 1.0
    assert ab.normalized["character_rarity"] == 1.0
    assert ab.contributions["character_rarity"] == 0.8
    assert ab.contributions["keyboard_irregularity"] == 0.1
    assert ab.total == 0.9
    assert ba.total == 0.1
    assert contributions_match_total(ab)
    ranked = scorer.rank(["BA", "AB"])
    assert [item.candidate for item in ranked] == ["AB", "BA"]
    assert [item.total for item in ranked] == [0.9, 0.1]


def test_weight_swap_changes_totals_and_order() -> None:
    config = _oracle_config(character_rarity=0.2, keyboard_irregularity=0.8)
    features = fake_bundle({"AB": 1.0, "BA": 0.0}, {"AB": 0.5, "BA": 0.5})
    scorer = CompositeScorer(config, features)
    ab = scorer.score("AB")
    ba = scorer.score("BA")
    assert ab.total == pytest.approx(0.6)
    assert ba.total == pytest.approx(0.4)
    ranked = scorer.rank(["AB", "BA"])
    assert [item.candidate for item in ranked] == ["AB", "BA"]


def test_zero_variance_bounds_force_normalized_zero() -> None:
    config = _oracle_config(character_rarity=0.8, keyboard_irregularity=0.2)
    features = fake_bundle(
        {"AB": 1.0, "BA": 1.0},
        {"AB": 0.5, "BA": 0.25},
        primary_lo=1.0,
        primary_hi=1.0,
    )
    scorer = CompositeScorer(config, features)
    ab = scorer.score("AB")
    assert ab.normalized["character_rarity"] == 0.0
    assert ab.contributions["character_rarity"] == 0.0
    assert ab.total == 0.1


def test_positive_weight_unavailable_feature_fails_closed() -> None:
    config = _oracle_config(character_rarity=0.8, keyboard_irregularity=0.2)
    features = fake_bundle(
        {"AB": 1.0, "BA": 1.0},
        {"AB": 0.5, "BA": 0.5},
        primary_available=False,
    )
    with pytest.raises(ConfigError, match="character_rarity"):
        CompositeScorer(config, features)


def test_zero_weight_unavailable_feature_zeroes_contribution() -> None:
    config = _oracle_config(keyboard_irregularity=1.0)
    features = fake_bundle(
        {"AB": 1.0, "BA": 1.0},
        {"AB": 0.5, "BA": 0.5},
        primary_available=False,
    )
    scorer = CompositeScorer(config, features)
    ab = scorer.score("AB")
    assert ab.available["character_rarity"] is False
    assert ab.weights["character_rarity"] == 0.0
    assert ab.contributions["character_rarity"] == 0.0
    assert ab.total == pytest.approx(0.5)


def test_lexicographic_tie_break() -> None:
    config = _oracle_config(keyboard_irregularity=1.0)
    features = fake_bundle({"AA": 0.0, "BB": 0.0}, {"AA": 0.4, "BB": 0.4})
    scorer = CompositeScorer(config, features)
    ranked = scorer.rank(["BB", "AA"])
    assert [item.candidate for item in ranked] == ["AA", "BB"]
    assert ranked[0].total == ranked[1].total
