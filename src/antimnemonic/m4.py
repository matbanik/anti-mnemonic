from __future__ import annotations

import csv
import json
import random
import subprocess
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, TypedDict, cast

from antimnemonic.config import AppConfig, load_config
from antimnemonic.export import spearman_from_order
from antimnemonic.features import build_features
from antimnemonic.paths import repo_root, sha256_file
from antimnemonic.scorer import CompositeScorer

INSTRUCTION = (
    "Rank these 8-character strings from hardest to easiest to remember after a "
    "brief glance (vanity-plate / license-plate style). This is not a human study. "
    "Output JSON only. Use every string exactly once."
)
NAMED_PLATES = ("ZQXJKVB8", "Q8VXZBKJ", "ZQX8JKVB")
HEAD_PLATES = ("BQJ8VZKX", "ZB8QVKXJ", "ZBX8KQVJ")
SOURCE_LABELS = ("m1", "m2", "m1kenlm")
SEED_A = 20260830
SEED_B = 20260831
CONFIGS = (
    ("m1", "config/baseline.yaml"),
    ("m2", "config/default.yaml"),
    ("m1kenlm", "config/baseline-kenlm.yaml"),
)


class JudgeError(ValueError):
    """Invalid M4 panel, prompt, or judge payload."""


class HeadRanks(TypedDict):
    a: int
    b: int


class CompareResult(TypedDict):
    rho_ab: float
    stability: str
    vs: dict[str, float]
    heads: dict[str, HeadRanks]


def git_tracked_files(root: Path) -> set[str]:
    result = subprocess.run(
        ["git", "ls-files"],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    )
    return {line.strip().replace("\\", "/") for line in result.stdout.splitlines() if line.strip()}


def require_source_csvs(
    m1: Path,
    m2: Path,
    m1k: Path,
    *,
    tracked: set[str] | None = None,
    root: Path | None = None,
    allow_untracked: bool = False,
) -> dict[str, str]:
    paths = {"m1": m1, "m2": m2, "m1kenlm": m1k}
    missing = [str(path) for path in paths.values() if not path.is_file()]
    if missing:
        raise JudgeError(f"missing source CSV: {', '.join(missing)}")
    base = root or repo_root()
    tracked_set = git_tracked_files(base) if tracked is None else tracked
    hashes: dict[str, str] = {}
    untracked: list[str] = []
    for label, path in paths.items():
        hashes[label] = sha256_file(path)
        if allow_untracked:
            continue
        rel = _rel_posix(path, base)
        if rel not in tracked_set and path.name not in tracked_set:
            untracked.append(rel)
    if untracked:
        raise JudgeError(f"untracked source CSV: {', '.join(untracked)}")
    return hashes


def _rel_posix(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.name


def _top_candidates(path: Path, top_n: int) -> list[str]:
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if "candidate" not in (rows[0] if rows else {"candidate": ""}):
        raise JudgeError(f"{path} has no candidate column")
    return [row["candidate"] for row in rows[:top_n]]


def build_panel(
    m1: Path,
    m2: Path,
    m1k: Path,
    *,
    top_n: int = 20,
) -> list[tuple[str, str]]:
    ordered: list[tuple[str, str]] = []
    seen: set[str] = set()
    for source, path in (("m1", m1), ("m2", m2), ("m1kenlm", m1k)):
        for candidate in _top_candidates(path, top_n):
            if candidate in seen:
                continue
            seen.add(candidate)
            ordered.append((candidate, source))
    for candidate in NAMED_PLATES:
        if candidate in seen:
            continue
        seen.add(candidate)
        ordered.append((candidate, "named"))
    return ordered


def write_panel_csv(path: Path, rows: Sequence[tuple[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["candidate", "source"])
        writer.writeheader()
        for candidate, source in rows:
            writer.writerow({"candidate": candidate, "source": source})


def read_panel_csv(path: Path) -> list[tuple[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows or list(rows[0].keys()) != ["candidate", "source"]:
        raise JudgeError("panel CSV must have columns candidate,source only")
    return [(row["candidate"], row["source"]) for row in rows]


def build_prompt(candidates: Sequence[str], *, seed: int) -> str:
    shuffled = list(candidates)
    random.Random(seed).shuffle(shuffled)
    return INSTRUCTION + "\n\n" + "\n".join(shuffled) + "\n"


def parse_judge_json(payload: Mapping[str, Any], expected: Sequence[str]) -> list[str]:
    ordered_raw = payload.get("ordered")
    if not isinstance(ordered_raw, list):
        raise JudgeError("judge JSON missing ordered list")
    got: list[str] = []
    for raw_item in cast(list[object], ordered_raw):
        if not isinstance(raw_item, dict) or "candidate" not in raw_item:
            raise JudgeError("ordered entries must have candidate")
        entry = cast(dict[str, Any], raw_item)
        got.append(str(entry["candidate"]))
    expected_set = set(expected)
    if len(got) != len(expected) or set(got) != expected_set or len(set(got)) != len(got):
        raise JudgeError("judge JSON is not a permutation of the panel")
    return got


def parse_judge_text(text: str, expected: Sequence[str]) -> tuple[dict[str, Any], list[str]]:
    payload = _loads_json(text)
    return payload, parse_judge_json(payload, expected)


def _loads_json(text: str) -> dict[str, Any]:
    stripped = text.strip()
    try:
        loaded = json.loads(stripped)
    except json.JSONDecodeError:
        start = stripped.find("{")
        end = stripped.rfind("}")
        if start < 0 or end <= start:
            raise JudgeError("judge output is not JSON") from None
        loaded = json.loads(stripped[start : end + 1])
    if not isinstance(loaded, dict):
        raise JudgeError("judge JSON must be an object")
    return cast(dict[str, Any], loaded)


def ranks_from_order(ranked: Sequence[str], panel: Sequence[str]) -> dict[str, int]:
    index = {name: i for i, name in enumerate(ranked, start=1)}
    missing = [name for name in panel if name not in index]
    if missing:
        raise JudgeError(f"missing panel plates in ranking: {', '.join(missing)}")
    return {name: index[name] for name in panel}


def stability_label(rho: float) -> str:
    magnitude = abs(rho)
    if magnitude < 0.30:
        return "unstable — discuss, do not treat as a signal"
    if magnitude < 0.60:
        return "weak — report, do not change YAML"
    return "stable enough to discuss vs heuristics"


def score_panel(candidates: Sequence[str], config: AppConfig) -> list[str]:
    scorer = CompositeScorer(config, build_features(config))
    ranked = [item.candidate for item in scorer.rank(list(candidates))]
    ranks_from_order(ranked, candidates)
    return ranked


def heuristic_rank_table(
    candidates: Sequence[str],
    *,
    configs: Sequence[tuple[str, str]] = CONFIGS,
) -> list[dict[str, str | int | float]]:
    orders: dict[str, list[str]] = {}
    scores: dict[str, dict[str, float]] = {}
    for label, relative in configs:
        loaded = load_config(relative)
        scorer = CompositeScorer(loaded, build_features(loaded))
        ranked_items = scorer.rank(list(candidates))
        order = [item.candidate for item in ranked_items]
        ranks_from_order(order, candidates)
        orders[label] = order
        score_map = {item.candidate: item.total for item in ranked_items}
        scores[label] = score_map
    rows: list[dict[str, str | int | float]] = []
    for candidate in candidates:
        row: dict[str, str | int | float] = {"candidate": candidate}
        for label, _relative in configs:
            row[f"rank_{label}"] = orders[label].index(candidate) + 1
            row[f"score_{label}"] = scores[label][candidate]
        rows.append(row)
    return rows


def compare_orders(
    llm_a: Sequence[str],
    llm_b: Sequence[str],
    heuristic: Mapping[str, Sequence[str]],
) -> CompareResult:
    panel = list(llm_a)
    ranks_from_order(list(llm_b), panel)
    rho_ab = spearman_from_order(list(llm_a), list(llm_b))
    heads: dict[str, HeadRanks] = {}
    for name in HEAD_PLATES:
        heads[name] = {
            "a": list(llm_a).index(name) + 1,
            "b": list(llm_b).index(name) + 1,
        }
    vs: dict[str, float] = {}
    for label, order in heuristic.items():
        restricted = [name for name in order if name in set(panel)]
        ranks_from_order(restricted, panel)
        vs[label] = spearman_from_order(list(llm_a), restricted)
        vs[f"{label}_b"] = spearman_from_order(list(llm_b), restricted)
    return {
        "rho_ab": rho_ab,
        "stability": stability_label(rho_ab),
        "vs": vs,
        "heads": heads,
    }
