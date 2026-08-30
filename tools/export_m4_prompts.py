from __future__ import annotations

from antimnemonic.m4 import SEED_A, SEED_B, build_prompt, read_panel_csv
from antimnemonic.paths import repo_root, sha256_file


def main() -> None:
    root = repo_root()
    panel = read_panel_csv(root / "docs" / "experiment-m4-panel.csv")
    candidates = [name for name, _source in panel]
    out_dir = root / "docs" / "experiment-m4"
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, seed in (("run-a", SEED_A), ("run-b", SEED_B)):
        prompt = build_prompt(candidates, seed=seed)
        path = out_dir / f"{name}-seed{seed}-prompt.txt"
        path.write_text(prompt, encoding="utf-8")
        print(f"wrote {path} sha256={sha256_file(path)}")


if __name__ == "__main__":
    main()
