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
that the catalog does not price shows its tokens and `Unknown cost for MODEL`: ask the user for the price and pass it to
`status` with `--price` in the form step 5 gives, or to `extend` while a budget is active. A model named `unknown`
stands for usage that cannot be read, which no price fixes. Report usage that is missing, unreadable or unpriced as
unknown, never as zero. A Google AI plan is not detected. For a percentage, ask the user for the plan (`google-ai-pro`,
`google-ai-ultra-5x` or `google-ai-ultra-20x`) when you do not know it. For past work, pass it to the report:
`status --tree --gemini-plan google-ai-pro`, with `--total` while a budget is active. Pass it with a cap only for a
limit the user asked for (`start --gemini 1% --gemini-plan google-ai-pro`) or an estimate
(`budget --gemini 1% --gemini-plan google-ai-pro --estimate gemini-4-neon=1` for $1 of planned Gemini 4 Neon work).

For budgeted work:

1. For a percentage without a provider, use `start P%` (e.g. `start 1%`) and report which providers it covers.
   For provider or dollar caps, use the requested limits, e.g. `start --claude 1% --codex 2%` or `start --usd 30`.
2. Check `status` at milestones. To check expected costs against the active budget, use
   `budget --estimate opus=5 --estimate gpt-6.2-sol=3` with the planned models and USD amounts.
   The command prints one verdict, `Within budget` or `OVER BUDGET`, and a negative `after batch` value for each cap
   that the estimates exceed. Pause and report the gap if the plan exceeds a cap or usage is incomplete;
   with incomplete usage no verdict is printed.
3. Only increase limits at the user's request. In the owning session, `extend --claude 0.5%` adds half a
   percentage point and `extend --usd 10` adds $10 to a limit the budget already has. It refuses a kind of limit the
   budget lacks: show the user the limits it has, and ask which one to raise and by how much. Exit 3 means that the
   change was saved and spending exceeds a limit: do not repeat the command.
4. Use `stop` to archive a budget you started, after you settle each finished pending run whose cost you verified with
   `settle --attempt ID --actual MODEL=USD`: `stop` refuses while one is pending. If you cannot verify a cost, leave
   that run pending, keep the budget open, and report it. Before `stop`, add the prices and weekly equivalents that
   `status` reports missing (steps 5 and 6), because a stopped budget cannot take them. Where usage is still incomplete,
   `stop` and `settle --actual` take effect, exit with 1, and give no verdict: do not repeat the command, and tell the
   user that the total is a lower bound and what the `Incomplete spend` lines name.
5. A price that a counted transcript needs and the catalog lacks makes `start` and every launch refuse. Ask the user for
   it per million tokens, and pass it with `--price` to `start`, or to `extend` on an active budget. The report names
   what is missing: for `Unknown cost for MODEL: no price for FIELD, ...`, pass every field named in one option, such as
   `--price MODEL=input:N,cache_read:N,output:N`. `cache_write` is the price of five-minute cache writes and
   `cache_write_long` of one-hour ones. A missing `input` means that the catalog does not list the model: ask also from
   how many tokens a request costs more, and at what prices, and add them to the same option as
   `threshold:N,above_input:N,above_cache_read:N,above_output:N`, unless the model has one price for any size. No price
   fixes the other reasons it gives, such as a cost that was not recorded: tell the user that the total is a lower
   bound. Where `--batch` gives such a reason, plan the whole batch without it: one `--estimate MODEL=USD` per model,
   for all its runs, those with a recorded cost included. A `--session task:NAME` budget counts only its own launches,
   so a Claude model it launches needs no price; a Codex model it launches still does.
6. A percentage cap also needs a weekly USD equivalent for each model it counts. When a report names a model without
   one, ask the user for the amount, or whether to use a dollar cap and of how much, and pass the amount as
   `--weekly MODEL=USD` to `start`, or to `extend` on an active budget. On a warning that nothing has that model,
   compare the ID with the one the report names. A budget keeps a misspelled one: replace the budget as step 7 says.
   `extend` saves nothing while a price or a weekly equivalent is still missing, so pass all of them in one command.
   Take neither from another model or from memory.
7. A budget keeps the prices, weekly equivalents and kinds of limit it started with. Where one of them has to change,
   ask the user before you `stop` it, because a stopped budget cannot be reopened. The new budget counts from zero, so
   tell the user what the old one recorded, and start the new one with the amount that was left unless the user sets
   another.

To reserve an isolated CLI call outside the tracked transcripts, use `run --estimate MODEL=USD -- COMMAND`
with `claude -p --model MODEL --output-format json` or `codex exec --model MODEL --json`.
