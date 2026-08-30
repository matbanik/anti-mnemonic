from __future__ import annotations

import json

from antimnemonic.config import load_config
from antimnemonic.features import build_features
from antimnemonic.paths import repo_root, sha256_file
from antimnemonic.scorer import CompositeScorer, contributions_match_total


def test_default_config_loads_starter_arpa_and_explains() -> None:
    manifest_path = repo_root() / "data" / "kenlm_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    arpa = repo_root() / "data" / "kenlm_chars.arpa"
    assert sha256_file(arpa) == manifest["model"]["sha256"]
    config = load_config(repo_root() / "config" / "default.yaml")
    assert config.kenlm_model_sha256 == manifest["model"]["sha256"]
    scorer = CompositeScorer(config, build_features(config))
    result = scorer.score("Q8VXZBKJ")
    assert result.available["linguistic_rarity"] is True
    assert result.contributions["linguistic_rarity"] > 0.0
    assert contributions_match_total(result)
    assert manifest["model"]["sha256"] in "".join(result.model_ids)
