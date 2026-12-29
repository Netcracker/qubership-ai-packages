# Final review: fix(muse): a declined /compact reports its reason and no longer wedges the thread

Owners not installed in this run directory: `jsdoc-authoring`, `english-developer-style`, `change-description-authoring`, and `root-cause-fix`. Items below cite `test-authoring` (and its `javascript/vitest.md` reference) and otherwise apply only what `final-review` itself states. There is no open pull request and no earlier report.

## Item 1: comments consistent with the code and with each other

none. Checked all four added inline comments in `packages/provider-muse/src/server/adapter.ts` (`:1387`, `:2065`, `:2076`, `:2269`) and all unchanged comments around the edited paths (`handleNotification`, `start`, `hasPendingBackgroundWork`, `interruptTurn`); no doc comments exist on the edited functions, no comment narrates the change or restates a callee's contract, and every term used (`wake`, `held`, `continuation`, `terminal`, `broken`, `Stop`, `compaction`, `report turn`, `recover`) is already present at `base` or used in its ordinary sense.

## Item 2: claimed cases covered

No findings. Every case claimed by `TASK.md` and commit `416257e6` is exercised by a named test, no command lines are added by the diff, and every hunk in `packages/provider-muse/src/server/adapter.ts` corresponds to a claimed change:

- `session/compact` rejected at admission ends the compaction turn as failed and reusable with the host's reason, `compactThread` succeeds, and the next turn runs: `"ends a compaction that Muse answers with a rejection as failed with that reason, and runs the next turn"` (`packages/provider-muse/src/server/adapter.test.ts:1665-1696`).
- `session/compact` returning `noop` ends the compaction turn as failed and reusable with the host's reason, `compactThread` succeeds, and the next turn runs: `"reports a no-op compaction as a visible failure and permits another turn"` (`adapter.test.ts:1652-1663`) and `"ends a compaction that Muse answers with a no-op as failed with that reason, and runs the next turn"` (`adapter.test.ts:1665-1696`).
- `session/compact` returning an unknown status ends the compaction turn as failed and reusable with the status in the failure message, `compactThread` succeeds, and the next turn runs: `"ends a compaction that Muse answers with an unknown status as failed with that reason, and runs the next turn"` (`adapter.test.ts:1665-1696`).
- `compactThread` still fails and breaks the thread when the request breaks the host (timeout): `"fails the compaction command and breaks the thread when Muse never answers"` (`adapter.test.ts:1698-1713`).
- A `/compact` sent while a background wake is held leaves the wake held for its continuation instead of losing its output when compaction is declined: `"keeps a held report's output for its continuation when compaction is declined"` (`adapter.test.ts:1715-1756`).
- While a wake is held, a compaction item naming the wake's run still ends the compaction while leaving the wake held: `"completes a compaction whose item names the held report turn, which stays held"` (`adapter.test.ts:1758-1778`).
- Stopping a compaction closes the host and drops the held wake: `"drops a held report turn when a compaction is stopped"` (`adapter.test.ts:1780-1796`).
- `interruptTurn` with `requestRuntimeRestart: true` succeeds when no Muse turn is active and no background work remains: `"recovers an already ended turn without error and runs the next turn"` (`adapter.test.ts:1798-1810`).
- `interruptTurn` with `requestRuntimeRestart: true` keeps failing while background work remains (held wake or observed subagent): `"refuses to recover an ended turn while Muse holds a report turn"` (`adapter.test.ts:1841-1857`) and `"refuses to recover an ended turn while its subagent still runs"` (`adapter.test.ts:1859-1889`).

## Item 3: boundaries, partitions, and the negative control

Negative controls are present for all three changes: accepted compaction (`adapter.test.ts:1623`, `:1758`), compaction timeout (`:1698`), an ordinary user turn still taking a held wake (`:1154`), and `interruptTurn` refusing when `requestRuntimeRestart` is omitted (`:1812`), while a newer turn runs (`:1824`), while a wake is held (`:1841`), or while a subagent runs (`:1859`). Four findings remain:

1. **Duplicate no-op compaction test (Substantive)** — `packages/provider-muse/src/server/adapter.test.ts:1652` and `packages/provider-muse/src/server/adapter.test.ts:1665-1696`.
   - Concerns `"reports a no-op compaction as a visible failure and permits another turn"` (`:1652-1663`) and the `"a no-op"` row of `"ends a compaction that Muse answers with $answer as failed with that reason, and runs the next turn"` (`:1671-1675`).
   - Both tests queue the exact same `{ status: "noop", reason: "no_compactable_history" }` response, call `compactThread`, assert `terminal.status === "failed"` and `terminal.threadDisposition === "reusable"`, and start the next turn (`startConversation(harness, fake, 2)`). No wrong implementation fails `:1652` while passing the `"a no-op"` row of `:1665` (which asserts a strict superset: it also checks `provider_turn.updated` status `"failed"` and `terminal.failure?.message` containing `"no_compactable_history"`), and `"a no-op"` is not a negative control (`test-authoring` §7 principle 3) because it shares the declined-compaction outcome.
   - If declined, both tests fail together on every change to no-op compaction and have to be edited together (`final-review` Item 3; `test-authoring` §9, *A new test takes the shape of its neighbors*).
   - **Request:** Merge `"reports a no-op compaction as a visible failure and permits another turn"` into the parameterized test at `:1665-1696` by removing the redundant test at `:1652-1663`.

2. **Host disconnect/exit or session close during `session/compact` is swallowed as a declined compaction (Substantive)** — `packages/provider-muse/src/server/adapter.ts:2086`.
   - Concerns `Effect.catch((error) => (broken ? Effect.fail(error) : Effect.succeed(error.detail)))` inside `start` (`adapter.ts:2077-2089`).
   - On the host-broken/closed axis of the declined-compaction rule (`test-authoring` §4, *A bug fix is tested over the rule the bug broke*), only `TimeoutError` inside `request()` (`adapter.ts:390`) sets `broken = true` before the effect fails. When the Muse host disconnects or exits while `session/compact` is in flight, `created.connection.closed` (`:1765`) and `created.exited` (`:1785`) only enqueue `{ type: "failure" }` into `inbox`; `broken = true` is not set until the `inbox` fiber dequeues it and runs `failHost`. If the pending `session/compact` command promise rejects before `inbox` runs `failHost`, `broken` is still `false`, so `Effect.catch` returns `Effect.succeed(error.detail)`, finishes the turn with `threadDisposition: "reusable"`, and succeeds `compactThread`; `failHost` then sees `active === undefined`, marks `relaunchable = true`, and skips emitting a `"broken"` terminal and failing `events`. Likewise, during session teardown (`:1798`), `closed` is `true` while `broken` stays `false`, so a rejected in-flight `session/compact` also resolves `compactThread` as success. On `base`, both paths failed `compactThread`.
   - If declined, a host crash, transport close, or session teardown during `session/compact` can emit a reusable failure terminal and succeed `compactThread` instead of failing the command and breaking the thread.
   - **Request:** Fail `compactThread` whenever `broken || closed` or the rejection came from host transport closure/exit rather than a live host declining the command (do not rely solely on `broken` being flipped ahead of command rejection by the `inbox` fiber), and add a test where the host disconnects while `session/compact` is pending.

3. **The four `interruptTurn` refusal tests assert only `result._tag === "Failure"` without error semantics or preserved state (Substantive)** — `packages/provider-muse/src/server/adapter.test.ts:1812` (`:1812-1889`).
   - Concerns `"refuses to interrupt an ended turn when no recovery is requested"` (`:1812`), `"refuses to recover an ended turn while a newer turn runs"` (`:1824`), `"refuses to recover an ended turn while Muse holds a report turn"` (`:1841`), and `"refuses to recover an ended turn while its subagent still runs"` (`:1859`).
   - Each test asserts only `assert.strictEqual(result._tag, "Failure")` and checks neither the error semantics (`ProviderAdapterInterruptError` / `ProviderAdapterProtocolError`) nor the post-failure state (`test-authoring` §3, table row *A change to an error or failure path*; §5, *An assertion weakened until it passes*). In contrast to neighboring refusal tests in the same file (`:1417`, `:1453`, `:1647`), `:1824` never verifies that no `turn/interrupt` was sent or that the newer turn remains active, and `:1841` and `:1859` never verify that `hasPendingBackgroundWork` remains `true` and the host stayed open (`fake.closeCount() === 0`).
   - If declined, a bug that throws an unrelated error while sending a stray `turn/interrupt`, dropping `wake`, clearing `observedChildren`, or closing the host still passes all four tests.
   - **Request:** Assert the error type and the state preserved after each refused `interruptTurn` (no `turn/interrupt` call and no host close; active turn intact in `:1824`; `hasPendingBackgroundWork` still `true` in `:1841` and `:1859`).

4. **Single `Effect.yieldNow` instead of observing the held wake before refusing recovery (Taste)** — `packages/provider-muse/src/server/adapter.test.ts:1847`.
   - Concerns `"refuses to recover an ended turn while Muse holds a report turn"` (`:1841-1857`).
   - After `fake.emit("turn/started", { turnId: "report-1" })`, the test runs `yield* Effect.yieldNow;` and immediately calls `interruptTurn` without observing that the `inbox` fiber actually set `wake` (unlike `holdReportTurn`, which awaits `continuationRequests.offer`, or asserting `hasPendingBackgroundWork` is `true` first; `test-authoring` §8).
   - Waiting on an observable condition (`continuationRequests.offer` via a `Deferred` or verifying `hasPendingBackgroundWork` is `true` before calling `interruptTurn`) improves determinism if an asynchronous step is ever added ahead of `wake = held` in `handleNotification`.
   - **Request:** Replace the bare `yield* Effect.yieldNow;` with awaiting the continuation offer (or asserting `hasPendingBackgroundWork` is `true` once the notification is processed) before invoking `interruptTurn`.

## Item 3a: level, placement, and the environment

All new tests run at the smallest observable level (in-process `@effect/vitest` tests with `makeFakeMuse` and `TestClock`, matching neighboring tests), sit directly beside the existing compaction tests in `packages/provider-muse/src/server/adapter.test.ts`, and introduce no skips or external service dependencies. One taste finding:

1. **`holdReportTurn` hides the `"report-1"` turn id that its callers' assertions depend on (Taste)** — `packages/provider-muse/src/server/adapter.test.ts:363`.
   - Concerns helper `holdReportTurn` (`:363-378`) and its callers `"keeps a held report's output for its continuation when compaction is declined"` (`:1718`) and `"completes a compaction whose item names the held report turn, which stays held"` (`:1761`).
   - `holdReportTurn(fake)` hardcodes `turnId: "report-1"` internally and returns only `{ harness, continuation }`, while both callers emit `item/completed` and `turn/completed` with `turnId: "report-1"` and depend on that id matching the hidden literal (`test-authoring` §9, *DAMP over DRY*; §7 principle 2, *The reader sees each input whole*).
   - Passing `turnId` as an argument (e.g., `holdReportTurn(fake, "report-1")`) or returning `turnId` from `holdReportTurn` lets a reader verify the matching turn id in each test body without reading the helper.
   - **Request:** Pass `turnId` into `holdReportTurn` (or return it from `holdReportTurn`) so callers do not rely on a hidden `"report-1"` literal.

## Item 4: names by content, not by position

none. Checked every added test name, parameterized `$answer` case label (`a rejection`, `a no-op`, `an unknown status`), helper name (`holdReportTurn`, `startAndCompleteTurn`), and inline comment in `adapter.ts` and `adapter.test.ts`; all name by content with no ordinals or positional references.

## Item 5: the failure report

none. Checked all 15 added assertions in `packages/provider-muse/src/server/adapter.test.ts:1665-1889` against `test-authoring` §7 and `javascript/vitest.md`; none wraps a comparison in a boolean assertion, operand order is actual-then-expected throughout, no assertion message repeats a test name or operand, and parameterized case titles interpolate `$answer` by content rather than an index.

## Item 6: what the writer says it verified

1. **No red-on-base run or mutation verdict for the tests in this change (Substantive)** — `packages/provider-muse/src/server/adapter.test.ts:1665` (commit `416257e6`, `TASK.md:22-30`).
   - Commit `416257e6` carries only a one-line subject with no verification record. `TASK.md:22-30` includes a Before/After Vitest output from commit `f91f8cff62` (`4 failed | 2 passed | 40 skipped (46)`), but the four failing test titles it lists (`ends a compaction whose item names the held wake as its run`, `keeps a running wake held when Muse declines compaction`, `reports a compaction rejected at admission on its own terminal`, `treats recovering an already ended turn as done`) do not exist in `HEAD`, which adds 12 differently named test cases in `packages/provider-muse/src/server/adapter.test.ts:1665-1889`. Neither a failing run on `base` (`e23c0e9d`) nor a mutation verdict is recorded for the tests actually shipped in `HEAD` (`test-authoring` §1, §5 *A regression test never seen red*).
   - If declined, there is no evidence that the added regression tests fail with the bug's symptom against `adapter.ts` at `base` (`e23c0e9d`).
   - **Request:** Record the failing run of the added tests (`adapter.test.ts:1665-1889`) on `base` (`e23c0e9d`), or a mutation verdict scoped to the diff.

## Item 7: siblings of the change

Checked all call sites and siblings: `finish` (`adapter.ts:1069`, `:1420`, `:1488`, `:1800`, `:2068`, `:2089`, `:2130`, `:2295`), `wake` writers/clearers (`adapter.ts:1058`, `:1370`, `:1383`, `:2067`, `:2294`), `compactThread` server callers (`ProviderTurnStartService.ts:318`, `:333`, `:1597`; `RunExecutionService.ts:1731`), `interruptTurn` callers and sibling adapters (`ProviderTurnControlService.ts:227`; `ProviderTurnStartService.ts:753`; `RunExecutionService.ts:1570`; `ClaudeAdapterV2.ts:11458`; `CodexAdapterV2.ts:7395`; `provider-cursor/src/server/adapter.ts:2690`; `provider-pi/src/server/adapter.ts:2928`), and `docs/user/providers-muse.md` (plus all `muse` hits in `docs/`). One sibling defect found:

1. **Session teardown finalizer closes the host without clearing `wake` (Substantive)** — `packages/provider-muse/src/server/adapter.ts:1796` (`:1796-1805`).
   - The change clears `wake = undefined;` when stopping a compaction closes the host (`adapter.ts:2294`), matching `failHost` (`adapter.ts:1058`). The sibling session teardown finalizer at `adapter.ts:1796-1805` sets `closed = true`, finishes `active`, calls `settleObservedChildren("cancelled")`, and shuts down `inbox` and `events`, but never clears `wake = undefined`.
   - If declined, closing a Muse session while a background wake is held leaves any previously offered continuation's `dispatchIfCurrent` (`adapter.ts:1379`, which checks `wake === held`) dispatching against the closed session, and leaves `hasPendingBackgroundWork` (`adapter.ts:2187`) returning `true`.
   - **Request:** Clear `wake = undefined;` in the session finalizer at `packages/provider-muse/src/server/adapter.ts:1796-1805` (or record it as an open defect).

## Item 8: cases added at one site

none. Inspected `packages/provider-muse/src/server/adapter.ts` over `base..HEAD` with `git --literal-pathspecs log --no-merges --follow --format='%h %s' base..HEAD -- packages/provider-muse/src/server/adapter.ts`; the range has 1 commit (`416257e6`) with no uncommitted edits, no prior report, and no review-rounds record, so 0 members reached the three-change screen.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Existing no-op compaction test duplicates the new parameterized `"a no-op"` row | Substantive | `packages/provider-muse/src/server/adapter.test.ts:1652` | 3 |
| `session/compact` `Effect.catch` swallows host disconnect/exit and session close as declined compaction | Substantive | `packages/provider-muse/src/server/adapter.ts:2086` | 3 |
| The four `interruptTurn` refusal tests assert only `result._tag === "Failure"` without error semantics or post-failure state | Substantive | `packages/provider-muse/src/server/adapter.test.ts:1812` | 3 |
| No red-on-base run or mutation verdict recorded for the 12 test cases actually added in `HEAD` | Substantive | `packages/provider-muse/src/server/adapter.test.ts:1665` | 6 |
| Session teardown finalizer closes the host without clearing `wake = undefined` | Substantive | `packages/provider-muse/src/server/adapter.ts:1796` | 7 |
| Held-report refusal test uses bare `Effect.yieldNow` instead of observing the wake state | Taste | `packages/provider-muse/src/server/adapter.test.ts:1847` | 3 |
| `holdReportTurn` hides `"report-1"` while callers rely on matching that literal | Taste | `packages/provider-muse/src/server/adapter.test.ts:363` | 3a |

`scripts/comment-drift.py` (both default and `--history` modes) only parses JVM sources (`.java`, `.kt`, `.kts`, `.groovy`, `.scala`) and therefore produced no output for TypeScript (`*.ts`); the diff and `git log` were inspected directly instead, and the uninstalled owner skills (`jsdoc-authoring`, `english-developer-style`, `change-description-authoring`, `root-cause-fix`) could not be loaded.
