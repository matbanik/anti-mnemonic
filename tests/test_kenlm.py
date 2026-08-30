from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest

from antimnemonic.config import ConfigError, load_config
from antimnemonic.features import build_features
from antimnemonic.features.kenlm_score import KenlmRarityFeature
from antimnemonic.paths import repo_root
from antimnemonic.scorer import CompositeScorer
from tests.conftest import baseline_config

FIXTURE_ARPA = repo_root() / "tests" / "fixtures" / "char_tiny.arpa"


def _weights_only(**overrides: float) -> dict[str, float]:
    weights = {
        "character_rarity": 0.0,
        "ngram_rarity": 0.0,
        "linguistic_rarity": 0.0,
        "unpronounceability": 0.0,
        "pattern_absence": 0.0,
        "keyboard_irregularity": 0.0,
        "digit_position": 0.0,
        "visual_confusability": 0.0,
    }
    weights.update(overrides)
    return weights


def _config(*, model_path: str, linguistic_weight: float, extra: dict[str, float] | None = None):
    config = baseline_config()
    weights = _weights_only(linguistic_rarity=linguistic_weight)
    if linguistic_weight == 0.0:
        weights["character_rarity"] = 1.0
    if extra:
        weights.update(extra)
    return replace(config, weights=weights, kenlm_model_path=model_path)


def test_kenlm_fixture_is_available_and_scores() -> None:
    config = _config(model_path=str(FIXTURE_ARPA), linguistic_weight=1.0)
    feature = KenlmRarityFeature(config)
    assert feature.is_available() is True
    value = feature.score("EEAT")
    assert 0.0 <= value.normalized <= 1.0
    assert "log10=" in value.detail


def test_english_like_sequence_is_less_rare_than_qx() -> None:
    config = _config(model_path=str(FIXTURE_ARPA), linguistic_weight=1.0)
    feature = KenlmRarityFeature(config)
    english = feature.score("EEATEE")
    odd = feature.score("Q8Q8Q8")
    assert odd.raw > english.raw
    assert odd.normalized > english.normalized


def test_missing_model_positive_weight_fails_closed() -> None:
    config = _config(model_path="tests/fixtures/does-not-exist.arpa", linguistic_weight=1.0)
    with pytest.raises(ConfigError, match="linguistic_rarity"):
        CompositeScorer(config, build_features(config))


def test_missing_model_zero_weight_does_not_fail() -> None:
    config = _config(model_path="tests/fixtures/does-not-exist.arpa", linguistic_weight=0.0)
    scorer = CompositeScorer(config, build_features(config))
    result = scorer.score("ZQXJKVB8")
    assert result.available["linguistic_rarity"] is False
    assert result.contributions["linguistic_rarity"] == 0.0


def test_malformed_arpa_positive_weight_fails_closed(tmp_path: Path) -> None:
    junk = tmp_path / "junk.arpa"
    junk.write_text("this is not an arpa file\n", encoding="utf-8")
    config = _config(model_path=str(junk), linguistic_weight=1.0)
    with pytest.raises(ConfigError, match="linguistic_rarity"):
        CompositeScorer(config, build_features(config))


def test_malformed_arpa_zero_weight_does_not_fail(tmp_path: Path) -> None:
    junk = tmp_path / "junk.arpa"
    junk.write_text("this is not an arpa file\n", encoding="utf-8")
    config = _config(model_path=str(junk), linguistic_weight=0.0)
    scorer = CompositeScorer(config, build_features(config))
    result = scorer.score("ZQXJKVB8")
    assert result.contributions["linguistic_rarity"] == 0.0


def test_model_bytes_change_config_digest(tmp_path: Path) -> None:
    left = tmp_path / "left.arpa"
    right = tmp_path / "right.arpa"
    payload = FIXTURE_ARPA.read_bytes()
    left.write_bytes(payload)
    right.write_bytes(payload.replace(b"-0.09691 E E", b"-0.09692 E E", 1))
    yaml_left = tmp_path / "left.yaml"
    yaml_right = tmp_path / "right.yaml"
    template = (repo_root() / "config" / "baseline.yaml").read_text(encoding="utf-8")
    yaml_left.write_text(
        template.replace('model_path: ""', f"model_path: {left.as_posix()!r}"),
        encoding="utf-8",
    )
    yaml_right.write_text(
        template.replace('model_path: ""', f"model_path: {right.as_posix()!r}"),
        encoding="utf-8",
    )
    digest_left = load_config(yaml_left).digest
    digest_right = load_config(yaml_right).digest
    assert digest_left != digest_right
