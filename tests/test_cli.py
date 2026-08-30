from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from antimnemonic.cli import app
from antimnemonic.paths import repo_root

runner = CliRunner()


def test_explain_prints_score_and_caveat() -> None:
    result = runner.invoke(
        app,
        [
            "explain",
            "Q8VXZBKJ",
            "--config",
            str(repo_root() / "config" / "default.yaml"),
        ],
    )
    assert result.exit_code == 0, result.output
    assert "Q8VXZBKJ" in result.output
    assert "score:" in result.output
    assert "model:" in result.output
    assert "sha256=" in result.output
    assert "character_rarity" in result.output
    assert "not a validated measure" in result.output


def test_rank_top_and_export(tmp_path: Path) -> None:
    csv_path = tmp_path / "out.csv"
    result = runner.invoke(
        app,
        [
            "rank",
            "--characters",
            "AB8",
            "--top",
            "3",
            "--config",
            str(repo_root() / "config" / "baseline.yaml"),
            "--export",
            str(csv_path),
        ],
    )
    assert result.exit_code == 0, result.output
    assert "candidates=6" in result.output
    text = csv_path.read_text(encoding="utf-8")
    assert text.splitlines()[0].startswith("rank,candidate,score")
    assert "model_sha256" in text.splitlines()[0]
    assert len(text.splitlines()) == 7
