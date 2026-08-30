from __future__ import annotations

from antimnemonic.features import build_features
from antimnemonic.scorer import CompositeScorer, contributions_match_total
from tests.conftest import default_config


def test_single_candidate_matches_ranked_row() -> None:
    config = default_config()
    scorer = CompositeScorer(config, build_features(config))
    plates = ["Q8VXZBKJ", "ZQXJKVB8", "B8ZQXJKV"]
    ranked = scorer.rank(plates)
    by_name = {item.candidate: item for item in ranked}
    for plate in plates:
        explained = scorer.score(plate)
        ranked_row = by_name[plate]
        assert explained.total == ranked_row.total
        assert dict(explained.normalized) == dict(ranked_row.normalized)
        assert dict(explained.contributions) == dict(ranked_row.contributions)
        assert explained.config_digest == ranked_row.config_digest == config.digest
        assert contributions_match_total(explained)


def test_character_rarity_is_invariant_for_one_multiset() -> None:
    config = default_config()
    scorer = CompositeScorer(config, build_features(config))
    a = scorer.score("ZQXJKVB8")
    b = scorer.score("8BVKJXQZ")
    assert a.normalized["character_rarity"] == b.normalized["character_rarity"]
