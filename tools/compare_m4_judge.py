from __future__ import annotations

import csv
import json
from pathlib import Path

from antimnemonic.m4 import (
    HEAD_PLATES,
    compare_orders,
    parse_judge_text,
    read_panel_csv,
)
from antimnemonic.paths import repo_root, sha256_file


def _order_from_raw(path: Path, expected: list[str]) -> tuple[list[str], dict[str, object]]:
    payload, order = parse_judge_text(path.read_text(encoding="utf-8"), expected)
    return order, dict(payload)


def _heuristic_orders(path: Path) -> dict[str, list[str]]:
    rows = list(csv.DictReader(path.open(encoding="utf-8", newline="")))
    orders: dict[str, list[str]] = {}
    for label in ("m1", "m2", "m1kenlm"):
        ranked = sorted(rows, key=lambda row: int(row[f"rank_{label}"]))
        orders[label] = [row["candidate"] for row in ranked]
    return orders


def main() -> None:
    root = repo_root()
    m4 = root / "docs" / "experiment-m4"
    panel = read_panel_csv(root / "docs" / "experiment-m4-panel.csv")
    expected = [name for name, _source in panel]
    order_a, _payload_a = _order_from_raw(m4 / "run-a-raw.json", expected)
    order_b, _payload_b = _order_from_raw(m4 / "run-b-raw.json", expected)
    heuristic = _heuristic_orders(m4 / "heuristic-ranks.csv")
    summary = compare_orders(order_a, order_b, heuristic)
    payload: dict[str, object] = {
        "rho_ab": summary["rho_ab"],
        "stability": summary["stability"],
        "vs": summary["vs"],
        "heads": summary["heads"],
        "run_a_sha256": sha256_file(m4 / "run-a-raw.json"),
        "run_b_sha256": sha256_file(m4 / "run-b-raw.json"),
    }
    (m4 / "compare.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"rho_ab": summary["rho_ab"], "stability": summary["stability"]}, indent=2))
    heads = summary["heads"]
    for name in HEAD_PLATES:
        print(name, heads[name])


if __name__ == "__main__":
    main()
