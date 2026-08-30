from __future__ import annotations

import subprocess
from pathlib import Path
from shutil import which


class BuildBinaryMissing(RuntimeError):
    """KenLM build_binary is not on PATH."""


def compile_arpa(arpa: Path, dest: Path, *, structure: str = "probing") -> Path:
    """Convert ARPA to a KenLM mmap binary. Does not change query scores."""
    binary = which("build_binary")
    if binary is None:
        raise BuildBinaryMissing("build_binary is not on PATH")
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [binary, structure, str(arpa), str(dest)],
        check=True,
    )
    return dest
