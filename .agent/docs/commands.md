# Commands

```bash
uv sync --group dev
uv run pytest
uv run ruff check src tests tools
uv run pyright
uv run antimnemonic rank --characters ZQXJKVB8 --top 100 --config config/baseline.yaml --export output/m1.csv --json output/m1.json
uv run antimnemonic rank --characters ZQXJKVB8 --top 100 --config config/default.yaml --export output/m2.csv --json output/m2.json
uv run antimnemonic rank --characters ZQXJKVB8 --top 100 --config config/baseline-kenlm.yaml --export output/m1-kenlm.csv --json output/m1-kenlm.json
uv run antimnemonic explain Q8VXZBKJ --config config/default.yaml
uv run antimnemonic compare --left config/baseline.yaml --right config/default.yaml
uv run antimnemonic compare --left config/baseline.yaml --right config/baseline-kenlm.yaml
uv run antimnemonic train-lm --text data/time_machine_pg35.txt --output data/english_chars.txt
uv run python tools/estimate_char_arpa.py
uv run antimnemonic compile-lm
uv run python tools/export_m4_panel.py --allow-untracked
uv run python tools/export_m4_heuristic_ranks.py
uv run python tools/export_m4_prompts.py
uv run python tools/compare_m4_judge.py
```

Windows KenLM follow-along: `docs/kenlm-windows.md`. M1+KenLM experiment: `docs/experiment-m1-kenlm.md`. M4 LLM judge: `docs/experiment-m4.md`.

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
