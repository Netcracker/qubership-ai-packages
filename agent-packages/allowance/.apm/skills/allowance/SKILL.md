---
name: allowance
description: >-
  Report Claude Code, Codex or Antigravity session costs, track task budgets, and check whether planned work fits.
  Estimate Gemini 4 Neon usage in Antigravity for a given Google AI plan.
---

Run `node <skill-dir>/scripts/allowance.mjs` with Node.js 24+.

For a quick spending check, run `status` without starting a budget. With a budget it covers work
since `start`, including separate receipts and reservations. Identify any pending amounts or gaps.

For a session recap or a question about where the money went, use `status --tree`. Add `--total` for the
full transcript, excluding separate receipts. Report the API-equivalent total, estimated weekly percentage
per provider when available, and the largest named tasks with their own cost and share of total USD.
For a whole branch, use its subtotal and branch share together. Both already include the children.

`status` also counts Antigravity threads that T3 Code delegated to. Antigravity records tokens but no cost, so a model
that the catalog does not price shows its tokens and `Unknown cost for MODEL`: ask the user for the price and pass it
with `--price`, as in step 4 below. Report usage that is missing, unreadable or unpriced as unknown, never as zero.
A Google AI plan is not detected. For a percentage, ask the user for the plan (`google-ai-pro`, `google-ai-ultra-5x` or
`google-ai-ultra-20x`) when you do not know it, and pass it with the cap: `start --gemini 1% --gemini-plan google-ai-pro`,
or `budget --gemini 1% --gemini-plan google-ai-pro --estimate gemini-4-neon=1` for $1 of planned Gemini 4 Neon work.

For budgeted work:

1. For a percentage without a provider, use `start P%` (e.g. `start 1%`) and report which providers it covers.
   For provider or dollar caps, use the requested limits, e.g. `start --claude 1% --codex 2%` or `start --usd 30`.
2. Check `status` at milestones. To check expected costs against the active budget, use
   `budget --estimate opus=5 --estimate gpt-6.2-sol=3` with the planned models and USD amounts.
   The command prints one verdict, `Within budget` or `OVER BUDGET`, and a negative `after batch` value for each cap
   that the estimates exceed. Models of one provider share one quota, so their estimates fit when the fractions of
   their balances add up to at most one. Pause and report the gap if the plan exceeds a cap or usage is incomplete;
   with incomplete usage no verdict is printed.
3. Only increase limits at the user's request. In the owning session, `extend --claude 0.5%` adds half a
   percentage point and `extend --usd 10` adds $10. Use `stop` to archive a budget you started, after you settle
   each finished pending run whose cost you verified with `settle --attempt ID --actual MODEL=USD`: `stop` refuses
   while one is pending. If you cannot verify a cost, leave that run pending, keep the budget open, and report it.
   `stop` and `settle --actual` also work when a transcript cannot be read: the report then lists the reason as
   incomplete, so tell the user that the total is a lower bound.
4. A model with no price in a counted transcript makes `start` and `reserve` refuse. Ask the user for its price per
   million tokens, including `cache_write:N` for five-minute and `cache_write_long:N` for one-hour cache writes where
   the session used them, and add `--price MODEL=input:N,cache_read:N,output:N` to the `start` command. Never supply a
   price yourself. A percentage cap also needs the model's weekly USD equivalent (`start --weekly MODEL=USD`) where the
   plan data lacks the model, or use a `--usd` cap. On an active budget, `extend --price` adds a price only under a
   `--usd` cap or a model the plan data covers; otherwise `stop` it and, with the user's agreement, `start` a new
   one with `--price` and `--weekly`. A `--session task:NAME` budget counts only its own launches, so a Claude model it
   launches needs no price; a Codex model it launches still does.

To reserve an isolated CLI call outside the tracked transcripts, use `run --estimate MODEL=USD -- COMMAND`
with `claude -p --model MODEL --output-format json`, `codex exec --model MODEL --json`, or a command that runs
`scripts/run_skill_case.py`.
Only a receipt-writing runner gets `ALLOWANCE_RECEIPT` (output path) and `ALLOWANCE_MODEL` (reserved model)
from `run`. Use `status` to check for an active budget even when those variables are absent.
