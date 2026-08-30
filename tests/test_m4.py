from __future__ import annotations

from math import isclose
from pathlib import Path

import pytest

from antimnemonic.export import spearman_from_order
from antimnemonic.m4 import (
    INSTRUCTION,
    JudgeError,
    build_panel,
    build_prompt,
    parse_judge_json,
    ranks_from_order,
    require_source_csvs,
    stability_label,
    write_panel_csv,
)


def _top_csv(path: Path, names: list[str]) -> Path:
    path.write_text(
        "rank,candidate,score\n"
        + "".join(f"{i},{name},0.5\n" for i, name in enumerate(names, start=1)),
        encoding="utf-8",
    )
    return path


def test_build_panel_unions_top20_and_named(tmp_path: Path) -> None:
    m1 = _top_csv(tmp_path / "m1.csv", [f"M1PLATE{i:02d}" for i in range(20)])
    m2 = _top_csv(tmp_path / "m2.csv", [f"M2PLATE{i:02d}" for i in range(20)])
    m1k = _top_csv(tmp_path / "m1k.csv", [f"K1PLATE{i:02d}" for i in range(20)])
    rows = build_panel(m1, m2, m1k, top_n=20)
    candidates = [row[0] for row in rows]
    assert len(candidates) == 63
    assert len(set(candidates)) == 63
    assert "ZQXJKVB8" in candidates
    assert "Q8VXZBKJ" in candidates
    assert "ZQX8JKVB" in candidates
    sources = {name: source for name, source in rows}
    assert sources["M1PLATE00"] == "m1"
    assert sources["M2PLATE00"] == "m2"
    assert sources["K1PLATE00"] == "m1kenlm"
    assert sources["ZQXJKVB8"] == "named"


def test_write_panel_csv_has_no_score_column(tmp_path: Path) -> None:
    dest = tmp_path / "panel.csv"
    write_panel_csv(dest, [("AAAAAA8A", "m1"), ("BBBBBB8B", "named")])
    text = dest.read_text(encoding="utf-8")
    assert text.splitlines()[0] == "candidate,source"
    assert "score" not in text


def test_require_source_csvs_refuses_untracked(tmp_path: Path) -> None:
    m1 = _top_csv(tmp_path / "m1.csv", ["AAAAAAAA"])
    m2 = _top_csv(tmp_path / "m2.csv", ["BBBBBBBB"])
    m1k = _top_csv(tmp_path / "m1k.csv", ["CCCCCCCC"])
    with pytest.raises(JudgeError, match="untracked"):
        require_source_csvs(
            m1,
            m2,
            m1k,
            tracked=set(),
        )


def test_require_source_csvs_refuses_missing(tmp_path: Path) -> None:
    m1 = _top_csv(tmp_path / "m1.csv", ["AAAAAAAA"])
    with pytest.raises(JudgeError, match="missing"):
        require_source_csvs(
            m1,
            tmp_path / "no-m2.csv",
            tmp_path / "no-m1k.csv",
            tracked={"m1.csv"},
        )


def test_build_prompt_is_instruction_plus_shuffled_lines_only() -> None:
    plates = ["ZB8QVKXJ", "BQJ8VZKX", "ZBX8KQVJ"]
    prompt = build_prompt(plates, seed=20260830)
    lines = prompt.splitlines()
    assert lines[0] == INSTRUCTION
    assert lines[1] == ""
    assert sorted(lines[2:]) == sorted(plates)
    assert len(lines[2:]) == 3
    lower = prompt.lower()
    for token in (
        "0.885567",
        "0.835979",
        "1.018454",
        "linguistic_rarity",
        "m1kenlm",
        "baseline.yaml",
        "score",
    ):
        assert token.lower() not in lower


def test_parse_judge_json_rejects_incomplete_permutation() -> None:
    expected = ["AAA8AAAA", "BBB8BBBB", "CCC8CCCC"]
    payload = {
        "model": "claude-fable-5-thinking-high",
        "ordered": [
            {"candidate": "AAA8AAAA", "reason": "x"},
            {"candidate": "BBB8BBBB", "reason": "y"},
        ],
        "caveat": "LLM proxy, not human recall",
    }
    with pytest.raises(JudgeError, match="permutation"):
        parse_judge_json(payload, expected)


def test_parse_judge_json_accepts_full_permutation() -> None:
    expected = ["AAA8AAAA", "BBB8BBBB"]
    payload = {
        "model": "claude-fable-5-thinking-high",
        "ordered": [
            {"candidate": "BBB8BBBB", "reason": "y"},
            {"candidate": "AAA8AAAA", "reason": "x"},
        ],
        "caveat": "LLM proxy, not human recall",
    }
    assert parse_judge_json(payload, expected) == ["BBB8BBBB", "AAA8AAAA"]


def test_stability_label_bands_are_preregistered() -> None:
    assert stability_label(0.29) == "unstable — discuss, do not treat as a signal"
    assert stability_label(-0.29) == "unstable — discuss, do not treat as a signal"
    assert stability_label(0.30) == "weak — report, do not change YAML"
    assert stability_label(0.59) == "weak — report, do not change YAML"
    assert stability_label(0.60) == "stable enough to discuss vs heuristics"
    assert stability_label(-0.90) == "stable enough to discuss vs heuristics"


def test_ranks_from_order_fails_closed_on_missing_plate() -> None:
    with pytest.raises(JudgeError, match="missing"):
        ranks_from_order(["AAA8AAAA"], ["AAA8AAAA", "BBB8BBBB"])


def test_spearman_on_restricted_panel() -> None:
    left = ["AAA8AAAA", "BBB8BBBB", "CCC8CCCC"]
    right = ["CCC8CCCC", "BBB8BBBB", "AAA8AAAA"]
    assert isclose(spearman_from_order(left, right), -1.0)
