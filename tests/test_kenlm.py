from __future__ import annotations

import pytest

from antimnemonic.config import AppConfig
from antimnemonic.features.kenlm_score import KenlmRarityFeature
from tests.conftest import default_config


def test_kenlm_disabled_without_model_path() -> None:
    feature = KenlmRarityFeature(default_config())
    assert feature.is_available() is False
    value = feature.score("ZQXJKVB8")
    assert value.normalized == 0.0
    assert "model_path" in value.detail


@pytest.mark.kenlm
def test_kenlm_optional_import_or_skip(tmp_path) -> None:  # type: ignore[no-untyped-def]
    pytest.importorskip("kenlm")
    config: AppConfig = default_config()
    feature = KenlmRarityFeature(config)
    assert not feature.is_available()
