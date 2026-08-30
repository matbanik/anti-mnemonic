# Anti-Mnemonic

<p align="center">
  <img src="docs/readme-logo.svg" alt="Anti-Mnemonic logo: plate ZBX8KQVJ" width="420">
</p>

*The plate above, `ZBX8KQVJ`, is the hardest-to-remember plate in the M1+KenLM mix — according to our scoring rules, not according to any test on real people.*

Anti-Mnemonic is a small command-line program that runs on your own computer. You give it eight characters — `Z Q X J K V B 8` — and it tries every possible order of them. That is 8! = 40,320 different plates. Then it gives each plate a score. A **higher score means the program predicts the plate would be harder to remember** after a quick look.

One honest warning before anything else: **this is a heuristic — a set of educated guesses — not a real memory test.** Nobody has checked these scores against what human brains actually remember. The program only measures things like "these letters are rare" or "this is hard to say out loud," which are *probably* related to memory, but we do not claim to know what brains do.

## Setup

You need Python 3.12 or 3.13 and [`uv`](https://docs.astral.sh/uv/).

```bash
uv sync --group dev
uv run pytest
uv run ruff check src tests
uv run pyright
```

## Try it

```bash
uv run antimnemonic rank --characters ZQXJKVB8 --top 100 --config config/baseline.yaml
uv run antimnemonic explain Q8VXZBKJ
uv run antimnemonic compare --left config/baseline.yaml --right config/default.yaml
```

- `rank` scores all 40,320 plates and shows the top of the list.
- `explain` shows exactly why one plate got its score.
- `compare` shows how two scoring recipes disagree.

## How a plate gets judged

![How Anti-Mnemonic scores a plate](docs/system-diagram.svg)

Think of a panel of judges. Each judge looks at the plate and votes on one thing:

- **Rare letters** — Z, Q, X, and J barely show up in English words.
- **No pretty patterns** — no repeats, runs, or tidy shapes to grab onto.
- **Awkward keyboard hops** — typing it makes your fingers jump around.
- **Where the 8 sits** — a digit buried in the middle is easier to lose.
- **Hard to say** — if you can't pronounce it, you can't repeat it to yourself.
- **Look-alike glyphs** — characters that resemble each other blur together.
- **KenLM** — see the next section.

Each judge's vote is scaled to a fixed range between 0 and 1 using bounds written down ahead of time — never by comparing plates within one batch, so a plate's score means the same thing every run. Each vote is then multiplied by a weight from a YAML config file (no weights hide in the code). Everything about one plate — raw values, scaled values, weights, contributions — lives in a single `ScoreResult` object, and `rank`, `explain`, and export all read from that same object. That is why `explain` always agrees with the ranking.

```mermaid
flowchart LR
    A["Character set<br/><b>ZQXJKVB8</b>"] --> B["<b>40,320</b><br/>permutations"]
    B --> F["Feature judges<br/>char rarity · patterns<br/>keyboard · digit place<br/>n-grams · KenLM<br/>unpronounceable · looks"]
    F --> S["<b>ScoreResult</b><br/>fixed bounds"]
    Y["YAML weights"] --> S
    S --> C["rank ↑<br/>explain<br/>export CSV / JSON"]
```

Two recipes ship with the project:

- `config/baseline.yaml` — the Milestone 1 mix: character rarity, patterns, keyboard, digit position.
- `config/default.yaml` — adds n-gram rarity, KenLM `linguistic_rarity`, pronounceability, and visual confusability.

## The KenLM judge (and thanks, Ken)

[KenLM](https://kheafield.com/code/kenlm/) is a small, fast language model written by **Kenneth Heafield** — thank you, Ken. A language model is a program that has read a lot of English and can guess how much a string of letters "looks like English."

We feed KenLM each plate as space-separated characters, like `Z B X 8 K Q V J`. If KenLM thinks the plate looks very *unlike* English, that judge votes "harder to remember." KenLM knows about English text, not about human memory — it is one voice on the panel, not the truth.

We query KenLM through [`kenlm-ex`](https://pypi.org/project/kenlm-ex/) (import name `kenlm`, licensed LGPL-2.1-or-later). Windows setup notes: [docs/kenlm-windows.md](docs/kenlm-windows.md). Model files: [models/README.md](models/README.md).

## Experiments so far

- [docs/experiment-m1.md](docs/experiment-m1.md) — the baseline ranking of all 40,320 plates.
- [docs/experiment-m2.md](docs/experiment-m2.md) — the default recipe with KenLM added.
- [docs/experiment-m1-kenlm.md](docs/experiment-m1-kenlm.md) — the baseline mix plus the KenLM judge.
- [docs/experiment-m4.md](docs/experiment-m4.md) — a blinded second opinion on a sample of plates.

## License

This CLI is MIT licensed — see [LICENSE](LICENSE). KenLM / `kenlm-ex` is a separately licensed library under LGPL-2.1-or-later.
