# Anti-Mnemonic

Experimental local CLI that ranks vanity-license-plate strings by how hard they are *predicted* to be to remember after a brief look.

**This is a heuristic, not a validated cognitive test.** A high score means the configured features think the string is unusual, unpronounceable, or patternless. That is related to human recall but is not the same thing. Character set `Z Q X J K V B 8` was chosen as a hypothesis, not as proven ground truth.

Higher score = predicted harder to remember.

## Requirements

- Python 3.12+
- [`uv`](https://docs.astral.sh/uv/)

```bash
uv sync --group dev
uv run pytest
uv run ruff check src tests
uv run pyright
```

## Rank the default experiment

```bash
uv run antimnemonic rank --characters ZQXJKVB8 --top 100 --config config/baseline.yaml --export output/m1.csv --json output/m1.json
uv run antimnemonic explain Q8VXZBKJ
uv run antimnemonic compare --left config/baseline.yaml --right config/default.yaml
```

`config/baseline.yaml` is the Milestone 1 deterministic mix (character rarity, patterns, keyboard, digit position). `config/default.yaml` adds n-gram rarity, pronounceability, and visual confusability. KenLM (`linguistic_rarity`) stays at weight 0 until you install the extra and point `kenlm.model_path` at a character-level model. See [models/README.md](models/README.md).

See [docs/experiment-m1.md](docs/experiment-m1.md) for the 40,320-permutation baseline ranking, including `ZQX8JKVB` / `Q8VXZBKJ` ranks.

## Scoring contract

Every candidate produces one `ScoreResult`: raw values, fixed-bound normalized values in `[0, 1]`, weights, contributions, and a config digest. Rank, CSV/JSON export, and `explain` all use that object. Normalization is **never** min-max over the ranking batch, so explaining one plate reproduces its ranked score.

Weights live only in YAML. Character rarity is constant across permutations of the same multiset; it still appears in explanations and matters when comparing different character sets.

Optional KenLM bindings are [`kenlm-ex`](https://pypi.org/project/kenlm-ex/) (`LGPL-2.1-or-later`), imported as `kenlm`.

## License

MIT. See [LICENSE](LICENSE).
