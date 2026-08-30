from __future__ import annotations

import csv
import json
import math
from collections import defaultdict
from collections.abc import Sequence
from pathlib import Path

from antimnemonic.types import FEATURE_NAMES, ScoreResult


def write_csv(path: Path, ranked: Sequence[ScoreResult]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "rank",
        "candidate",
        "score",
        *[f"norm_{name}" for name in FEATURE_NAMES],
        *[f"contrib_{name}" for name in FEATURE_NAMES],
        "config_version",
        "config_digest",
        "model_sha256",
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for rank, item in enumerate(ranked, start=1):
            row: dict[str, str | int | float] = {
                "rank": rank,
                "candidate": item.candidate,
                "score": item.total,
                "config_version": item.config_version,
                "config_digest": item.config_digest,
                "model_sha256": item.model_sha256(),
            }
            for name in FEATURE_NAMES:
                row[f"norm_{name}"] = item.normalized[name]
                row[f"contrib_{name}"] = item.contributions[name]
            writer.writerow(row)


def write_json(path: Path, ranked: Sequence[ScoreResult]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "count": len(ranked),
        "config_digest": ranked[0].config_digest if ranked else "",
        "model_sha256": ranked[0].model_sha256() if ranked else "",
        "results": [
            {
                "rank": rank,
                "candidate": item.candidate,
                "score": item.total,
                "raw": dict(item.raw),
                "normalized": dict(item.normalized),
                "weights": dict(item.weights),
                "contributions": dict(item.contributions),
                "available": dict(item.available),
                "details": dict(item.details),
                "config_version": item.config_version,
                "config_digest": item.config_digest,
                "data_ids": list(item.data_ids),
                "model_ids": list(item.model_ids),
            }
            for rank, item in enumerate(ranked, start=1)
        ],
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def histogram(ranked: Sequence[ScoreResult], bins: int = 10) -> list[tuple[float, float, int]]:
    if not ranked:
        return []
    scores = [item.total for item in ranked]
    low = min(scores)
    high = max(scores)
    if high == low:
        return [(low, high, len(scores))]
    width = (high - low) / bins
    counts = [0] * bins
    for score in scores:
        index = min(int((score - low) / width), bins - 1)
        counts[index] += 1
    return [
        (low + i * width, low + (i + 1) * width, counts[i]) for i in range(bins)
    ]


def group_by_digit_index(
    ranked: Sequence[ScoreResult], digit: str = "8"
) -> dict[int, list[ScoreResult]]:
    grouped: dict[int, list[ScoreResult]] = defaultdict(list)
    for item in ranked:
        index = item.candidate.find(digit)
        grouped[index].append(item)
    return dict(grouped)


def mean(values: Sequence[float]) -> float:
    if not values:
        return math.nan
    return sum(values) / len(values)


def spearman_from_order(left: Sequence[str], right: Sequence[str]) -> float:
    if len(left) != len(right) or not left:
        raise ValueError("orders must be the same non-empty length")
    n = len(left)
    rank_left = {plate: index for index, plate in enumerate(left)}
    rank_right = {plate: index for index, plate in enumerate(right)}
    xs = [float(rank_left[plate]) for plate in left]
    ys = [float(rank_right[plate]) for plate in left]
    mean_x = sum(xs) / n
    mean_y = sum(ys) / n
    num = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys, strict=True))
    den_x = sum((x - mean_x) ** 2 for x in xs)
    den_y = sum((y - mean_y) ** 2 for y in ys)
    if den_x == 0 or den_y == 0:
        return 1.0 if xs == ys else 0.0
    return num / (den_x**0.5 * den_y**0.5)


def top_overlap(left: Sequence[str], right: Sequence[str], top: int) -> int:
    return len(set(left[:top]) & set(right[:top]))
