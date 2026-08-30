# Contributing

Thanks for contributing to Anti-Mnemonic — a small experimental CLI for ranking vanity-license-plate strings by predicted memorability. It is a heuristic, not a cognitive test.

- **Code of Conduct:** [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- **Security:** [SECURITY.md](SECURITY.md)
- **Agent guide:** [AGENTS.md](AGENTS.md)

## Quick start

```bash
git clone https://github.com/matbanik/anti-mnemonic.git
cd anti-mnemonic
uv sync --group dev
uv run pytest
```

Python 3.12 or 3.13 (`>=3.12,<3.14`) and [`uv`](https://docs.astral.sh/uv/).

## Tests are the spec

Write the failing test first. Do not weaken assertions to make a test pass. Bug fixes need a regression test that failed before the fix.

## Pull requests

- One logical change per PR.
- Include `uv run pytest`, `uv run ruff check src tests`, and `uv run pyright` output.
- Disclose AI assistance in the PR template. You own every line.

## Feature weights

Do not hardcode scorer weights. Edit YAML under `config/`.
