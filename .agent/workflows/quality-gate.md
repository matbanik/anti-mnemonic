---
description: Run ruff, pyright, and pytest before claiming a task complete.
---

# Quality gate

```bash
uv run ruff check src tests
uv run pyright
uv run pytest
```

All three must be clean. Do not skip pyright in strict mode.
