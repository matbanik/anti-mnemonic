from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from antimnemonic.arpa_estimate import estimate_arpa, tokenize_lines
from antimnemonic.features.kenlm_score import KenlmRarityFeature
from tests.conftest import baseline_config


def test_estimated_arpa_loads_and_prefers_seen_sequence(tmp_path: Path) -> None:
    sentences = tokenize_lines(["E E E E", "E E A T", "A T E"])
    arpa = estimate_arpa(sentences, order=3)
    path = tmp_path / "toy.arpa"
    path.write_text(arpa, encoding="utf-8")
    config = replace(
        baseline_config(),
        kenlm_model_path=str(path),
        kenlm_log10_lo=-20.0,
        kenlm_log10_hi=-0.1,
        weights={**dict(baseline_config().weights), "linguistic_rarity": 0.0},
    )
    feature = KenlmRarityFeature(config)
    assert feature.is_available() is True, feature.unavailable_reason
    seen = feature.score("EEEE")
    unseen = feature.score("QQQQ")
    assert unseen.raw > seen.raw
