from __future__ import annotations

from pathlib import Path
from subprocess import CompletedProcess

import pytest
from typer.testing import CliRunner

from antimnemonic.cli import app
from antimnemonic.paths import repo_root

runner = CliRunner()
FIXTURE_ARPA = repo_root() / "tests" / "fixtures" / "char_tiny.arpa"


def test_compile_lm_without_build_binary_does_not_fail(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    def missing(_name: str) -> None:
        return None

    monkeypatch.setattr("antimnemonic.kenlm_compile.which", missing)
    dest = tmp_path / "chars.bin"
    result = runner.invoke(
        app,
        [
            "compile-lm",
            "--arpa",
            str(FIXTURE_ARPA),
            "--output",
            str(dest),
        ],
    )
    assert result.exit_code == 0, result.output
    assert "build_binary" in result.output
    assert "does not need" in result.output
    assert dest.exists() is False


def test_compile_lm_invokes_probing_build_binary(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    fake = tmp_path / "build_binary"
    fake.write_text("", encoding="utf-8")
    dest = tmp_path / "chars.bin"
    recorded: list[list[str]] = []

    def fake_run(cmd: list[str], *, check: bool) -> CompletedProcess[str]:
        recorded.append(cmd)
        dest.write_bytes(b"KLM\x00")
        return CompletedProcess(cmd, 0)

    def which_build_binary(name: str) -> str | None:
        return str(fake) if name == "build_binary" else None

    monkeypatch.setattr("antimnemonic.kenlm_compile.which", which_build_binary)
    monkeypatch.setattr("antimnemonic.kenlm_compile.subprocess.run", fake_run)
    result = runner.invoke(
        app,
        [
            "compile-lm",
            "--arpa",
            str(FIXTURE_ARPA),
            "--output",
            str(dest),
        ],
    )
    assert result.exit_code == 0, result.output
    assert recorded, result.output
    assert recorded[0][0] == str(fake)
    assert "probing" in recorded[0]
    assert str(FIXTURE_ARPA) in recorded[0]
    assert str(dest) in recorded[0]
    assert dest.is_file()
