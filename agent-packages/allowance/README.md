# Allowance

Report the cost of Claude Code, Codex and Antigravity work, and estimate it before starting another batch. Requires
Node.js 24 or newer. Antigravity usage needs a price and has other limits: see
[Count Gemini usage in Antigravity](#count-gemini-usage-in-antigravity).
The CLI uses built-in modules. Run the examples from the repository root or substitute the path inside the installed
skill.

```sh
allowance() { node agent-packages/allowance/.apm/skills/allowance/scripts/allowance.mjs "$@"; }
allowance status
allowance status --runs path/to/round --json
```

Use `status` at any point in a long session. Without a budget it reports the full transcript.
With a budget it counts changes since `start`, including runner receipts and outstanding reservations.
`status --total` always reads the current transcript tree from the beginning. It excludes separate runner receipts.

## Find the most expensive tasks

```sh
allowance status --tree
allowance status --total --tree --json
```

The summary estimates the share of each provider's weekly quota using detected plans or manual calibration.
Unknown plans or rates leave the percentage unknown. The tree shows each session's own API-equivalent cost
and share of known USD. Sibling branches appear in descending cost order. A branch subtotal includes
all descendants. In JSON, each node in `tree` pairs `known_usd` with `share_percent` for its own work and
`subtree_usd` with `subtree_share_percent` for the whole branch.
An active budget groups isolated runs and pending reservations separately.

Names come from local T3 titles, Claude custom titles and subagent metadata, or Codex thread names
and agent paths. The CLI uses identifiers when labels are missing. Native Codex child discovery depends
on the local `state_5.sqlite` spawn index in `$CODEX_SQLITE_HOME`, or else `$CODEX_HOME` or `~/.codex`. Where the CLI
cannot read the index, it reports `Codex subagents not counted` and the total is incomplete. T3 uses its own delegation
records.

Codex keeps approval reviews and `/review` in sessions of their own, which are linked to no parent. Their usage is not
in the total, and every report that includes Codex sessions prints `Not counted:` (`not_counted` in JSON).

For a separate transcript total, use `allowance status --total --session t3:ID` for a T3 subtree or
`--session claude:ID`, `--session codex:ID` or `--session antigravity:ID` for a native session. A parent already
includes its tracked descendants, so adding a child's total to its parent's would count that work twice.

## Plan a batch

Suppose a full Claude week buys $4,000 of Sonnet work, $2,000 of Opus, or $1,000 of Fable at API prices.
These are illustrative calibrations. A 1% budget buys $40 of Sonnet **or** $20 of Opus **or** $10 of Fable.

```sh
allowance budget --claude 1% --weekly sonnet=4000 --weekly opus=2000 --weekly fable=1000 \
  --estimate sonnet=20 --estimate opus=10
```

The two estimates spend 0.5 percentage points each. Replace the estimates with `--batch DIR` to price one repeat of a
historical round. The report estimates how many identical rounds fit across all limits. Use a directory with one copy of
each run.txt or NAME.run.txt. Include retries and grading separately if they are outside it. Recorded dollars take
precedence. For missing Codex costs, the CLI uses aggregate input, cached input, and output counts at short-context
prices.

Use the exact model IDs recorded by your runner or transcripts. Aliases such as opus and versioned IDs
are separate. Supply a fallback with `--claude-weekly-usd`, `--codex-weekly-usd` or `--gemini-weekly-usd`. To persist
calibrations, put a JSON object such as `{"claude":2000,"sonnet":4000,"codex":800}` in `$ALLOWANCE_HOME/weekly.json`.
The default directory is `~/.local/state/allowance`. Model entries take precedence over provider defaults.

An equivalent for an ID that neither the prices, the plan data nor the session has gets a warning on stderr, and the
command goes on: `Warning: weekly USD equivalent for MODEL: ...`. Check the ID for a misspelling: an alias such as
`opus` can take a misspelled ID as its newest version. An active budget keeps the equivalent, so stop it and start a new
one.

## Estimate a weekly allowance from a subscription

```sh
allowance start 1%
allowance budget --estimate sonnet=10
allowance status
allowance stop
```

`start 1%` sets a separate 1% cap for each detected or manually calibrated Claude or Codex provider. A standalone
`budget 1% --estimate sonnet=10` uses the same rule. The report lists detected plans and excluded providers
(`detected_plans` and `skipped_providers` in JSON). If neither provider qualifies, the command fails.
Use `start --claude 1% --codex 2%` to require both or `start --claude 1%` to budget only Claude.

In Windows batch files (`.bat` or `.cmd`), write `1%%` for a literal `1%`. Bash, Zsh and PowerShell accept `1%`.

Claude detection reads `oauthAccount.planDisplayName` from `~/.claude.json` or `$CLAUDE_CONFIG_DIR/.claude.json`.
Codex uses the latest populated `rate_limits.plan_type` in the selected or current Codex session.
In a T3 thread, its Codex sessions must agree. Without a Codex session, such as in a standalone Claude
session, supply a Codex plan or calibration to include it. The CLI never guesses from unrelated rollouts.

Override detection with `--claude-plan` or `--codex-plan`. Claude plans are `claude-pro`,
`claude-max-5x`, and `claude-ultra`. Codex plans are `chatgpt-plus`, `chatgpt-pro-10x`, `chatgpt-pro-20x`,
and `chatgpt-pro-500`. Use your own calibration when available. A manual provider value replaces the
provider's presets. A model value overrides its exact ID. A Claude family alias uses the value
of the newest version that has one. On an active budget it keeps the value it had before `extend --weekly`.

The bundled estimates derive from the [Priors snapshot](https://mypriors.com/api/snapshot) of December 12, 2026.
For each subscription-token-price observation, divide the API price of its token mix by the plan price
per million tokens, or invert the reported shared-limit ratio. Multiply by the monthly fee and divide by
52/12 weeks, or four when the observation explicitly uses four weeks per month.
The result approximates the [plan subsidy](https://mypriors.com/subsidies) under the source workload.
It cannot predict account-specific promotions, resets, or a model's own sublimit. For instance, Fable may
stop before the shared weekly quota runs out. The report marks low-confidence and preliminary estimates, and the JSON
report includes measurement dates.
A model without a matching observation, including Terra in this snapshot, needs manual calibration: `--weekly MODEL=USD`
at `start`, or `extend --weekly MODEL=USD` on an active budget. `start` names each such model it finds in the session
(`missing_weekly` in JSON).

Using a detected or explicit plan enables a daily refresh of the public snapshot, which adds every Claude, Codex and
Gemini model the snapshot measures on that plan. The CLI stores only derived rates,
falls back to local estimates on failure, and honors `--offline`. Active tasks keep their initial calibration.

## Count Gemini usage in Antigravity

`status` and `status --tree` count the Antigravity threads that T3 Code delegated to, in the same tree as Claude Code
and Codex work. Antigravity records tokens but no cost, so the dollar amount needs a price. Give one with `--price`
if the catalog does not list the model:

```sh
allowance status --tree --price gemini-4-neon=input:N,cache_read:N,output:N
allowance start --gemini 1% --gemini-plan google-ai-pro --price gemini-4-neon=input:N,cache_read:N,output:N
allowance budget --gemini 1% --gemini-plan google-ai-pro --estimate gemini-4-neon=1
```

Replace each `N` with USD per million tokens. The last command is a standalone estimate and needs no price or session.

Usage the CLI cannot count is reported as unknown, not as zero:

| Situation | Report |
| --- | --- |
| No price for the model | Its tokens, and `Unknown cost for MODEL: no price for ...` |
| The conversation file is missing | `Missing transcript for antigravity:ID` |
| Token counts are missing or cannot be decoded | A model named `unknown`, and `Unreadable Antigravity usage in FILE` |

In all three cases the total is incomplete: `status` exits with 1, and `start` and every launch refuse.

The CLI reads the token counts from `conversations/ID.db` in the T3 Code profile of the provider instance, or in
`~/.gemini/antigravity-cli` for a conversation outside T3 Code. Know these limits:

- Antigravity does not document this format, and a release can change it.
- Subagents that Antigravity launches itself and conversations outside T3 Code (`--session antigravity:ID`) are
  verified only on synthetic data.
- The CLI reads neither the remaining quota nor the Google AI plan. Name the plan with `--gemini-plan`
  (`google-ai-pro`, `google-ai-ultra-5x` or `google-ai-ultra-20x`), or give your own calibration with
  `--gemini-weekly-usd N`. `start 1%` does not include Google.
- Models of other vendors that Antigravity serves appear under the provider `antigravity`. They count against a dollar
  cap, but not against the Claude, Codex or Gemini percentage.

Priors reports preliminary Gemini 4 Neon measurements from Antigravity CLI on Pro and Ultra 20x.
It extrapolates Ultra 5x from Ultra 20x. Each estimate covers the Gemini pool in Antigravity, so do not add a separate
budget for Antigravity.

## Run skill cases under a session budget

```sh
allowance start 1% --default-estimate opus=2
python3 scripts/run_skill_case.py --skill SKILL_DIR CASE opus result
allowance status
allowance stop
```

The runner checks the local ledger before launching a model. It uses the CLI beside the runner in this checkout.
Without a matching budget, ordinary runs need no wrapper. Dry runs skip reservation entirely.
For a named task, set `ALLOWANCE_SESSION=task:pilot` on the runner or use the explicit wrapper below.

Each parallel case reserves independently. Check each process's exit status. The runner uses
`--allowance-usd N` if supplied, otherwise the nearest-rank 75th percentile of positive recorded or priced costs
for the requested model in this case, then other cases under the same `cases/` directory. If neither has data,
it uses the model's `--default-estimate MODEL=USD` from `start` or refuses the launch. Repeat the option per model.
Only matching model IDs count, except that an alias such as `opus` with no runs of its own takes the costs of the newest
version recorded. Codex runs with `--workspace review` or `--workspace fixtures` are not used as history, because they
record only the main session. An estimate can be lower than the final cost.

A failure before launch releases the reservation. A complete receipt replaces the reservation even on a nonzero
exit. Codex turns can combine several requests, so the CLI estimates their cost at standard short-context rates.
If usage is incomplete or settlement fails, the reservation stays pending. The runner keeps the case output.

Codex runs with `--workspace review` or `--workspace fixtures` record only the main session. The runner settles
such an attempt at the main session's cost and the report marks the model as a lower bound: the usage of its subagents
is not included. Where the subagents' cost matters, read it from their sessions separately.

## Price a model the catalog does not list

Usage of a model without a price in the bundled table or the models.dev catalog is unknown, not zero: `start` and
every launch refuse a session that used one. The same holds for a listed model where the catalog lacks a price that a
request needs. The warning names each missing price, such as
`Unknown cost for MODEL: no price for above_cache_write_long`. Give them in USD per million tokens:

```sh
allowance start --usd 10 --price MODEL=input:N,cache_read:N,output:N,cache_write:N
allowance extend --price LISTED_MODEL=above_cache_write_long:N
```

| Field | Tokens it prices |
| --- | --- |
| `input` | Input that is neither read from the cache nor written to it |
| `cache_read` | Input read from the cache |
| `output` | Output |
| `cache_write` | Cache writes kept for five minutes |
| `cache_write_long` | Cache writes kept for one hour |
| `above_` and any of these names | The same tokens in a request over the long-context threshold of the model |

`threshold:N` gives the long-context threshold: a request with more than `N` input and cache tokens pays the `above_`
prices for all its tokens. It is a number of tokens, not a price.

A model the catalog does not list needs `input`, `cache_read` and `output`. If its long requests cost more, give the
threshold and the `above_` prices too:

```sh
allowance start --usd 10 \
  --price MODEL=input:N,cache_read:N,output:N,threshold:N,above_input:N,above_cache_read:N,above_output:N
```

Without a threshold, the prices apply to requests of any size, and the command says so on stderr. The model can be of
any vendor, but must be the full ID that the transcript records, not an alias such as `opus`.

Your value takes precedence over the catalog, and a field you leave out, the threshold included, comes from the catalog.
A price applies only to the requests its name describes: `cache_write` does not price a long-context request.

A price does not help where the warning gives another reason, such as
`neither a cost nor a split of its tokens was recorded`. `--batch` shows it for a run without a recorded cost; for a
Codex run, only where `run.txt` lacks the token split too.

A budget keeps the prices it started with, because its baseline was priced at start. `extend --price` adds a model or a
field that has no price, and refuses to change a price or a threshold. `status` and `budget` without an active budget
accept `--price` too.

## Track work

```sh
allowance start --session task:pilot --usd 30 --claude 1% --weekly opus=2000
allowance budget --session task:pilot --estimate opus=12
allowance run --session task:pilot --estimate opus=12 -- \
  python3 scripts/run_skill_case.py --skill SKILL_DIR CASE opus result
allowance status --session task:pilot
allowance extend --session task:pilot --claude 0.5%
allowance stop --session task:pilot
allowance history --session task:pilot
```

Replace SKILL_DIR and CASE with the skill and case directories. A named task counts wrapped launches and cases
explicitly bound to the task. Omit `--session` to include changes to the current session since start. Scope discovery
prefers the local T3 subtree, then Claude with local subagents, then the current Codex thread, then the current
Antigravity conversation. Use `--session t3:ID`,
`claude:ID`, `codex:ID`, or `antigravity:ID` to override it. The T3 adapter reads the private projection schema in
~/.t3/userdata/statev2.sqlite. Remote, migrated, deleted, and unrelated sessions may be absent. A T3 child inherits its
ancestor's budget for status, estimates and reservations. Start, extend and stop budgets in the owning thread.
Overlapping budgets on one ancestry chain are refused. Siblings can have separate budgets.

`extend` raises a limit the budget has, and refuses to add another kind of limit. To set one, stop the budget and start
a new one, which counts from zero.

`stop` and `settle --actual` finish even when a transcript or the T3 database cannot be read, such as a deleted file or
a corrupt line. The report then lists the reason under `incomplete` (`Incomplete spend:` in text) and gives neither a
verdict nor a remainder, and the command exits with 1 although it took effect. The total is a lower bound: a missing
file leaves out its own usage, a corrupt one leaves out every transcript of the session tree, and a model whose
transcripts hold less than at `start` counts only its receipts.

`known_usd` is recorded spend, and `committed_usd` adds the estimates of pending reservations. The amount of a model and
the percentages include the reservations. `reserved_usd` is the reserved part of a model's amount.

Use `budget` without caps to check an active task. Explicit caps check a hypothetical budget. A budget compares each
provider separately and applies any global dollar cap across all of them. Limits are advisory outside the integrated
runner and `run`. Reservations count against available funds as soon as the SQLite transaction commits. An attempt can
cost more than its reservation. The wrapper refuses an over-budget estimate, but never kills paid work mid-run.

Wrap only isolated commands outside the tracked transcript tree. In addition to the receipt-aware runner,
`run` accepts `claude -p --model MODEL --output-format json` and `codex exec --model MODEL --json`.

A Claude run that uses two models is recorded under the requested one, both here and in the runner. Its dollar cost is
right, but its weekly percentage is too low if the other model takes more of the week per dollar
([#395](https://github.com/Netcracker/qubership-ai-packages/issues/395)). A dollar cap is not affected.

When wrapping the runner, `run` sets `ALLOWANCE_RECEIPT` to a temporary output path, `ALLOWANCE_ATTEMPT` to the ID of
the reservation and `ALLOWANCE_SESSION` to its budget. The runner removes them before starting the model. The
reservation covers one launch: a second one under the same `run` reserves its own estimate in that budget. If the
variables are left over from a run that has ended, or the reservation is not pending, the runner prints
`ignoring ALLOWANCE_RECEIPT` and reserves its own estimate. Direct Claude and Codex commands under `run` report usage
through stdout. There is no universal environment flag for an active budget.

Direct CLI output goes to a temporary file and is replayed after the command exits. Codex events cover the main thread,
so the report marks the model as a lower bound. If a receipt is missing or incomplete, check actual usage before
releasing the reservation with `allowance settle --session task:pilot --attempt ID --actual opus=9`. Name the model as
the reservation does: `settle` refuses another name. Use zero only for verified unspent attempts.

## Prices and data

The bundled snapshot uses USD per million tokens from [OpenAI](https://developers.openai.com/api/docs/pricing)
and [Anthropic](https://platform.claude.com/docs/en/about-claude/pricing). The CLI requests the public
[models.dev catalog](https://models.dev/api.json) when it needs token prices and the cache is older than a day.
An unknown model can trigger a refresh after one minute. Requests contain no usage data or plan selection.
Use `--offline` or `ALLOWANCE_OFFLINE=1` to skip requests. Active tasks pin prices and calibration at start.
A failed refresh keeps local prices. Long writes use bundled rates when available. Estimates exclude premium
speed, tool charges, and discounts. Subscription percentages depend on your calibration.

Use `--json` for scripts. Exit 0 indicates a complete report, 1 incomplete coverage, 2 a command error, and 3 an
overrun. With exit 1, `start`, `extend` and a launch did not take effect, and `stop` and `settle --actual` did. A
launched command with a valid receipt returns its own exit code. History stays in tasks.sqlite. No session text is
stored in the ledger.
