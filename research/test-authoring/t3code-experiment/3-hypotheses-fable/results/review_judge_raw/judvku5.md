# Final review: `05453795` (`fix(server): hide rolling resets for untouched Antigravity quotas`)

Reviewed `git diff base HEAD` (`64a0d8df..05453795`) against `TASK.md`. No open pull request, earlier report, or review-round record was provided. `test-authoring` is installed; the TypeScript doc-comment skill (`jsdoc-authoring`), `english-developer-style`, `change-description-authoring`, and `root-cause-fix` are not installed, so items owned by those skills file only what `final-review` itself states.

## Item 1: comments consistent with the code and with each other

- **Substantive (`apps/server/src/provider/antigravityUsageLimits.ts:112`, `summaryResetTime`)**: `bucket.description === undefined` carries no comment explaining why a bucket's `description` suppresses the rolling-reset omission, even though `description` is decoded on `Bucket` (line 47) solely for this condition and is never surfaced in `ServerProviderUsageWindow`. The inline comment on line 109 (`// Untouched summary buckets report a rolling full-window reset.`) does not explain what `description` signals in the Antigravity response. If declined, a future reader or refactorer cannot tell why `description` guards the workaround (or whether empty/whitespace descriptions qualify) and risks deleting or breaking the condition. **Request**: add a short comment (or expand line 109) answering why buckets with a `description` keep their `resetTime`.

Checked the remaining comments and terms across `antigravityUsageLimits.ts` and `antigravityUsageLimits.test.ts`: the unchanged comment on `fetchWindows` (line 269) remains true of the new body, the added `fixture` option comments (test lines 56, 58) match `HttpClient.make`, and no added comment or identifier coins an undefined term.

## Item 2: claimed cases covered

`none` — every case claimed in `TASK.md` and commit `05453795` is covered by a named test or verified unchanged in code, and every diff hunk serves the claimed change.

| Claimed case (`TASK.md` / commit `05453795`) | Covering test or verification |
| --- | --- |
| Omit summary reset when `remainingFraction === 1`, no description, and reset is within 60s of request + 5h | `omits resetsAt while preserving window metadata when an untouched 5h bucket resets at request time plus 5 hours`, `…60 seconds before request time plus 5 hours`, `…60 seconds after request time plus 5 hours` |
| Omit summary reset when `remainingFraction === 1`, no description, and reset is within 60s of request + 7 days (`weekly`) | `omits resetsAt while preserving window metadata when an untouched weekly bucket resets at request time plus 7 days`, `…60 seconds after request time plus 7 days` |
| Keep window `id`, `label`, `kind`, percentage, and duration | All five rows of `omits resetsAt while preserving window metadata when $name` (`toStrictEqual([expected])`) |
| Described buckets retain their reset times | `retains resetsAt when an untouched 5h bucket has a description` |
| Used buckets and `remainingFraction !== 1` retain their reset times | `retains resetsAt when a 5h bucket is partially used`, `retains resetsAt when a 5h bucket reports remainingFraction above 1`, plus existing tests (`0.96`, `0.91`, `0`, `0.44`) |
| Resets outside the 60-second tolerance retain their reset times | `retains resetsAt when an untouched 5h bucket resets 60.001 seconds before request time plus 5 hours`, `…60.001 seconds after request time plus 5 hours`, `retains resetsAt when an untouched weekly bucket resets 60.001 seconds after request time plus 7 days` |
| Non-`5h` / non-`weekly` windows retain their reset times | `retains resetsAt when an untouched bucket has an unknown window cadence` |
| Capture time immediately before each summary request, after authentication | `measures rolling-reset tolerance from after OAuth authentication`, `measures rolling-reset tolerance from before the summary request rather than after its response`, `omits rolling resets on subsequent probes that reuse cached OAuth credentials` |
| Model-quota fallback stays unchanged | `retains resetsAt for untouched weekly buckets in the model-quota fallback`; existing `falls back to model quotas without inventing a window duration` |
| Endpoint merging, endpoints, and User-Agent stay unchanged | Unchanged in `apps/server/src/provider/antigravityUsageLimits.ts`; existing `merges quota groups that only one endpoint reports` and `keeps one endpoint's quotas when the other fails` |
| Contract and web/desktop/mobile consumers already support windows without `resetsAt` | Verified optional in `packages/contracts/src/providerUsageLimits.ts:18` and guarded in `packages/shared/src/usageLimits.ts:557-573,611-662`, `apps/web/src/components/usage/UsageLimits.tsx:129,175`, `apps/web/src/components/usage/UsageLimitsPooled.tsx:187`, `apps/mobile/src/features/usage/UsageLimitsPooled.tsx:257,591` |

## Item 3: boundaries, partitions, and the negative control

**Rule the bug broke** (`test-authoring` §4): omit a summary bucket's `resetsAt` (while preserving `id`, `kind`, `label`, `usedPercent`, and `windowDurationMins`) if and only if `remainingFraction === 1`, the bucket has no description, `window` is `"5h"` or `"weekly"`, and `resetTime` is within 60 seconds (inclusive) of the request timestamp (captured immediately before the summary request, after authentication) plus the 5-hour or 7-day duration. Controls that stay green on `base` are present (described, used, `remainingFraction > 1`, outside `±60s`, unknown cadence, and model-quota fallback). Two input-partition gaps remain (both visible **from the diff**, `test-authoring` §10):

- **Substantive (`apps/server/src/provider/antigravityUsageLimits.test.ts:432`, empty `description`)**: `Bucket.description` is `Schema.optional(Schema.String)`, which admits the empty string `""` (and whitespace-only strings), and the test set varies `description` (omitted vs `"5-hour rolling quota"`) without testing `""`. In `apps/server/src/provider/antigravityUsageLimits.ts:112`, `bucket.description === undefined` treats `description: ""` as described and retains the rolling reset, whereas `summaryWindows` trims optional strings for `displayName` (lines 129, 137). If declined, an API response emitting `"description": ""` (or whitespace) on an untouched bucket silently keeps the false rolling countdown, and no test pins the contract for an empty description. **Request**: under the rule above, add a test case for an untouched bucket with an empty description — e.g., `{ bucketId: "gemini-5h", window: "5h", remainingFraction: 1, description: "", resetTime: "2026-10-09T15:00:00Z" }` — and if empty or whitespace-only descriptions count as having no description, change `bucket.description === undefined` to `!bucket.description?.trim()`.
- **Substantive (`apps/server/src/provider/antigravityUsageLimits.test.ts:317`, absent/invalid `resetTime` on an untouched bucket)**: the test set varies `resetTime` (`Schema.optional(Schema.String)`), but every untouched bucket (`remainingFraction: 1`, `window: "5h"` or `"weekly"`) passes a valid ISO timestamp. The only existing invalid-`resetTime` test (`antigravityUsageLimits.test.ts:281`) sets `remainingFraction: 2`, which short-circuits `bucket.remainingFraction === 1` before `Date.parse(bucket.resetTime ?? "")` (`antigravityUsageLimits.ts:114`). If declined, because `fetchWindows` catches errors with `Effect.orElseSucceed(() => [])` (`antigravityUsageLimits.ts:293`), a regression that throws on an absent, empty, or unparseable `resetTime` inside `summaryResetTime` would silently drop the whole summary response without failing any test. **Request**: under the rule above, add test cases for an untouched `5h` bucket with `resetTime` omitted (or `""`) and with an unparseable `resetTime` (e.g., `{ bucketId: "gemini-5h", window: "5h", remainingFraction: 1 }` and `{ bucketId: "gemini-5h", window: "5h", remainingFraction: 1, resetTime: "invalid" }`), asserting that the window is still returned without `resetsAt`.

## Item 3a: level, placement, and the environment

`none` — all new tests exercise the exported `makeAntigravityUsageProbe` in-process with fake HTTP and `TestClock`, sit beside the existing tests in `apps/server/src/provider/antigravityUsageLimits.test.ts`, extend the file's existing `fixture` helper rather than copying setup, and have no optional prerequisites or skips (`test-authoring` §3, §7, §9).

## Item 4: names by content, not by position

`none` — every added identifier, test title, `$name` parameterized case id, comment, and assertion message in `antigravityUsageLimits.ts` and `antigravityUsageLimits.test.ts` names its subject by content rather than by position or ordinal.

## Item 5: the failure report

`none` — every added assertion uses `toStrictEqual`, `toBe`, or `toHaveLength` (with `expect.soft` where multiple fields/buckets are checked in one act), parameterized cases use `$name` rather than `%#`, and the custom messages on the two timing tests add the bucket and offset without repeating the test name or expected values (`test-authoring` §7, `references/javascript/vitest.md`).

## Item 6: what the writer says it verified

- **Substantive (`commit 05453795`, verification evidence)**: neither the commit message (subject line only), the single-commit history (`base..HEAD`), nor `TASK.md` states a red run of the new regression tests on `base` (`64a0d8df`) or a diff-scoped mutation verdict (`test-authoring` §1, §5; bucket: **a run of the suite**, §10). If declined, there is no recorded evidence that the regression tests fail on the base commit for the rolling-reset symptom or kill mutants on the changed lines. **Request**: supply either the failing run of the new tests on `base` (file, test name, and symptom) or a diff-scoped mutation verdict.

## Item 7: siblings of the change

`none` — checked all call sites of `summaryResetTime` (`antigravityUsageLimits.ts:138`), `summaryWindows` (`:308`), `quotaWindow` (`:135`, `:166` in `modelWindows`, explicitly unchanged per `TASK.md`), `fetchWindows` (`:307`, `:312`), and `makeAntigravityUsageProbe` (`AntigravityDriver.ts:392`, test `:134`), plus `docs/user/providers-antigravity.md`, `docs/user/usage.md`, and other provider usage-limit modules; no sibling shares the defect or states contradicted behavior as current.

## Item 8: cases added at one site

`none` — 0 non-test members reached the three-change screen in `base..HEAD` (only commit `05453795` touched `apps/server/src/provider/antigravityUsageLimits.ts`, and no review-round record or previous report exists).

## Findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `bucket.description === undefined` has no comment explaining why a bucket's `description` suppresses rolling-reset omission | Substantive | `apps/server/src/provider/antigravityUsageLimits.ts:112` | 1 |
| Empty string `""` (and whitespace) for `bucket.description` is untested, and `=== undefined` treats `""` as described unlike `displayName?.trim()` | Substantive | `apps/server/src/provider/antigravityUsageLimits.test.ts:432` | 3 |
| Omitted, empty, and unparseable `resetTime` values are untested on untouched (`remainingFraction === 1`) buckets | Substantive | `apps/server/src/provider/antigravityUsageLimits.test.ts:317` | 3 |
| Neither a red run on `base` nor a diff-scoped mutation verdict is stated | Substantive | `commit 05453795` | 6 |

`scripts/comment-drift.py` parses only JVM languages and produced no output for TypeScript, so member drift and history were checked manually and via `git log`; `jsdoc-authoring`, `english-developer-style`, `change-description-authoring`, and `root-cause-fix` are not installed.
