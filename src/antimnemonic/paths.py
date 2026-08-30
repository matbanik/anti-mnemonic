from __future__ import annotations

import hashlib
from pathlib import Path


def repo_root() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "pyproject.toml").exists():
            return parent
    return Path.cwd()


def resolve_repo_path(relative: str | Path) -> Path:
    path = Path(relative)
    if path.is_absolute():
        return path
    return repo_root() / path


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()
