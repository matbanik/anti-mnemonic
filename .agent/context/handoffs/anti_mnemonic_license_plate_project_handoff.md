# Anti-Mnemonic License Plate Ranker — Project Handoff

## Goal

Build a small local tool that ranks candidate New York vanity-license-plate strings by how difficult they are likely to be for a human to remember after brief exposure.

The initial character set discussed is:

`Z Q X J K V B 8`

The tool should generate all 8! = 40,320 permutations and rank them from least memorable to most memorable.

This is an experimental heuristic tool, not a validated cognitive test.

## Core Idea

Rare characters alone do not guarantee poor memorability. A sequence can become easier to remember because it accidentally forms:

- a pronounceable chunk
- a familiar abbreviation
- a common bigram/trigram
- a repeated or symmetric pattern
- a visually distinctive pattern
- a keyboard pattern
- a meaningful number/letter association
- convenient chunks such as `XXX-XXXX`

The scorer should therefore combine several independent features.

## Proposed Architecture

### 1. Candidate generator

Generate every permutation of the supplied characters.

For the initial set:

```text
ZQXJKVB8
```

there are exactly 40,320 candidates.

Allow arbitrary user-supplied character sets later.

### 2. Language-frequency / sequence-likelihood score

Use an n-gram language model to estimate how English-like each sequence is.

KenLM is a good lightweight choice.

Lower probability should generally mean lower linguistic familiarity and therefore potentially lower memorability.

Important: ordinary word-level KenLM models are not ideal for strings such as license plates. Prefer a character-level n-gram model trained on English text, or transform the corpus so individual characters are modeled as tokens.

### 3. Character-frequency score

Penalize characters that are common in written English.

The deliberately uncommon letters selected during the discussion were approximately:

1. Z
2. Q
3. X
4. J
5. K
6. V
7. B

Digit `8` was selected as an experimental candidate for an uncommon digit in ordinary prose. This should be treated as a hypothesis rather than an established universal statistic.

Make frequency tables configurable so corpus-derived measurements can replace assumptions.

### 4. Bigram and trigram familiarity

Measure whether adjacent characters resemble familiar English sequences.

Examples of things that should increase memorability:

- common English letter pairs
- recognizable initials
- abbreviations
- accidental short words
- familiar alphanumeric constructions

Use corpus frequencies where possible.

### 5. Pronounceability

Estimate whether humans could turn a sequence into something speech-like.

Sequences that can be pronounced or mentally verbalized easily should receive a memorability boost.

Possible implementations:

- heuristic consonant/vowel patterns
- character n-gram likelihood
- phonotactic model
- optional transformer/LLM secondary scorer

### 6. Repetition and symmetry

Detect:

- repeated characters
- mirrored sections
- alternating patterns
- repeated sub-sequences
- visually balanced arrangements

These generally create memory hooks and should reduce the anti-mnemonic score.

The initial character set has unique symbols, but this module should still exist for future searches.

### 7. Digit-position feature

Test whether `8` is more memorable at:

- beginning
- end
- center
- near-center

Do not hard-code the assumption that the middle is least memorable. Make this a feature whose weight can later be calibrated using human tests.

### 8. Keyboard-layout patterns

Detect physical keyboard relationships such as adjacent keys, rows, shapes, or simple finger movements.

A sequence that traces a recognizable keyboard path may be easier to remember.

Support QWERTY initially.

### 9. Visual similarity

Optionally score visually confusable characters and glyph relationships.

Examples:

- B / 8
- O / 0
- I / 1
- Z / 2

This is interesting because visual confusion could either hurt exact recall or create an association that improves recall. Keep this feature independently weighted.

## Composite Score

Implement normalized feature scores and configurable weights.

Example:

```text
anti_mnemonic_score =
    w1 * linguistic_rarity
  + w2 * character_rarity
  + w3 * ngram_rarity
  + w4 * unpronounceability
  + w5 * pattern_absence
  + w6 * keyboard_irregularity
  + w7 * digit_position_effect
  + w8 * visual_confusability
```

Higher score = predicted to be harder to remember.

Do not bury weights in source code. Put them in YAML or JSON configuration.

## Recommended Tech Stack

- Python 3.12+
- itertools for permutation generation
- pandas or standard Python for ranking/export
- KenLM for fast n-gram scoring
- optional word-frequency/corpus package
- pytest
- argparse or Typer for CLI
- YAML/JSON configuration

No special AI harness is required.

## KenLM Local Setup

KenLM is a conventional native library/model, not an LM Studio model.

Recommended Windows setup:

- Windows 11
- WSL2
- Ubuntu
- Python virtual environment

Install the native build dependencies required by KenLM, build/install KenLM, and install its Python bindings.

The program should load a character-level KenLM model and score candidates locally.

LM Studio is unnecessary for the baseline implementation because KenLM is not a transformer served through an OpenAI-compatible inference endpoint.

## NVIDIA RTX 5080

Do not optimize the initial KenLM implementation for GPU.

40,320 extremely short sequences are trivial for a modern CPU.

The RTX 5080 becomes useful if the project later adds:

- transformer language models
- embeddings
- neural character models
- large-scale synthetic testing
- millions/billions of candidates

Keep the scoring interface abstract enough that a CUDA/PyTorch scorer can be added later.

## Suggested Repository Layout

```text
anti-mnemonic/
├── README.md
├── pyproject.toml
├── config/
│   └── default.yaml
├── data/
│   ├── character_frequency.csv
│   └── ngram_frequency.csv
├── models/
│   └── README.md
├── src/
│   └── antimnemonic/
│       ├── __init__.py
│       ├── cli.py
│       ├── generator.py
│       ├── scorer.py
│       └── features/
│           ├── character_frequency.py
│           ├── kenlm_score.py
│           ├── ngrams.py
│           ├── pronounceability.py
│           ├── patterns.py
│           ├── keyboard.py
│           ├── digit_position.py
│           └── visual.py
├── tests/
└── output/
```

## CLI Target

Example:

```bash
antimnemonic rank --characters ZQXJKVB8 --top 100
```

Output something like:

```text
Rank  Candidate  Score  Linguistic  Ngram  Pattern  Keyboard  ...
1     Q8VX...    0.xxx  ...
2     ...
```

Also support:

```bash
antimnemonic explain Q8VXZBKJ
```

This should explain why a particular sequence received its score.

Export results to CSV and JSON.

## Development Milestones

### Milestone 1 — Deterministic baseline

Implement:

- permutation generation
- basic English character frequencies
- digit position
- repeated/symmetric pattern detection
- simple keyboard adjacency
- CSV output

Rank all 40,320 candidates.

### Milestone 2 — Corpus scoring

Add:

- character-level n-gram frequencies
- KenLM integration
- bigram/trigram scoring
- configurable weights

Compare rankings with the deterministic baseline.

### Milestone 3 — Cognitive heuristics

Add:

- pronounceability
- visual similarity
- chunk detection
- abbreviation/word detection

Produce an explanation for every score.

### Milestone 4 — Model-assisted validation

Take perhaps the top/bottom 50–100 candidates and use one or more language models as secondary judges.

Do not allow an LLM to replace the deterministic scorer. Use it as another signal.

### Milestone 5 — Human validation

This is the important scientific step.

Build a tiny experiment:

1. briefly display a candidate plate
2. hide it
3. introduce a distraction/delay
4. ask the participant to reproduce it
5. record exact recall, character errors, position errors, and response latency

Randomize candidates and presentation order.

Use the resulting observations to fit or tune feature weights.

At that point the project moves from an interesting heuristic toward an empirically calibrated anti-memorability model.

## Key Research Question

The project should distinguish:

> “This string is statistically unusual in English.”

from:

> “A human has difficulty remembering this string.”

Those are related but not equivalent.

The eventual human-recall dataset is therefore more valuable than simply finding the lowest-probability sequence under a language model.

## Initial Experiment

Start with:

```text
Z Q X J K V B 8
```

Generate all 40,320 permutations.

Produce:

- top 100 predicted least memorable
- bottom 100 predicted most memorable
- feature breakdown for each
- score distribution
- ranking grouped by position of `8`

The result should tell us whether candidates such as:

```text
ZQX8JKVB
Q8VXZBKJ
```

actually survive systematic scoring or whether another permutation is predicted to be substantially harder to remember.

## Important Caveat

The earlier choice of rare letters and `8` should not be treated as proven ground truth. A later version should derive character and digit frequencies from large corpora and, more importantly, validate the final ranking against actual human recall.
