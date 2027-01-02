# Final Review

Change under review: commit `097ee831` (`fix(muse): a declined /compact reports its reason and no longer wedges the thread`) against tag `base` (`622c191e`).
Owner skills installed: `test-authoring` (with `references/javascript/vitest.md`). Not installed: `jsdoc-authoring`, `english-developer-style`, `change-description-authoring`, and `root-cause-fix`; items that refer to those skills file only what `final-review` itself states.

## Item 1: comments consistent with the code and with each other

none — `scripts/comment-drift.py` does not parse TypeScript, so all changed members (`handleNotification`, `start`, and `interruptTurn` in `packages/provider-muse/src/server/adapter.ts`, plus `holdReportTurn`, `startAndCompleteTurn`, and the added tests in `packages/provider-muse/src/server/adapter.test.ts`), their nearby untouched comments (`adapter.ts:1464`, `adapter.ts:2184`, `adapter.ts:2303`), the four added inline comments (`adapter.ts:1387`, `adapter.ts:2065`, `adapter.ts:2076`, `adapter.ts:2269`), and their terminology (`wake`, `held wake`, `report turn`, `compaction`, `terminal`, `Stop`, `continuation`) were checked directly and found consistent with the code and with base vocabulary (`jsdoc-authoring` and `english-developer-style` are not installed).

## Item 2: claimed cases covered

none — every case claimed by `TASK.md` and commit `097ee831` is covered by a named test, no command lines are added or edited by the diff, no hunk changes behavior beyond the claimed fix, and there is no open pull request.

| Claimed case | Covering test(s) |
| --- | --- |
| `session/compact` rejected at admission (e.g. `command rejected: run_active`) ends turn as `failed` and `reusable` with host's reason; `compactThread` succeeds; next turn runs | `ends a compaction that Muse answers with $answer as failed with that reason, and runs the next turn` (`$answer = "a rejection"`, `packages/provider-muse/src/server/adapter.test.ts:1665-1696`) |
| `session/compact` returns `noop` with reason -> ends turn as `failed` and `reusable` with reason; `compactThread` succeeds; next turn runs | `ends a compaction that Muse answers with $answer as failed with that reason, and runs the next turn` (`$answer = "a no-op"`, `adapter.test.ts:1665-1696`) and `reports a no-op compaction as a visible failure and permits another turn` (`adapter.test.ts:1652-1663`) |
| `session/compact` returns unknown status -> ends turn as `failed` and `reusable` with reason; `compactThread` succeeds; next turn runs | `ends a compaction that Muse answers with $answer as failed with that reason, and runs the next turn` (`$answer = "an unknown status"`, `adapter.test.ts:1665-1696`) |
| `compactThread` fails when the request broke the host (e.g. timeout) and breaks the thread | `fails the compaction command and breaks the thread when Muse never answers` (`adapter.test.ts:1698-1713`) |
| `/compact` sent while a background wake runs leaves the wake held for its continuation instead of losing its output when compaction is declined | `keeps a held report's output for its continuation when compaction is declined` (`adapter.test.ts:1715-1756`) |
| While a wake is held, a compaction item naming the wake's run ends the compaction while keeping the wake held | `completes a compaction whose item names the held report turn, which stays held` (`adapter.test.ts:1758-1778`) |
| Stopping a compaction closes the host and drops the held wake | `drops a held report turn when a compaction is stopped` (`adapter.test.ts:1780-1795`) |
| `interruptTurn` with `requestRuntimeRestart: true` succeeds when no turn is active and no background work remains, and the next turn runs | `recovers an already ended turn without error and runs the next turn` (`adapter.test.ts:1798-1810`) |
| `interruptTurn` with `requestRuntimeRestart: true` keeps failing while a wake is held | `refuses to recover an ended turn while Muse holds a report turn` (`adapter.test.ts:1841-1857`) |
| `interruptTurn` with `requestRuntimeRestart: true` keeps failing while an observed subagent still runs | `refuses to recover an ended turn while its subagent still runs` (`adapter.test.ts:1859-1889`) |

## Item 3: boundaries, partitions, and the negative control

The negative controls for all three changed rules are present: accepted compaction (`completes a compaction whose item names the held report turn, which stays held`), non-compact user turn taking a held wake (`lets a user turn take a held Muse report turn, approvals included`), `interruptTurn` without `requestRuntimeRestart` (`refuses to interrupt an ended turn when no recovery is requested`), and recovery refused while a newer turn runs (`refuses to recover an ended turn while a newer turn runs`). Two gaps remain under the rules the change fixes (`test-authoring` §4):

1. **Host disconnect or teardown while `session/compact` is in flight is misclassified as a declined reusable compaction (`Substantive`)** — `packages/provider-muse/src/server/adapter.ts:2086`, alongside `fails the compaction command and breaks the thread when Muse never answers` (`packages/provider-muse/src/server/adapter.test.ts:1698-1713`).
   - Rule (`test-authoring` §4): `compactThread` ends the turn as failed and reusable only when Muse declines compaction on a live host, and fails the command with a `broken` terminal when the request or host breaks.
   - `adapter.ts:2086` catches every error from `request("session/compact", ...)` with `Effect.catch((error) => (broken ? Effect.fail(error) : Effect.succeed(error.detail)))`. A timeout sets `broken = true` synchronously inside `request` (`adapter.ts:386`), which is the only path tested at `adapter.test.ts:1698-1713`. On a host disconnect or unexpected exit (`adapter.ts:1759-1789`), `failHost` is queued asynchronously onto `inbox`, and session teardown (`adapter.ts:1798`) sets `closed = true` without setting `broken`. If the in-flight `session/compact` promise rejects on transport close before `inbox` runs `failHost` (or during teardown), `broken` is still `false`, so `compactThread` succeeds and finishes the turn as `reusable`, and `failHost` later sees `active === undefined`, marks the dead host `relaunchable = true`, emits no `broken` turn terminal, and does not fail `events`.
   - **What goes wrong if declined:** A Muse process crash or pipe close during `/compact` silently settles the turn as `reusable` with a successful `compactThread` instead of failing the command and breaking the thread.
   - **Request:** Update `adapter.ts:2086` so transport/connection failures and a closed or broken host (`closed || broken`) are not swallowed as declined reusable compactions (distinguishing live host rejections from transport errors), and add a test where the host disconnects while `session/compact` is pending, asserting `compactThread` fails and emits a `broken` terminal.

2. **Missing absent-`reason` boundary for `{ status: "noop" }` (`Substantive`)** — `packages/provider-muse/src/server/adapter.test.ts:1665-1696` (`ends a compaction that Muse answers with $answer as failed with that reason, and runs the next turn`).
   - `MuseCompactResult` defines `reason` as optional (`protocol.ts:191`), and the changed `Effect.map` at `adapter.ts:2083` branches on `result.reason ?? "Muse has no context to compact."`. Every `noop` test in `adapter.test.ts` supplies `reason: "no_compactable_history"`, leaving the empty/absent boundary untested (`test-authoring` §4, *Each boundary and its neighbors*).
   - **What goes wrong if declined:** Removing or breaking the fallback message at `adapter.ts:2083` would degrade the failure to the generic `"Muse turn failed."` without failing any test.
   - **Request:** Add a row `{ answer: "a no-op without a reason", response: { status: "noop" }, reason: "Muse has no context to compact." }` to `ends a compaction that Muse answers with $answer as failed with that reason, and runs the next turn` (`adapter.test.ts:1665`).

## Item 3a: level, placement, and the environment

All new tests run in-process against `makeFakeMuse` (the smallest observable level) and sit beside the existing compaction tests in `packages/provider-muse/src/server/adapter.test.ts`. Two shared-setup / duplication findings remain (`test-authoring` §7 Principle 2, §7 Principle 4, §9):

1. **Duplicate `noop` compaction test left beside the new parameterized table (`Substantive`)** — `packages/provider-muse/src/server/adapter.test.ts:1652-1663` (`reports a no-op compaction as a visible failure and permits another turn`) and `packages/provider-muse/src/server/adapter.test.ts:1665-1696` (`ends a compaction that Muse answers with $answer as failed with that reason, and runs the next turn`).
   - The new parameterized test includes `{ answer: "a no-op", response: { status: "noop", reason: "no_compactable_history" }, reason: "no_compactable_history" }`, which runs the identical input, setup, and act as the pre-existing test immediately above it and asserts a strict superset (`settled.providerTurn.status`, `terminal.status`, `terminal.threadDisposition`, `terminal.failure?.message`, and `startConversation`). Under `test-authoring` §4 (*One case per equivalence partition*), §7 Principle 4 (*The form follows the assertions*), and §9 (*A new test takes the shape of its neighbors*), the existing test should join the parameterized table rather than remain as a duplicated copy.
   - **What goes wrong if declined:** Two tests maintain copied setup for the same `noop` input, drifting apart when compaction failure expectations change while the older test asserts less.
   - **Request:** Merge the two tests by removing `reports a no-op compaction as a visible failure and permits another turn` (`adapter.test.ts:1652-1663`) and keeping the `a no-op` row in `ends a compaction that Muse answers with $answer as failed with that reason, and runs the next turn` (`adapter.test.ts:1665-1696`).

2. **`holdReportTurn` hides the `"report-1"` turn ID its callers depend on and leaves an inline copy in an existing test (`Substantive`)** — `packages/provider-muse/src/server/adapter.test.ts:363-378` (`holdReportTurn`), affecting `keeps a held report's output for its continuation when compaction is declined` (`adapter.test.ts:1715-1756`), `completes a compaction whose item names the held report turn, which stays held` (`adapter.test.ts:1758-1778`), `drops a held report turn when a compaction is stopped` (`adapter.test.ts:1780-1795`), and `discards a dead host's pending continuation before relaunching` (`adapter.test.ts:1548-1564`).
   - `holdReportTurn` hardcodes `turnId: "report-1"` at line 376, while lines 1726, 1729, 1745, 1764, and 1767 hardcode `"report-1"` in the test bodies to match it; a reader cannot verify why `"report-1"` matches without jumping 1,350 lines to the helper (`test-authoring` §9 *DAMP over DRY* and §7 Principle 2 *The reader sees each input whole*). Meanwhile, `discards a dead host's pending continuation before relaunching` (`adapter.test.ts:1551-1564`) retains the exact same inline `Deferred` + `makeHarness(..., { continuationRequests })` + `fake.emit("turn/started", ...)` + `Deferred.await` setup (`test-authoring` §9 *A new test uses the helpers the file already has*).
   - **What goes wrong if declined:** Callers rely on a hidden mystery-guest turn ID in the helper, and the copied continuation-setup block at `adapter.test.ts:1551-1564` can drift from `holdReportTurn`.
   - **Request:** Parameterize `holdReportTurn` with `turnId` (and optional `initialNativeThreadId` and `replacement` arguments), pass `"report-1"` explicitly at `adapter.test.ts:1717`, `1760`, and `1782`, and replace the inline copy at `adapter.test.ts:1551-1564` with `holdReportTurn(fake, "dead-host-report", "saved-session", recovery)`.

## Item 4: names by content, not by position

none — all added test names, parameterized `$answer` case labels (`"a rejection"`, `"a no-op"`, `"an unknown status"`), helper names (`holdReportTurn`, `startAndCompleteTurn`), and inline comments identify their subject by content rather than by ordinal or position.

## Item 5: the failure report

No boolean assertions wrap comparisons, no custom assertion messages repeat names or values, and the parameterized test uses `$answer` rather than an index. One failure-report defect applies across the five failure-expecting tests (`test-authoring` §3 *A change to an error or failure path*, §5 *An assertion weakened until it passes*, §7 *Compare error semantics, not message strings*):

1. **Failure tests assert only `result._tag === "Failure"` without checking error semantics (`Substantive`)** — `packages/provider-muse/src/server/adapter.test.ts:1708` (`fails the compaction command and breaks the thread when Muse never answers`), `adapter.test.ts:1820` (`refuses to interrupt an ended turn when no recovery is requested`), `adapter.test.ts:1837` (`refuses to recover an ended turn while a newer turn runs`), `adapter.test.ts:1855` (`refuses to recover an ended turn while Muse holds a report turn`), and `adapter.test.ts:1887` (`refuses to recover an ended turn while its subagent still runs`).
   - Each of these five tests asserts only `assert.strictEqual(..._tag, "Failure")` on an `Effect.Exit`. That passes for any failure including an unexpected defect (`Die`, such as a `TypeError`), and does not verify that the adapter returned the expected typed error (`ProviderAdapterProtocolError` on `compactThread` timeout; `ProviderAdapterInterruptError` wrapping `ProviderAdapterProtocolError` on `interruptTurn` refusals).
   - **What goes wrong if declined:** A regression that throws an unexpected runtime defect instead of the contract's typed adapter error still satisfies `_tag === "Failure"`, leaving all five tests green.
   - **Request:** Assert the expected typed failure on each exit (checking that the exit is a typed `Fail` carrying `ProviderAdapterProtocolError` at line 1708 and `ProviderAdapterInterruptError` with a `ProviderAdapterProtocolError` cause at lines 1820, 1837, 1855, and 1887, including the error/cause in the assertion message on mismatch).

## Item 6: what the writer says it verified

1. **No red run on `base` or mutation verdict recorded for this change's tests (`Substantive`)** — `packages/provider-muse/src/server/adapter.test.ts:1665-1889` (and commit `097ee831`).
   - Commit `097ee831` carries only a one-line subject with no verification evidence. The `Before` output in `TASK.md` records an earlier revision (`f91f8cff62`, 46 tests total) with four different test titles (`ends a compaction whose item names the held wake as its run`, `keeps a running wake held when Muse declines compaction`, `reports a compaction rejected at admission on its own terminal`, `treats recovering an already ended turn as done`), whereas this commit adds 11 test cases under different names (52 tests total in `adapter.test.ts`).
   - **What goes wrong if declined:** There is no recorded evidence that the specific tests committed in `097ee831` actually fail on `base` (`622c191e`) with the bug's symptom (`test-authoring` §1).
   - **Request:** Record the failing test run of `097ee831`'s new tests on `base` (`622c191e`) showing the expected symptoms, or a diff-scoped mutation verdict.

## Item 7: siblings of the change

Call sites of `compactThread` (`ProviderTurnStartService.ts`, `RunExecutionService.ts`), `interruptTurn` with `requestRuntimeRestart` (`ProviderTurnStartService.ts`, `ProviderTurnControlService.ts`, `RunExecutionService.ts`), sibling adapters (`Codex`, `Claude`, `Cursor`, `Pi`), `start` callers (`startTurn`, `compactThread`), and `docs/user/providers-muse.md` were checked and are consistent with this change. Two unpatched siblings sit in `packages/provider-muse/src/server/adapter.ts`:

1. **A background wake starting *during* an active compaction is dropped instead of held (`Substantive`)** — `packages/provider-muse/src/server/adapter.ts:1367` (`handleNotification`).
   - Hunk 2 (`adapter.ts:2065-2067`) establishes that compaction cannot join a running wake and therefore keeps a wake held for its continuation when the wake started before `/compact`. Twenty lines above Hunk 1, `adapter.ts:1366-1367` reads:
     ```ts
     if (active && !active.compact) active.joined.add(params.turnId);
     else if (!active && !wake) {
     ```
     When a wake's `turn/started` arrives *while* a compaction is already active (`active?.compact === true` and `wake === undefined`), both branches are false: the wake is neither joined nor held in `wake`, `continuationRequests.offer` is never called, and its events are dropped at line 1409.
   - **What goes wrong if declined:** A background wake that starts while `/compact` is in flight loses its entire output and never schedules a continuation—the exact symptom Hunk 2 fixes for the opposite ordering.
   - **Request:** Change `else if (!active && !wake)` at `adapter.ts:1367` to `else if ((!active || active.compact) && !wake)` and add a test for a wake starting while a compaction is active (or record it as an open defect).

2. **Session finalizer closes the host without clearing a held `wake` (`Substantive`)** — `packages/provider-muse/src/server/adapter.ts:1796-1805` (`Effect.addFinalizer`).
   - Hunk 5 (`adapter.ts:2294`) adds `wake = undefined;` when stopping a compaction closes the host, matching `failHost` (`adapter.ts:1058`). The session finalizer at `adapter.ts:1796-1805` also tears down the session (`closed = true`, finishes `active`, settles `observedChildren`, shuts down `inbox` and `events`) without clearing `wake = undefined;`.
   - **What goes wrong if declined:** After a session closes while a wake is held, `hasPendingBackgroundWork` (`adapter.ts:2185`) still returns `true`, `continuation.dispatchIfCurrent` (`adapter.ts:1379`) still dispatches a stale continuation, and `interruptTurn` with `requestRuntimeRestart: true` (`adapter.ts:2274`) still refuses recovery.
   - **Request:** Clear `wake = undefined;` in `Effect.addFinalizer` at `adapter.ts:1796-1805` (or record it as an open defect).

## Item 8: cases added at one site

none — `scripts/comment-drift.py --history` does not parse TypeScript, so `git log --no-merges --follow base..HEAD` was checked; 3 members in `packages/provider-muse/src/server/adapter.ts` (`handleNotification`, `start`, `interruptTurn`) each have 1 commit in `base..HEAD` and stop at the 3-change screen (`root-cause-fix` is not installed).

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Host disconnect or teardown during `session/compact` is misclassified as a declined reusable compaction | Substantive | `packages/provider-muse/src/server/adapter.ts:2086` | 3 |
| Missing absent-`reason` boundary case for `{ status: "noop" }` compaction | Substantive | `packages/provider-muse/src/server/adapter.test.ts:1665` | 3 |
| Duplicate `noop` compaction test beside the new parameterized table | Substantive | `packages/provider-muse/src/server/adapter.test.ts:1652` | 3a |
| `holdReportTurn` hides `"report-1"` and leaves an inline copy at `adapter.test.ts:1548-1564` | Substantive | `packages/provider-muse/src/server/adapter.test.ts:363` | 3a |
| Five failure tests assert only `result._tag === "Failure"` without checking error semantics | Substantive | `packages/provider-muse/src/server/adapter.test.ts:1708` | 5 |
| No red run on `base` or mutation verdict recorded for this commit's tests | Substantive | `packages/provider-muse/src/server/adapter.test.ts:1665` | 6 |
| Background wake starting during an active compaction falls through `else if (!active && !wake)` and is dropped | Substantive | `packages/provider-muse/src/server/adapter.ts:1367` | 7 |
| Session finalizer tears down the host without clearing a held `wake` | Substantive | `packages/provider-muse/src/server/adapter.ts:1796` | 7 |

Note: `scripts/comment-drift.py` could not parse the TypeScript files in this change, so drift and history checks were performed manually from the diff and `git log`, and the test suite was not run per the review instructions.
