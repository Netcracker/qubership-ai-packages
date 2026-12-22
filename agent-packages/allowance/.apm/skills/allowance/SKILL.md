---
name: allowance
description: >-
  Report Claude Code or Codex session costs, track task budgets, and check whether planned work fits.
  Estimate Gemini 4 Neon usage in Antigravity for a given Google AI plan.
---

Run `node <skill-dir>/scripts/allowance.mjs` with Node.js 24+.

For a quick Claude Code or Codex spending check, run `status` without starting a budget. With a budget it covers work
since `start`, including separate receipts and reservations. Identify any pending amounts or gaps.

For a session recap or a question about where the money went, use `status --tree`. Add `--total` for the
full transcript, excluding separate receipts. Report the API-equivalent total, estimated weekly percentage
per provider when available, and the largest named tasks with their own cost and share of total USD.
For a whole branch, use its subtotal and branch share together. Both already include the children.

For Antigravity, only planned usage can be estimated. Use the user's Google AI plan
(`google-ai-pro`, `google-ai-ultra-5x` or `google-ai-ultra-20x`), and ask the user for it when you do not know it, e.g.
`budget --gemini 1% --gemini-plan google-ai-pro --estimate gemini-4-neon=1` for $1 of Gemini 4 Neon work.

For budgeted work in Claude Code or Codex:

1. For a percentage without a provider, use `start P%` (e.g. `start 1%`) and report which providers it covers.
   For provider or dollar caps, use the requested limits, e.g. `start --claude 1% --codex 2%` or `start --usd 30`.
2. Check `status` at milestones. To check expected costs against the active budget, use
   `budget --estimate opus=5 --estimate gpt-6.2-sol=3` with the planned models and USD amounts.
   The command prints `Within budget` or `OVER BUDGET` per provider: models of one provider share one quota, so their
   estimates fit when the fractions of their balances add up to at most one. Pause and report the gap if the plan
   exceeds a cap or usage is incomplete.
3. Only increase limits at the user's request. In the owning session, `extend --claude 0.5%` adds half a
   percentage point and `extend --usd 10` adds $10. Use `stop` to archive a budget you started, after you settle
   each finished pending run whose cost you verified with `settle --attempt ID --actual MODEL=USD`: `stop` refuses
   while one is pending. If you cannot verify a cost, leave that run pending, keep the budget open, and report it.
   `stop` and `settle --actual` also work when a transcript cannot be read: the report then lists the reason as
   incomplete, so tell the user that the total is a lower bound.
4. A model with no price makes `start` and `reserve` refuse. Ask the user for its price per million tokens and pass it
   as `start --price MODEL=input:N,cache_read:N,output:N` (`extend --price` on an active budget). Never supply a price
   yourself.

To reserve an isolated CLI call outside the tracked transcripts, use `run --estimate MODEL=USD -- COMMAND`
with `claude -p --model MODEL --output-format json`, `codex exec --model MODEL --json`, or a command that runs
`scripts/run_skill_case.py`.
Only a receipt-writing runner gets `ALLOWANCE_RECEIPT` (output path) and `ALLOWANCE_MODEL` (reserved model)
from `run`. Use `status` to check for an active budget even when those variables are absent.
