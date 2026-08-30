from __future__ import annotations

import csv

from antimnemonic.m4 import heuristic_rank_table, read_panel_csv
from antimnemonic.paths import repo_root


def main() -> None:
    root = repo_root()
    panel = read_panel_csv(root / "docs" / "experiment-m4-panel.csv")
    candidates = [name for name, _source in panel]
    rows = heuristic_rank_table(candidates)
    dest = root / "docs" / "experiment-m4" / "heuristic-ranks.csv"
    dest.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0].keys()) if rows else ["candidate"]
    with dest.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {dest} n={len(rows)}")


if __name__ == "__main__":
    main()
