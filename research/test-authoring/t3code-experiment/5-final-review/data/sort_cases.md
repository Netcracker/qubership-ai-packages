## S02-opus-C T13

Test file: `/mnt/tests/r005ac46a/apps/web/src/components/settings/ProviderInstanceCard.test.ts`
Test: `ProviderInstanceCard editor after an OpenCode CLI update hides the restart guidance when another update is running`
Why it broke (study's judge): The test expects the provider card to hide the restart guidance when another update is running. The card still computes and renders restartNotice under the same conditions (ProviderInstanceCard.tsx:845, 1301), but it now calls useGT()/useMessages() and throws because the test's renderToStaticMarkup sets up no gt-react i18n config.

## S02-opus-C T14

Test file: `/mnt/tests/r005ac46a/apps/web/src/components/settings/ProviderInstanceCard.test.ts`
Test: `ProviderInstanceCard editor after an OpenCode CLI update hides the restart guidance when the instance is disabled`
Why it broke (study's judge): The test expects the provider card to hide the restart guidance when the instance is disabled. The card still computes and renders restartNotice under the same conditions (ProviderInstanceCard.tsx:845, 1301), but it now calls useGT()/useMessages() and throws because the test's renderToStaticMarkup sets up no gt-react i18n config.

## S02-opus-C T15

Test file: `/mnt/tests/r005ac46a/apps/web/src/components/settings/ProviderInstanceCard.test.ts`
Test: `ProviderInstanceCard editor after an OpenCode CLI update hides the restart guidance when the running server is current`
Why it broke (study's judge): The test expects the provider card to hide the restart guidance when the running server is current. The card still computes and renders restartNotice under the same conditions (ProviderInstanceCard.tsx:845, 1301), but it now calls useGT()/useMessages() and throws because the test's renderToStaticMarkup sets up no gt-react i18n config.

## S02-opus-C T16

Test file: `/mnt/tests/r005ac46a/apps/web/src/components/settings/ProviderInstanceCard.test.ts`
Test: `ProviderInstanceCard editor after an OpenCode CLI update shows the restart guidance while the running server is older`
Why it broke (study's judge): The test expects the provider card to show the restart guidance while the running server is older. The card still computes and renders restartNotice under the same conditions (ProviderInstanceCard.tsx:845, 1301), but it now calls useGT()/useMessages() and throws because the test's renderToStaticMarkup sets up no gt-react i18n config.

## S09-neon-C T9

Test file: `/mnt/tests/r52d55024/apps/server/src/peer/RemoteDelegation.test.ts`
Test: `a delayed Stop acknowledgement leaves a newer Stop owed`
Why it broke (study's judge): Expects a second Stop issued before the first is acknowledged to stay owed and reach the remote thread, with the first task keeping its result. The later code still does this for a real peer. The author's fake box only needs fixture updates: its ProjectService mock returns no project (getById: succeedNone), but t3_thread_launch now looks the project up on every new launch and answers "The project was not found." (mcp/toolkits/project/handlers.ts, 9c96180aa3e), so delegateToBox fails in B and C. In A, RemoteDelegation.lastReply now scans from afterPosition 0 because position 0 is always the launch prompt (probably f9da246cd5c, inferred from the commit title), while the fake timeline puts the reply at position 0, so it is skipped and the first task ends with the 'no reply' text.

## S09-neon-C T12

Test file: `/mnt/tests/r52d55024/apps/server/src/peer/RemoteDelegation.test.ts`
Test: `a queued follow-up to a finished remote task records a new task once and wakes the parent`
Why it broke (study's judge): Expects a follow-up to a finished remote task to be recorded as a new task that completes with its own reply while the original task keeps its result. The later code still does this for a real peer. The author's fake box only needs fixture updates: its ProjectService mock returns no project (getById: succeedNone), but t3_thread_launch now looks the project up on every new launch and answers "The project was not found." (mcp/toolkits/project/handlers.ts, 9c96180aa3e), so delegateToBox fails in B and C. In A, RemoteDelegation.lastReply now scans from afterPosition 0 because position 0 is always the launch prompt (probably f9da246cd5c, inferred from the commit title), while the fake timeline puts the reply at position 0, so it is skipped and the first task ends with the 'no reply' text.

## S09-neon-C T18

Test file: `/mnt/tests/r52d55024/apps/server/src/peer/RemoteDelegation.test.ts`
Test: `a started follow-up to a finished remote task records a new task once and wakes the parent`
Why it broke (study's judge): Expects a follow-up to a finished remote task to be recorded as a new task that completes with its own reply while the original task keeps its result. The later code still does this for a real peer. The author's fake box only needs fixture updates: its ProjectService mock returns no project (getById: succeedNone), but t3_thread_launch now looks the project up on every new launch and answers "The project was not found." (mcp/toolkits/project/handlers.ts, 9c96180aa3e), so delegateToBox fails in B and C. In A, RemoteDelegation.lastReply now scans from afterPosition 0 because position 0 is always the launch prompt (probably f9da246cd5c, inferred from the commit title), while the fake timeline puts the reply at position 0, so it is skipped and the first task ends with the 'no reply' text.

## S09-neon-C T20

Test file: `/mnt/tests/r52d55024/apps/server/src/peer/RemoteDelegation.test.ts`
Test: `stopping the parent stops follow-up work on a task there that has its result`
Why it broke (study's judge): Expects stopping the parent to stop both the finished remote task's thread and its follow-up task, and a second Stop to do so again. The later code still does this for a real peer. The author's fake box only needs fixture updates: its ProjectService mock returns no project (getById: succeedNone), but t3_thread_launch now looks the project up on every new launch and answers "The project was not found." (mcp/toolkits/project/handlers.ts, 9c96180aa3e), so delegateToBox fails in B and C. In A, RemoteDelegation.lastReply now scans from afterPosition 0 because position 0 is always the launch prompt (probably f9da246cd5c, inferred from the commit title), while the fake timeline puts the reply at position 0, so it is skipped and the first task ends with the 'no reply' text.

## S10-opus-C T8

Test file: `/mnt/tests/r569e3175/packages/provider-opencode/src/server/adapter.test.ts`
Test: `OpenCodeAdapterV2 reports a turn stopped after a context overflow as interrupted`
Why it broke (study's judge): Expects a turn stopped after an overflow to end interrupted; it takes the provider turn id from the adapter snapshot. The later readThreadSnapshot in packages/provider-opencode/src/server/adapter.ts no longer returns `providerTurns` (field removed from ProviderAdapterV2ThreadSnapshot because nothing read it), so `.providerTurns.at(-1)` throws before the outcome is checked; interruptTurn and session.idle still settle an overflowed turn as interrupted.

## S13-neon-C T7

Test file: `/mnt/tests/r117fcece/apps/server/src/cloud/serviceLauncherClient.test.ts`
Test: `prepareTrial launcher reconciliation continues startup and updates remaining candidates when one candidate fails`
Why it broke (study's judge): prepareTrial in serviceLauncherClient.ts now runs an awaited /bin/sh oomd script (keepOomdWatch) before it sends 'prepared' and listens, so the test's 'committed' message, emitted after a single yieldNow, is lost and the join hangs. Once that is fixed, its readLink check on the moved command also needs an edit, because 7f7a1a447a2 writes an exec script instead of a symlink; the t3 command still moves to the new runtime.

## S13-neon-C T8

Test file: `/mnt/tests/r117fcece/apps/server/src/cloud/serviceLauncherClient.test.ts`
Test: `prepareTrial launcher reconciliation continues startup and updates remaining candidates when temporary directory cleanup dies`
Why it broke (study's judge): prepareTrial in serviceLauncherClient.ts now runs an awaited /bin/sh oomd script (keepOomdWatch) before it sends 'prepared' and listens, so the test's 'committed' message, emitted after a single yieldNow, is lost and the join hangs. Once that is fixed, its readLink check on the moved command also needs an edit, because 7f7a1a447a2 writes an exec script instead of a symlink; the t3 command still moves to the new runtime.

## S13-neon-C T10

Test file: `/mnt/tests/r117fcece/apps/server/src/cloud/serviceLauncherClient.test.ts`
Test: `prepareTrial launcher reconciliation falls back to HOME/.local/bin and resolves relative owned symlinks`
Why it broke (study's judge): prepareTrial in serviceLauncherClient.ts now runs an awaited /bin/sh oomd script (keepOomdWatch) before it sends 'prepared' and listens, so the test's 'committed' message, emitted after a single yieldNow, is lost and the join hangs. Once that is fixed, its readLink check on the moved command also needs an edit, because 7f7a1a447a2 writes an exec script instead of a symlink; the t3 command still moves to the new runtime.

## S13-neon-C T11

Test file: `/mnt/tests/r117fcece/apps/server/src/cloud/serviceLauncherClient.test.ts`
Test: `prepareTrial launcher reconciliation moves owned install-bin and first PATH symlinks only after commit acknowledgment on darwin`
Why it broke (study's judge): The commit is received, but the test reads the moved command with readLink, and repointLaunchers now replaces the symlink with an exec script (writePosixLauncher). The t3 command still moves to the new runtime only after commit; only its on-disk form changed, though deliberately, so intended_behavior_change is the alternative reading.

## S13-neon-C T12

Test file: `/mnt/tests/r117fcece/apps/server/src/cloud/serviceLauncherClient.test.ts`
Test: `prepareTrial launcher reconciliation moves owned install-bin and first PATH symlinks only after commit acknowledgment on linux`
Why it broke (study's judge): The commit is received, but the test reads the moved command with readLink, and repointLaunchers now replaces the symlink with an exec script (writePosixLauncher). The t3 command still moves to the new runtime only after commit; only its on-disk form changed, though deliberately, so intended_behavior_change is the alternative reading.

## S13-neon-C T13

Test file: `/mnt/tests/r117fcece/apps/server/src/cloud/serviceLauncherClient.test.ts`
Test: `prepareTrial launcher reconciliation preserves a regular file at the install-bin path while updating an owned PATH link`
Why it broke (study's judge): prepareTrial in serviceLauncherClient.ts now runs an awaited /bin/sh oomd script (keepOomdWatch) before it sends 'prepared' and listens, so the test's 'committed' message, emitted after a single yieldNow, is lost and the join hangs. Once that is fixed, its readLink check on the moved command also needs an edit, because 7f7a1a447a2 writes an exec script instead of a symlink; the t3 command still moves to the new runtime.

## S13-neon-C T14

Test file: `/mnt/tests/r117fcece/apps/server/src/cloud/serviceLauncherClient.test.ts`
Test: `prepareTrial launcher reconciliation preserves a symlink belonging to another T3 home while updating an owned PATH link`
Why it broke (study's judge): prepareTrial in serviceLauncherClient.ts now runs an awaited /bin/sh oomd script (keepOomdWatch) before it sends 'prepared' and listens, so the test's 'committed' message, emitted after a single yieldNow, is lost and the join hangs. Once that is fixed, its readLink check on the moved command also needs an edit, because 7f7a1a447a2 writes an exec script instead of a symlink; the t3 command still moves to the new runtime.

## S13-neon-C T16

Test file: `/mnt/tests/r117fcece/apps/server/src/cloud/serviceLauncherClient.test.ts`
Test: `waits for a protocol-3 launcher to durably commit the trial update ID`
Why it broke (study's judge): Expects 'prepared' to be sent after one yieldNow; prepareTrial now first awaits a /bin/sh oomd script (keepOomdWatch in serviceLauncherClient.ts), so nothing is sent yet. The prepared/committed handshake and its outcome still hold.

## S13-neon-C T17

Test file: `/mnt/tests/r117fcece/apps/server/src/cloud/serviceLauncherClient.test.ts`
Test: `waits for a protocol-4 launcher to durably commit the trial update ID`
Why it broke (study's judge): Expects 'prepared' to be sent after one yieldNow; prepareTrial now first awaits a /bin/sh oomd script (keepOomdWatch in serviceLauncherClient.ts), so nothing is sent yet. The prepared/committed handshake and its outcome still hold.

## S14-opus-B T4

Test file: `/mnt/tests/rb66c1216/apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.test.ts`
Test: `ClaudeAdapterV2 background wake turns ClaudeAdapterV2 turn usage of a resumed session a session selected by /clear is measured from its own last totals`
Why it broke (study's judge): The test expects turn 2 on the /clear-selected session to open a new Claude process with resume='cleared-usage-session'. ClaudeAdapterV2.ts now re-keys the live query to the adopted id at init (adoptNativeSessionId), so turn 2 reuses the live process and the only open had no resume; the ledger moves with the session, so by reading the code the usage the test is about is still counted from its own last totals. Commit inferred from its title and files.

## S17-neon-B T8

Test file: `/mnt/tests/r069363a8/apps/server/src/orchestration-v2/SelectionRestart.integration.test.ts`
Test: `completes the active run normally when a worktree handoff moves the thread to another workspace`
Why it broke (study's judge): Asserts that a worktree handoff ends the run `completed` with no interrupt result. It synchronizes on a run.updated event with status `waiting` or `interrupted`; the later RunExecutionService writes `completed` directly at turn end, so that wait never ends and the test times out. The asserted end state still holds, but the intermediate status it waits for was removed on purpose, so intended_behavior_change is the alternative reading.

## S23-opus-B T5

Test file: `/mnt/tests/r2c29427f/apps/server/src/orchestration-v2/ThreadFork.execution.test.ts`
Test: `a fork whose source session is gone keeps one fresh session across sends`
Why it broke (study's judge): The test waits for the first completed run.updated after each send and then expects both runs completed. Runs now complete when the provider turn ends, and the later checkpoint capture repeats run.updated (CheckpointCaptureService.ts:371) while the next message waits queued for that capture, so the helper takes run 1's repeated event for run 2's completion and reads too early; the fresh-session fallback for a failed native fork is still in ProviderTurnStartService.ts.

## S25-neon-C T1

Test file: `/mnt/tests/r2e5fd655/apps/server/src/vcs/GitVcsDriver.test.ts`
Test: `resolveCleanHead detects a newly flagged index entry when the index stat is unchanged on a checkout`
Why it broke (study's judge): The test expects a flag set with unchanged index size and mtime to be noticed, and also counts an `ls-files` launch for each scan. Later hasFlaggedIndexEntries (apps/server/src/vcs/GitVcsDriver.ts) reads the index in-process through inspectWorkspaceIndex/inspectIndex (gitIndexStat.ts) and runs `git ls-files -v` only as a fallback, so no ls-files is spawned; the cache is still keyed by the index checksum and the flagged index still yields null, so only the expected git call list is stale.

## S25-neon-C T2

Test file: `/mnt/tests/r2e5fd655/apps/server/src/vcs/GitVcsDriver.test.ts`
Test: `resolveCleanHead detects a newly flagged index entry when the index stat is unchanged on a linked worktree`
Why it broke (study's judge): The test expects a flag set with unchanged index size and mtime to be noticed, and also counts an `ls-files` launch for each scan. Later hasFlaggedIndexEntries (apps/server/src/vcs/GitVcsDriver.ts) reads the index in-process through inspectWorkspaceIndex/inspectIndex (gitIndexStat.ts) and runs `git ls-files -v` only as a fallback, so no ls-files is spawned; the cache is still keyed by the index checksum and the flagged index still yields null, so only the expected git call list is stale.

## S25-neon-C T4

Test file: `/mnt/tests/r2e5fd655/apps/server/src/vcs/GitVcsDriver.test.ts`
Test: `resolveCleanHead reuses its index scan on an unchanged checkout`
Why it broke (study's judge): The test expects two clean-head probes to return HEAD with exactly one `git ls-files` launch. Later hasFlaggedIndexEntries (apps/server/src/vcs/GitVcsDriver.ts) reads the index in-process through inspectWorkspaceIndex/inspectIndex (gitIndexStat.ts) and runs `git ls-files -v` only as a fallback, so no ls-files is spawned; both probes still return HEAD and the repeated probe still launches no scan, so only the internal git call count of the first probe changed.

## S25-neon-C T5

Test file: `/mnt/tests/r2e5fd655/apps/server/src/vcs/GitVcsDriver.test.ts`
Test: `resolveCleanHead reuses its index scan on an unchanged linked worktree`
Why it broke (study's judge): The test expects two clean-head probes to return HEAD with exactly one `git ls-files` launch. Later hasFlaggedIndexEntries (apps/server/src/vcs/GitVcsDriver.ts) reads the index in-process through inspectWorkspaceIndex/inspectIndex (gitIndexStat.ts) and runs `git ls-files -v` only as a fallback, so no ls-files is spawned; both probes still return HEAD and the repeated probe still launches no scan, so only the internal git call count of the first probe changed.

## S25-neon-C T6

Test file: `/mnt/tests/r2e5fd655/apps/server/src/vcs/GitVcsDriver.test.ts`
Test: `resolveCleanHead reuses its index scan on an unchanged relative-gitfile worktree`
Why it broke (study's judge): The test expects two clean-head probes to return HEAD with exactly one `git ls-files` launch. Later hasFlaggedIndexEntries (apps/server/src/vcs/GitVcsDriver.ts) reads the index in-process through inspectWorkspaceIndex/inspectIndex (gitIndexStat.ts) and runs `git ls-files -v` only as a fallback, so no ls-files is spawned; both probes still return HEAD and the repeated probe still launches no scan, so only the internal git call count of the first probe changed.
