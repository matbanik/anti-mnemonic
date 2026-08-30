---
name: cli-dispatch
description: Dispatches Codex gpt-5.6-sol via tools/Invoke-CodexDispatch.ps1 for independent plan or code review. Use when reviewing a plan or diff. Never bare codex exec.
---

# CLI dispatch

```powershell
pwsh -NoProfile -File tools/Invoke-CodexDispatch.ps1 `
  -Mode FullAccess `
  -FullAccessJustification "Review receipts under C:/Temp/anti-mnemonic" `
  -Model gpt-5.6-sol `
  -ReasoningEffort high `
  -PromptFile C:/Temp/anti-mnemonic/dispatch/review-prompt.txt `
  -DispatchId "unique-id"
```

Working directory defaults to the repository root (parent of `tools/`). Prompt files: repo or `C:/Temp/anti-mnemonic`. Cursor Agent CLI is not a reviewer.
