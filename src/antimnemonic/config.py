from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

import yaml

from antimnemonic.paths import resolve_repo_path, sha256_file
from antimnemonic.types import FEATURE_NAMES


class ConfigError(ValueError):
    """Invalid scoring configuration."""


@dataclass(frozen=True, slots=True)
class Bounds:
    lo: float
    hi: float


@dataclass(frozen=True, slots=True)
class AppConfig:
    score_contract_version: int
    normalization: str
    tie_breaker: str
    duplicate_charset: str
    weights: Mapping[str, float]
    bounds: Mapping[str, Bounds]
    digit_by_index: Mapping[int, float]
    digit_no_digit: float
    digit_extra_index: float
    vowels: str
    digit_as_vowel: str
    kenlm_model_path: str
    kenlm_model_sha256: str
    kenlm_log10_lo: float
    kenlm_log10_hi: float
    character_frequency_path: Path
    ngram_frequency_path: Path
    chunks_path: Path
    digest: str
    source_path: Path


def _require_mapping(raw: object, label: str) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ConfigError(f"{label} must be a mapping")
    return cast(dict[str, Any], raw)


def _as_float(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ConfigError(f"{label} must be a number")
    return float(value)


def canonical_digest(payload: Mapping[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def load_config(path: str | Path) -> AppConfig:
    config_path = Path(path)
    if not config_path.is_absolute():
        config_path = resolve_repo_path(config_path)
    loaded = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    data = _require_mapping(loaded, "config")

    version = data.get("score_contract_version", 1)
    if not isinstance(version, int) or version < 1:
        raise ConfigError("score_contract_version must be a positive integer")

    normalization = str(data.get("normalization", "fixed_bounds"))
    if normalization != "fixed_bounds":
        raise ConfigError("normalization must be 'fixed_bounds' (batch min-max is forbidden)")

    tie_breaker = str(data.get("tie_breaker", "candidate_lexicographic"))
    if tie_breaker != "candidate_lexicographic":
        raise ConfigError("tie_breaker must be 'candidate_lexicographic'")

    duplicate_charset = str(data.get("duplicate_charset", "reject"))
    if duplicate_charset not in {"reject", "unique"}:
        raise ConfigError("duplicate_charset must be 'reject' or 'unique'")

    weights_raw = _require_mapping(data.get("weights"), "weights")
    weights: dict[str, float] = {}
    for name in FEATURE_NAMES:
        if name not in weights_raw:
            raise ConfigError(f"missing weight for {name}")
        weight = _as_float(weights_raw[name], f"weights.{name}")
        if weight < 0:
            raise ConfigError(f"weights.{name} must be >= 0")
        weights[name] = weight
    extra_weights = set(weights_raw) - set(FEATURE_NAMES)
    if extra_weights:
        raise ConfigError(f"unknown weights: {sorted(extra_weights)}")
    if sum(weights.values()) <= 0:
        raise ConfigError("at least one feature weight must be positive")

    bounds_raw = _require_mapping(data.get("bounds"), "bounds")
    bounds: dict[str, Bounds] = {}
    for name in FEATURE_NAMES:
        item = _require_mapping(bounds_raw.get(name), f"bounds.{name}")
        lo = _as_float(item.get("lo"), f"bounds.{name}.lo")
        hi = _as_float(item.get("hi"), f"bounds.{name}.hi")
        bounds[name] = Bounds(lo=lo, hi=hi)

    digit_raw = _require_mapping(data.get("digit_position"), "digit_position")
    by_index_raw = _require_mapping(digit_raw.get("by_index"), "digit_position.by_index")
    by_index: dict[int, float] = {}
    for key, value in by_index_raw.items():
        try:
            index = int(key)
        except (TypeError, ValueError) as exc:
            raise ConfigError(f"digit_position.by_index key must be an integer: {key!r}") from exc
        score = _as_float(value, f"digit_position.by_index.{key}")
        if not 0.0 <= score <= 1.0:
            raise ConfigError(f"digit_position.by_index.{key} must be in [0, 1]")
        by_index[index] = score
    no_digit = _as_float(digit_raw.get("no_digit", 0.5), "digit_position.no_digit")
    extra_index = _as_float(digit_raw.get("extra_index", 0.5), "digit_position.extra_index")

    pronounce_raw = _require_mapping(data.get("pronounceability"), "pronounceability")
    vowels = str(pronounce_raw.get("vowels", "AEIOUY")).upper()
    digit_as_vowel = str(pronounce_raw.get("digit_as_vowel", "8")).upper()

    kenlm_raw = _require_mapping(data.get("kenlm"), "kenlm")
    kenlm_model_path = str(kenlm_raw.get("model_path", "") or "")
    kenlm_log10_lo = _as_float(kenlm_raw.get("log10_lo", -20.0), "kenlm.log10_lo")
    kenlm_log10_hi = _as_float(kenlm_raw.get("log10_hi", -1.0), "kenlm.log10_hi")
    kenlm_model_sha256 = ""
    if kenlm_model_path.strip():
        model_file = resolve_repo_path(kenlm_model_path)
        if model_file.is_file():
            kenlm_model_sha256 = sha256_file(model_file)

    data_raw = _require_mapping(data.get("data"), "data")
    character_frequency_path = resolve_repo_path(str(data_raw.get("character_frequency")))
    ngram_frequency_path = resolve_repo_path(str(data_raw.get("ngram_frequency")))
    chunks_path = resolve_repo_path(str(data_raw.get("chunks")))

    digest_payload = {
        "score_contract_version": version,
        "normalization": normalization,
        "tie_breaker": tie_breaker,
        "duplicate_charset": duplicate_charset,
        "weights": weights,
        "bounds": {name: {"lo": bounds[name].lo, "hi": bounds[name].hi} for name in FEATURE_NAMES},
        "digit_position": {
            "by_index": {str(k): by_index[k] for k in sorted(by_index)},
            "no_digit": no_digit,
            "extra_index": extra_index,
        },
        "pronounceability": {"vowels": vowels, "digit_as_vowel": digit_as_vowel},
        "kenlm": {
            "model_path": kenlm_model_path,
            "model_sha256": kenlm_model_sha256,
            "log10_lo": kenlm_log10_lo,
            "log10_hi": kenlm_log10_hi,
        },
        "data": {
            "character_frequency": str(data_raw.get("character_frequency")),
            "ngram_frequency": str(data_raw.get("ngram_frequency")),
            "chunks": str(data_raw.get("chunks")),
        },
    }

    return AppConfig(
        score_contract_version=version,
        normalization=normalization,
        tie_breaker=tie_breaker,
        duplicate_charset=duplicate_charset,
        weights=weights,
        bounds=bounds,
        digit_by_index=by_index,
        digit_no_digit=no_digit,
        digit_extra_index=extra_index,
        vowels=vowels,
        digit_as_vowel=digit_as_vowel,
        kenlm_model_path=kenlm_model_path,
        kenlm_model_sha256=kenlm_model_sha256,
        kenlm_log10_lo=kenlm_log10_lo,
        kenlm_log10_hi=kenlm_log10_hi,
        character_frequency_path=character_frequency_path,
        ngram_frequency_path=ngram_frequency_path,
        chunks_path=chunks_path,
        digest=canonical_digest(digest_payload),
        source_path=config_path,
    )
