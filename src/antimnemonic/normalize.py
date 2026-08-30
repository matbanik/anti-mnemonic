from __future__ import annotations


def normalize_unit(raw: float, lo: float, hi: float) -> float:
    """Map raw into [0, 1] with fixed bounds. Equal bounds → 0 (zero-variance)."""
    if hi == lo:
        return 0.0
    value = (raw - lo) / (hi - lo)
    if value < 0.0:
        return 0.0
    if value > 1.0:
        return 1.0
    return value
