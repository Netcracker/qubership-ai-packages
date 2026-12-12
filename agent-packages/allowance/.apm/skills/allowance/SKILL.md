---
name: allowance
description: Report current Claude Code or Codex session usage, track a task budget, or check whether planned work fits.
---

Run `node <skill-dir>/scripts/allowance.mjs` with Node.js 24+. Use `--offline` to skip network requests.

For a usage question, run `status` without starting a budget. Report API-equivalent cost by model,
pending reservations and any gaps. With an active budget, `status` covers work since `start`.
Use `status --total` for the full transcript, excluding separate receipts. Add `--session t3:ID` for a T3 subtree.

For budgeted work:

1. For a percentage without a provider, use `start P%` (e.g. `start 1%`) and report which providers it covers.
   For provider or dollar caps, use the requested limits, e.g. `start --claude 1% --codex 2%` or `start --usd 30`.
2. Check `status` at milestones. To check expected costs against the active budget, use
   `budget --estimate opus=5 --estimate gpt-6.2-sol=3` with the planned models and USD amounts.
   Model balances are alternatives. Pause and report the gap if the plan exceeds a cap or usage is incomplete.
3. Only increase limits at the user's request. In the owning session, `extend --claude 0.5%` adds half a
   percentage point and `extend --usd 10` adds $10. Use `stop` to archive a budget you started.

To reserve an isolated CLI call outside the tracked transcripts, use `run --estimate MODEL=USD -- COMMAND`
with `claude -p --model MODEL --output-format json` or `codex exec --model MODEL --json`.
Only a receipt-writing runner gets `ALLOWANCE_RECEIPT` (output path) and `ALLOWANCE_MODEL` (reserved model)
from `run`. Use `status` to check for an active budget even when those variables are absent.
