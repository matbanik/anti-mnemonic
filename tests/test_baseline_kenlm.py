from __future__ import annotations

from antimnemonic.config import load_config
from antimnemonic.features import build_features
from antimnemonic.paths import repo_root
from antimnemonic.scorer import CompositeScorer, contributions_match_total

M1_FAMILIES = (
    "character_rarity",
    "pattern_absence",
    "keyboard_irregularity",
    "digit_position",
)
OFF_EXCEPT_KENLM = (
    "ngram_rarity",
    "unpronounceability",
    "visual_confusability",
)


def test_baseline_yaml_stays_kenlm_off() -> None:
    frozen = load_config(repo_root() / "config" / "baseline.yaml")
    assert frozen.weights["linguistic_rarity"] == 0.0
    assert frozen.kenlm_model_path == ""


def test_baseline_kenlm_is_m1_weights_plus_linguistic_arpa() -> None:
    config = load_config(repo_root() / "config" / "baseline-kenlm.yaml")
    for name in M1_FAMILIES:
        assert config.weights[name] == 0.25
    assert config.weights["linguistic_rarity"] == 0.14
    for name in OFF_EXCEPT_KENLM:
        assert config.weights[name] == 0.0
    assert config.kenlm_model_path.replace("\\", "/").endswith("data/kenlm_chars.arpa")
    assert config.kenlm_log10_lo == -27.952213287353516
    assert config.kenlm_log10_hi == -22.359058380126953
    scorer = CompositeScorer(config, build_features(config))
    result = scorer.score("Q8VXZBKJ")
    assert result.available["linguistic_rarity"] is True
    assert result.contributions["linguistic_rarity"] > 0.0
    assert contributions_match_total(result)
    m1 = load_config(repo_root() / "config" / "baseline.yaml")
    m1_result = CompositeScorer(m1, build_features(m1)).score("Q8VXZBKJ")
    assert result.total > m1_result.total
