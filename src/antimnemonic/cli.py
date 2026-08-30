from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from shutil import which

import typer

from antimnemonic.config import AppConfig, load_config
from antimnemonic.export import (
    group_by_digit_index,
    histogram,
    mean,
    spearman_from_order,
    top_overlap,
    write_csv,
    write_json,
)
from antimnemonic.features import build_features
from antimnemonic.generator import generate
from antimnemonic.kenlm_compile import BuildBinaryMissing, compile_arpa
from antimnemonic.kenlm_train import tokenize_prose
from antimnemonic.paths import resolve_repo_path
from antimnemonic.scorer import CompositeScorer, contributions_match_total
from antimnemonic.types import FEATURE_NAMES

app = typer.Typer(
    no_args_is_help=True,
    help=(
        "Experimental heuristic ranker for hard-to-remember vanity plates. "
        "Higher score = predicted harder to remember. Not a validated cognitive test."
    ),
)


def _load(config: Path, kenlm_model: str | None) -> AppConfig:
    loaded = load_config(resolve_repo_path(config))
    if kenlm_model:
        return replace(loaded, kenlm_model_path=kenlm_model)
    return loaded


@app.command()
def rank(
    characters: str = typer.Option("ZQXJKVB8", help="Character set to permute."),
    top: int = typer.Option(100, help="How many rows to print. 0 prints all."),
    config: Path = typer.Option(Path("config/default.yaml"), help="YAML scoring config."),
    export: Path | None = typer.Option(None, help="Write full ranking CSV."),
    json_out: Path | None = typer.Option(None, "--json", help="Write full ranking JSON."),
    kenlm_model: str | None = typer.Option(None, help="Override kenlm.model_path."),
    group_digit: str = typer.Option("8", help="Digit whose index is summarized."),
) -> None:
    """Generate permutations, score them, and print the hardest-to-remember first."""
    loaded = _load(config, kenlm_model)
    scorer = CompositeScorer(loaded, build_features(loaded))
    candidates = generate(characters, duplicate_policy=loaded.duplicate_charset)
    ranked = scorer.rank(candidates)
    if export:
        write_csv(export, ranked)
    if json_out:
        write_json(json_out, ranked)

    show = ranked if top <= 0 else ranked[:top]
    header = ["Rank", "Candidate", "Score", *[name[:10] for name in FEATURE_NAMES]]
    typer.echo(" ".join(f"{col:<12}" for col in header))
    for index, item in enumerate(show, start=1):
        cells = [f"{index:<12}", f"{item.candidate:<12}", f"{item.total:<12.6f}"]
        cells.extend(f"{item.normalized[name]:<12.3f}" for name in FEATURE_NAMES)
        typer.echo("".join(cells))

    typer.echo("")
    typer.echo(f"candidates={len(ranked)} digest={loaded.digest[:12]} config={loaded.source_path}")
    typer.echo("histogram (score bins):")
    for lo, hi, count in histogram(ranked):
        typer.echo(f"  [{lo:.4f}, {hi:.4f}): {count}")

    grouped = group_by_digit_index(ranked, group_digit)
    typer.echo(f"mean score by index of {group_digit!r}:")
    for index in sorted(grouped):
        scores = [item.total for item in grouped[index]]
        label = "absent" if index < 0 else str(index)
        typer.echo(f"  {label}: n={len(scores)} mean={mean(scores):.6f}")


@app.command()
def explain(
    candidate: str,
    config: Path = typer.Option(Path("config/default.yaml"), help="YAML scoring config."),
    kenlm_model: str | None = typer.Option(None, help="Override kenlm.model_path."),
) -> None:
    """Explain one candidate using the same ScoreResult path as rank (no batch norms)."""
    loaded = _load(config, kenlm_model)
    scorer = CompositeScorer(loaded, build_features(loaded))
    result = scorer.score(candidate)
    if not contributions_match_total(result):
        raise typer.Exit(code=2)
    typer.echo(f"candidate: {result.candidate}")
    typer.echo(f"score:     {result.total:.6f}")
    typer.echo(f"digest:    {result.config_digest}")
    if result.model_ids:
        typer.echo(f"model:     {', '.join(result.model_ids)}")
    typer.echo(f"{'feature':<24} {'raw':>10} {'norm':>10} {'weight':>10} {'contrib':>10}  detail")
    for name in FEATURE_NAMES:
        flag = "" if result.available[name] else " (off)"
        typer.echo(
            f"{name + flag:<24} {result.raw[name]:10.4f} "
            f"{result.normalized[name]:10.4f} {result.weights[name]:10.4f} "
            f"{result.contributions[name]:10.4f}  {result.details[name]}"
        )
    typer.echo(
        "This is an experimental heuristic, not a validated measure of human memory."
    )


@app.command()
def compare(
    characters: str = typer.Option("ZQXJKVB8", help="Character set to permute."),
    left: Path = typer.Option(Path("config/baseline.yaml"), help="Baseline YAML."),
    right: Path = typer.Option(Path("config/default.yaml"), help="Comparison YAML."),
    top: int = typer.Option(100, help="Top-N overlap to report."),
) -> None:
    """Compare two configs: Spearman rank correlation and top-N overlap."""
    left_cfg = _load(left, None)
    right_cfg = _load(right, None)
    plates = generate(characters, duplicate_policy=left_cfg.duplicate_charset)
    left_scorer = CompositeScorer(left_cfg, build_features(left_cfg))
    right_scorer = CompositeScorer(right_cfg, build_features(right_cfg))
    left_order = [item.candidate for item in left_scorer.rank(plates)]
    right_order = [item.candidate for item in right_scorer.rank(plates)]
    rho = spearman_from_order(left_order, right_order)
    overlap = top_overlap(left_order, right_order, top)
    typer.echo(f"spearman={rho:.4f} top_{top}_overlap={overlap}/{top}")
    typer.echo(f"left_digest={left_cfg.digest[:12]} right_digest={right_cfg.digest[:12]}")


@app.command("train-lm")
def train_lm(
    text: Path = typer.Option(..., exists=True, readable=True, help="UTF-8 prose."),
    output: Path = typer.Option(Path("data/english_chars.txt"), help="Character-tokenized output."),
) -> None:
    """Tokenize prose for KenLM. Estimation still requires lmplz (Linux/CI)."""
    tokenized = tokenize_prose(text.read_text(encoding="utf-8"))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(tokenized, encoding="utf-8")
    line_count = tokenized.count("\n")
    typer.echo(f"wrote {output} lines={line_count}")
    lmplz = which("lmplz")
    if lmplz is None:
        typer.echo(
            "lmplz is not on PATH. Query/ranking does not need it — use "
            "data/kenlm_chars.arpa. Retrain with tools/build_char_lm.sh on Linux or CI."
        )
        return
    typer.echo(f"lmplz found at {lmplz}; run tools/build_char_lm.sh to write the ARPA.")


@app.command("compile-lm")
def compile_lm(
    arpa: Path = typer.Option(
        Path("data/kenlm_chars.arpa"),
        exists=True,
        readable=True,
        help="ARPA model to convert.",
    ),
    output: Path = typer.Option(Path("data/kenlm_chars.bin"), help="KenLM probing binary."),
) -> None:
    """ARPA to KenLM probing .bin. Speeds load; does not change scores."""
    try:
        compile_arpa(arpa, output)
    except BuildBinaryMissing:
        typer.echo(
            "build_binary is not on PATH. Query/ranking does not need it — use "
            "data/kenlm_chars.arpa. Convert with a pinned kenlm-ex 0.2.1 build on Linux/CI."
        )
        return
    typer.echo(f"wrote {output}")


def main() -> None:
    app()


if __name__ == "__main__":
    main()
