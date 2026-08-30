from __future__ import annotations

from antimnemonic.config import AppConfig, Bounds
from antimnemonic.normalize import normalize_unit
from antimnemonic.types import FeatureValue


class ConfiguredFeature:
    """Shared helper: apply YAML bounds after a raw measurement."""

    name: str

    def __init__(self, bounds: Bounds) -> None:
        self._bounds = bounds

    def bound(self, raw: float, detail: str = "") -> FeatureValue:
        return FeatureValue(
            raw=raw,
            normalized=normalize_unit(raw, self._bounds.lo, self._bounds.hi),
            detail=detail,
        )


def bounds_for(config: AppConfig, name: str) -> Bounds:
    return config.bounds[name]
