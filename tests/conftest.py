from __future__ import annotations

from dataclasses import dataclass

from antimnemonic.config import AppConfig, load_config
from antimnemonic.normalize import normalize_unit
from antimnemonic.paths import repo_root
from antimnemonic.types import FEATURE_NAMES, Feature, FeatureValue


def baseline_config() -> AppConfig:
    return load_config(repo_root() / "config" / "baseline.yaml")


def default_config() -> AppConfig:
    return load_config(repo_root() / "config" / "default.yaml")


@dataclass
class FakeFeature:
    name: str
    values: dict[str, float]
    available: bool = True
    lo: float = 0.0
    hi: float = 1.0

    def is_available(self) -> bool:
        return self.available

    def score(self, candidate: str) -> FeatureValue:
        raw = self.values[candidate]
        return FeatureValue(
            raw=raw,
            normalized=normalize_unit(raw, self.lo, self.hi),
            detail="fake",
        )


def fake_bundle(
    primary: dict[str, float],
    secondary: dict[str, float],
    *,
    primary_name: str = "character_rarity",
    secondary_name: str = "keyboard_irregularity",
    primary_available: bool = True,
    primary_lo: float = 0.0,
    primary_hi: float = 1.0,
) -> tuple[Feature, ...]:
    features: list[Feature] = []
    for name in FEATURE_NAMES:
        if name == primary_name:
            features.append(
                FakeFeature(
                    name,
                    primary,
                    available=primary_available,
                    lo=primary_lo,
                    hi=primary_hi,
                )
            )
        elif name == secondary_name:
            features.append(FakeFeature(name, secondary))
        else:
            features.append(FakeFeature(name, {key: 0.0 for key in primary}))
    return tuple(features)
