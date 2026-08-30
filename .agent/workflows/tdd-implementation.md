---
description: Red-green-refactor. Tests are the specification.
---

# TDD

1. Write a failing test that states the contract.
2. Confirm it fails for the right reason.
3. Implement the minimum to pass.
4. Never change assertions to match a buggy implementation.
5. Run `uv run pytest` on the touched tests, then the full suite before claiming done.
