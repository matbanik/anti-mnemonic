# Commands

```bash
uv sync --group dev
uv sync --extra kenlm
uv run pytest
uv run pytest tests/test_kenlm.py -m kenlm
uv run ruff check src tests
uv run pyright
uv run antimnemonic rank --characters ZQXJKVB8 --top 100 --config config/baseline.yaml --export output/m1.csv --json output/m1.json
uv run antimnemonic explain Q8VXZBKJ --config config/default.yaml
uv run antimnemonic compare --left config/baseline.yaml --right config/default.yaml
```

Windows Codex dispatch (never bare `codex exec`):

```powershell
pwsh -NoProfile -File tools/Invoke-CodexDispatch.ps1 `
  -Mode FullAccess `
  -FullAccessJustification "Plan review writes receipts under C:/Temp/anti-mnemonic" `
  -Model gpt-5.6-sol `
  -ReasoningEffort high `
  -PromptFile C:/Temp/anti-mnemonic/dispatch/review-prompt.txt `
  -DispatchId "plan-review-r1"
```
