---
name: allowance
description: Report current Claude Code or Codex session usage, track a task budget, or check whether planned work fits.
---

Run `node <skill-dir>/scripts/allowance.mjs` with Node.js 24+. Use `--offline` to skip network requests.

For a usage question, run `status` without starting a budget. Report API-equivalent cost, pending reservations
and any gaps. During a budget, `status` covers work since `start`. Use `status --total` for the full transcript.

For budgeted work:

1. For a percentage without a provider, use `start P%` (e.g. `start 1%`) and report which providers it covers.
   For provider or dollar caps, use the requested limits, e.g. `start --claude 1% --codex 2%` or `start --usd 30`.
2. Check `status` at milestones in long tasks. Before a batch, use `budget --plan DIR` on a comparable round
   or repeat `--estimate MODEL=USD`. Include grading and retries when applicable. Model balances are alternatives.
   Pause before spending more if the plan exceeds a cap or usage is incomplete. Report the gap.
3. For skill evals, run `scripts/run_skill_case.py` directly under the session budget. It reserves each case.
   If the runner requests an estimate, pass `--allowance-usd N` when you can justify the amount.
   Keep budgets out of eval prompts.
4. Only extend limits at the user's request. Use `stop` to archive the final report for a budget you started.
