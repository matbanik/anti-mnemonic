from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest

from antimnemonic.config import AppConfig
from antimnemonic.features.kenlm_score import KenlmRarityFeature
from antimnemonic.paths import repo_root
from tests.conftest import baseline_config

STARTER_ARPA = repo_root() / "data" / "kenlm_chars.arpa"
STARTER_BIN = repo_root() / "data" / "kenlm_chars.bin"
PLATE = "Q8VXZBKJ"


def _linguistic_only(model_path: str) -> AppConfig:
    config = baseline_config()
    weights = dict(config.weights)
    for name in weights:
        weights[name] = 0.0
    weights["linguistic_rarity"] = 1.0
    return replace(config, weights=weights, kenlm_model_path=model_path)


@pytest.mark.skipif(not STARTER_BIN.is_file(), reason="no probing binary candidate yet")
def test_starter_bin_log10_matches_arpa_one_plate() -> None:
    arpa = KenlmRarityFeature(_linguistic_only(str(STARTER_ARPA)))
    binary = KenlmRarityFeature(_linguistic_only(str(STARTER_BIN)))
    assert arpa.is_available() is True
    assert binary.is_available() is True
    left = arpa.score(PLATE)
    right = binary.score(PLATE)
    assert left.raw == right.raw
    assert left.normalized == right.normalized
    assert Path(STARTER_ARPA).read_bytes() != STARTER_BIN.read_bytes()
