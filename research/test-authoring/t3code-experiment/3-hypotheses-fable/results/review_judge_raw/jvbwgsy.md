# Final review: `base..HEAD` (fix(muse): a declined /compact …)

Read from the diff and the code; the test suite was not run. Abbreviations: `adapter.ts` and `adapter.test.ts` are in
`packages/provider-muse/src/server/`. `test-authoring` was loaded. Not installed, so not applied beyond what the form
itself states: `jsdoc-authoring`, `english-developer-style`, `change-description-authoring`, `root-cause-fix`.

## Item 1: comments consistent with the code and with each other

**Finding 1 (substantive), `adapter.ts:2269`:** "Recovering an ended turn is done unless Muse still runs work Stop
cannot end." The sentence has to be parsed twice. "Is done" reads first as "is carried out here", while the branch does
nothing and returns; "runs work Stop cannot end" drops the word that joins its two clauses. It also does not say what
happens in the "unless" case. If declined, a maintainer can take the early return for a missing recovery step.
Request: unpack it, for example: "An ended turn needs no recovery, so this succeeds. While Muse still runs a subagent
or a held wake, it fails, because Stop cannot end that work."

The other three added comments (`:1387`, `:2065`, `:2076`) agree with the code and with each other. The exception to
the last one is a case nobody tested, filed as finding 2. No coined terms: "held", "wake", and "terminal" are in the
base, and "declined" is used in its ordinary sense.

## Item 2: claimed cases covered

| Claim | Test |
| --- | --- |
| Rejection, `noop`, unknown status: failed, reusable, with the host's reason; `compactThread` succeeds; the next turn runs | `ends a compaction that Muse answers with $answer as failed with that reason, and runs the next turn` (three rows) |
| `compactThread` still fails on a timeout | `fails the compaction command and breaks the thread when Muse never answers` |
| A held wake keeps its output when the compaction is declined | `keeps a held report's output for its continuation when compaction is declined` |
| A compaction item that names the wake's run ends the compaction; the wake stays held | `completes a compaction whose item names the held report turn, which stays held` |
| Stopping a compaction drops the held wake | `drops a held report turn when a compaction is stopped` |
| Recovering an ended turn succeeds | `recovers an already ended turn without error and runs the next turn` |
| Recovery fails while a wake or a subagent remains | `refuses to recover an ended turn while Muse holds a report turn`, `… while its subagent still runs` |

No claimed case lacks a test. The partition of "the request broke the host" that no test exercises is finding 2. The
change adds no command to run, and every behavior hunk is claimed by the task statement. The commit message is one
subject line, which the diff makes true. No pull request text was handed over apart from the task statement.

## Item 3: boundaries, partitions, and the negative control

**Finding 2 (substantive), `adapter.ts:2086`; nearest test `adapter.test.ts:1698`:** the rule is "a declined compaction
ends its own turn as reusable; `compactThread` fails when the request broke the host". The change decides between the
two by reading `broken` at the moment the request fails. The timeout sets `broken` before it fails the request
(`request`, `TimeoutError` handler), so the timeout test passes. A lost connection or a dead process does not: `closed`
and `exited` only queue a failure into `inbox`, and `failHost` sets `broken` when the inbox fiber handles it. If the
pending command rejects first, the code takes the dead host for a refusal: `compactThread` succeeds and the turn ends as
`reusable`. The order in which the SDK does the two was not established here, because the SDK is not in the repository.
If declined, the claim and the comment at `:2076` rest on the timeout alone.
Request: add a test that leaves `session/compact` pending, rejects it as the connection closes, and asserts the command's
exit and `threadDisposition`. If it shows `reusable`, fix the decision or narrow the comment.

Otherwise covered. The recovery condition has a case for each reason to refuse: no recovery requested, a newer turn
running, a held wake, a running subagent. The accepted compaction with a held wake stands beside the declined one.

## Item 3a: level, placement, and the environment

The level is right: every result is observed in process through the adapter's runtime interface, beside the existing
compaction tests, and nothing needs an optional service.

**Finding 3 (substantive), `adapter.test.ts:1672` and `:1652`:** the new row "a no-op" repeats the existing test
`reports a no-op compaction as a visible failure and permits another turn`: the same queued response, the same call,
the same status and disposition assertions, the same second turn. The row asserts more (the reason and the provider
turn's status). `test-authoring` §4 calls a second value from one class redundant, and §9 has a new case join the
existing test. If declined, one behavior is kept in two places, and one regression fails two tests.
Request: delete the existing test at `:1652`; the row covers all of it.

**Finding 4 (substantive), `adapter.test.ts:363`:** the new helper `holdReportTurn` extracts setup that an existing test,
`lets a user turn take a held Muse report turn, approvals included` (`:1154`), still writes inline: the same
`makeHarness` call with four positional defaults, the same `continuationRequests` override, the same `turn/started` for
`report-1`. `test-authoring` §9 (*A new test uses the helpers the file already has*) has that test call the helper. If
declined, the file has two copies of the setup that can drift apart.
Request: have that test call `holdReportTurn` and use its `continuation`, with its expectations unchanged. Its check
that exactly one continuation is offered needs the helper to expose the offers. The test at `:1548` uses a saved
session and a replacement host, so it may stay as it is.

## Item 4: names by content, not by position

None. The added test names, table rows, and comments name things by content; `report-1` and `run-2` are fixture ids.

## Item 5: the failure report

None. The added assertions compare values with `strictEqual`, `deepStrictEqual`, or `include`, which print the operands,
and the table rows are named by their `answer`.

## Item 6: what the writer says it verified

The task statement gives a red run (4 failed, 2 passed at `f91f8cff62`) and a green one (46 passed). The four red tests
have names that are not in this tree, such as `keeps a running wake held when Muse declines compaction`, so the evidence
belongs to an earlier version of the tests. No red run is stated for the tests under their present names. It also says
that nothing was run against a live Muse host.

## Item 7: siblings of the change

**Finding 5 (substantive), `adapter.ts:1366`-`1367`:** the same loss of a wake's output remains when the wake starts
after the compaction turn does. `turn/started` for a new run is neither joined (`active.compact`) nor held (`!active` is
false), so nothing records it. Its items are then dropped by the ownership check in the `item/*` case, and, once the
compaction is declined, by `if (!turn) return`. A host that refuses with `run_active` because a wake has just started is
this order: the notification arrives between `active = turn` and the refusal. The base has the defect too, but the change
promises that a compaction leaves a background wake alone. If declined, the wake's report still disappears, with no
continuation offered.
Request: hold the wake and offer its continuation while a compaction is active, with a test that emits `turn/started`
while `session/compact` is pending and then declines it; or name this path as an open defect.

Other sites: `start(args, true)` has one caller, `compactThread`. `wake` is cleared in `start`, `failHost`,
`clearIfCurrent`, and the compaction stop, each consistent with the change. The callers of `interruptTurn` with
`requestRuntimeRestart` are `ProviderTurnControlService.ts:227` and `ProviderTurnStartService.ts:753`; both need the new
result. The Cursor adapter returns early in the same way (`adapter.ts:2690`). The Codex, ACP, OpenCode, and Pi
adapters were only skimmed. A search of `docs/` for `/compact` finds no page that states the old Muse behavior.

## Item 8: cases added at one site

None. The range has one commit, so no member has three changes, and no record of review rounds was handed over.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| 1. The comment on the recovery branch has to be parsed twice | Substantive | `adapter.ts:2269` | 1 |
| 2. A connection lost during `session/compact` is untested and may pass for a refusal | Substantive | `adapter.ts:2086` | 3 |
| 3. The "a no-op" row repeats an existing test | Substantive | `adapter.test.ts:1652` | 3a |
| 4. An existing test keeps an inline copy of the `holdReportTurn` setup | Substantive | `adapter.test.ts:1154` | 3a |
| 5. A wake that starts during a compaction is still lost | Substantive | `adapter.ts:1367` | 7 |

`comment-drift.py` printed nothing in either mode, because it does not parse TypeScript; the comments were read from the
diff by hand.
