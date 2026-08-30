#!/usr/bin/env python3
"""Estimate a character-token ARPA for KenLM query.

Prefers KenLM lmplz when it is on PATH. Otherwise uses interpolated
modified Kneser-Ney in antimnemonic.arpa_estimate (lmplz --discount_fallback
class). Query is always KenLM.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path

from antimnemonic.arpa_estimate import estimate_arpa, tokenize_lines
from antimnemonic.paths import repo_root


def main() -> None:
    root = repo_root()
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=root / "data" / "english_chars.txt")
    parser.add_argument("--output", type=Path, default=root / "data" / "kenlm_chars.arpa")
    parser.add_argument("--order", type=int, default=5)
    args = parser.parse_args()
    lmplz = shutil.which("lmplz")
    if lmplz:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.input.open("r", encoding="utf-8") as stdin, args.output.open(
            "w", encoding="utf-8", newline="\n"
        ) as stdout:
            subprocess.run(
                [lmplz, "-o", str(args.order), "--discount_fallback"],
                check=True,
                stdin=stdin,
                stdout=stdout,
            )
        print(f"wrote {args.output} via {lmplz}")
        return
    text = args.input.read_text(encoding="utf-8")
    sentences = tokenize_lines(text.splitlines())
    arpa = estimate_arpa(sentences, order=args.order)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(arpa.encode("utf-8"))
    print(f"wrote {args.output} via antimnemonic.arpa_estimate (lmplz not on PATH)")


if __name__ == "__main__":
    main()
