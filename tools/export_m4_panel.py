from __future__ import annotations

import argparse
import json

from antimnemonic.m4 import (
    build_panel,
    require_source_csvs,
    write_panel_csv,
)
from antimnemonic.paths import repo_root, sha256_file


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the M4 judge panel CSV.")
    parser.add_argument("--allow-untracked", action="store_true")
    args = parser.parse_args()
    root = repo_root()
    m1 = root / "docs" / "experiment-m1-top100.csv"
    m2 = root / "docs" / "experiment-m2-top100.csv"
    m1k = root / "docs" / "experiment-m1-kenlm-top100.csv"
    hashes = require_source_csvs(m1, m2, m1k, allow_untracked=args.allow_untracked)
    rows = build_panel(m1, m2, m1k)
    panel = root / "docs" / "experiment-m4-panel.csv"
    write_panel_csv(panel, rows)
    manifest = {
        "n": len(rows),
        "allow_untracked": args.allow_untracked,
        "source_sha256": hashes,
        "panel_sha256": sha256_file(panel),
        "panel": "docs/experiment-m4-panel.csv",
    }
    dest = root / "docs" / "experiment-m4" / "panel-manifest.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {panel} n={len(rows)}")


if __name__ == "__main__":
    main()
