---
name: quality-gate
description: Runs ruff, pyright, and pytest before claiming work complete in the anti-mnemonic repo.
---

# Quality gate

```bash
uv run ruff check src tests tools
uv run pyright
uv run pytest
```

All three must pass.
