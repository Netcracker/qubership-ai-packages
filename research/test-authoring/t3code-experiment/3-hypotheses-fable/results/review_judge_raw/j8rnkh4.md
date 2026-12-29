# Final review: fix(muse): a declined /compact reports its reason and no longer wedges the thread

Range: `base..HEAD` (one commit, `5d1b428f`). `adapter.ts` and `adapter.test.ts` below are the files under
`packages/provider-muse/src/server/`. No pull request text and no earlier report were handed over.

## Item 1: comments consistent with the code and with each other

none. The four added inline comments (`adapter.ts:1387`, `:2065`, `:2076`, `:2269`) agree with the code under them and
with the comment on `hasPendingBackgroundWork`. No doc comment sits above changed code, and the terms the comments use
(`wake`, `held`, `host`, `terminal`) are in the code at the base.

## Item 2: claimed cases covered

none. Each case the task statement claims has a test:

| Claimed case | Test in `adapter.test.ts` |
| --- | --- |
| Rejection, `noop`, unknown status: failed, reusable, with the host's reason; the command succeeds; the next message runs | the three rows of `ends a compaction that Muse answers with $answer as failed with that reason, and runs the next turn` |
| `compactThread` still fails on a timeout | `fails the compaction command and breaks the thread when Muse never answers` |
| A declined compaction leaves the wake and its output for the continuation | `keeps a held report's output for its continuation when compaction is declined` |
| A compaction item that names the wake's run ends the compaction | `completes a compaction whose item names the held report turn, which stays held` |
| Stopping a compaction drops the held wake | `drops a held report turn when a compaction is stopped` |
| Recovering an ended turn succeeds | `recovers an already ended turn without error and runs the next turn` |
| Recovery fails while a subagent or a wake remains | `refuses to recover an ended turn while its subagent still runs`, `refuses to recover an ended turn while Muse holds a report turn` |

The change tells nobody to run a command. Read the other way, every hunk of `adapter.ts` is one the task statement asks
for.

## Item 3: boundaries, partitions, and the negative control

**Finding 1, substantive: the existing no-op test repeats the new no-op row.** `adapter.test.ts:1652`,
`reports a no-op compaction as a visible failure and permits another turn`, queues the same response
(`{ status: "noop", reason: "no_compactable_history" }`) as the row `a no-op` of the new table (`adapter.test.ts:1665`).
It then makes the same calls and asserts the same terminal status, disposition, and next turn. The row also asserts the
reason and the stored turn's status, so no wrong implementation fails the old test and passes the row.
Request: remove the old test and keep the row.
If declined: both tests fail together on every change of the no-op path, and both have to be edited with it.

**Finding 2, substantive: a host that dies while the compaction request is pending has no test.** The rule is that a
declined compaction ends its own turn and the command succeeds, while a request that broke the host still fails the
command. `adapter.ts:2086` tells the two apart by reading `broken` at the moment the request fails. The timeout sets
`broken` before its error reaches that line (`adapter.ts:389-391`), and the timeout is the only broken-host input
tested. When the connection closes or the process exits, `broken` is set later, by a failure entry that the inbox
consumer takes from the queue (`adapter.ts:1767-1774`). If the SDK rejects the pending command first, `broken` is still
false, and the dead host is reported as a declined compaction: the command succeeds and the terminal says `reusable`.
This comes from reading the code; it was not run, and which event comes first in the real SDK was not established.
Request: a test that holds the `session/compact` response, rejects it together with `fake.disconnect()`, and expects the
command to fail with a `broken` terminal. If it is red, fix the classification at `adapter.ts:2086`.
If declined: the comment at `adapter.ts:2076` and the claim that `compactThread` still fails when the request broke the
host rest on the timeout alone.

The other added tests each have a wrong implementation of their own that they catch. The controls are present: recovery
with no flag, with a newer turn, with a held wake, and with a running subagent.

## Item 3a: level, placement, and the environment

**Finding 3, substantive: the setup that `holdReportTurn` extracts is still written out in two existing tests.**
`adapter.test.ts:363` adds the helper. `lets a user turn take a held Muse report turn, approvals included`
(`adapter.test.ts:1154`) and `discards a dead host's pending continuation before relaunching` (`adapter.test.ts:1548`)
still build the same harness with a recording `continuationRequests`, emit `turn/started`, and wait for the offer
(`test-authoring` §9, *A new test uses the helpers the file already has*).
Request: have both tests call the helper with their expectations unchanged. It needs the saved session, the replacement
host, and the turn id as options, and has to expose the offers so that the first test can still assert there is one.
If declined: the file has three copies of one setup, and a reader has to compare them to learn which parts matter.

The level is right: all new tests run in one process against the fake host, beside the other tests of the adapter.

## Item 4: names by content, not by position

none. The added test names, row names, and comments name the answer or the state they concern, not a position.

## Item 5: the failure report

none. Added assertions compare values with `strictEqual`, `deepStrictEqual`, or `include`, which print both operands,
and the table's rows are named by the answer.

## Item 6: what the writer says it verified

none. The task statement records a red run on `main` at `575579d68a` (4 failed, 2 passed) and a green run (46 passed),
both with the tests at `f91f8cff62`. The four failing titles are not the titles in this commit, so the evidence covers
the behaviors under earlier names; no red run of the tests as they stand is stated.

## Item 7: siblings of the change

**Finding 4, substantive: a rejected `turn/start` has the defect this change fixes for `session/compact`.**
`adapter.ts:2090-2123`: when Muse rejects `turn/start`, `onError` finishes the turn with the host's reason, but `start`
still fails. The server takes that as a start failure (`apps/server/src/orchestration-v2/RunExecutionService.ts`, the
`catchCause` after `startTurn`): it interrupts the fiber that reads the adapter's events and writes a generic message.
That is the sequence the task statement gives as the cause for `/compact`: the reason is lost and the provider turn can
stay stored as running. The new early return at `adapter.ts:2270` lets the next message recover, but not while a
subagent runs, when recovery is still refused and the thread stays wedged. This comes from reading the code; it was not
run.
Request: end a rejected `turn/start` through its own terminal as well, or name it as an open defect in the pull request
description.
If declined: an ordinary message that Muse refuses still hides the reason, and can still wedge a thread with background
work.

Other sites checked: `start` has two callers, `startTurn` and `compactThread`. The three server callers of
`interruptTurn` with `requestRuntimeRestart` (`ProviderTurnControlService.ts:227`, `ProviderTurnStartService.ts:753`,
`RunExecutionService.ts:1570`) all accept success for an ended turn. No page under `docs/` states the old behavior.

## Item 8: cases added at one site

none. The range holds one commit, so no member reaches the three changes the screen asks for.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| The existing no-op test repeats the new no-op row | Substantive | `adapter.test.ts:1652` | 3 |
| No test for a host that dies while the compaction request is pending | Substantive | `adapter.ts:2086` | 3 |
| The setup `holdReportTurn` extracts is still written out in two existing tests | Substantive | `adapter.test.ts:363` | 3a |
| A rejected `turn/start` still loses its reason | Substantive | `adapter.ts:2090` | 7 |

Not done: `comment-drift.py` printed nothing for these TypeScript files, so changed members were read by hand; the
doc-comment skill, `english-developer-style`, `change-description-authoring`, and `root-cause-fix` are not installed, so
their checklists were not run.
