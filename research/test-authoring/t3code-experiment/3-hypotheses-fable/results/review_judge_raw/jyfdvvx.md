# Final review: `fix(server): hide rolling resets for untouched Antigravity quotas`

Reviewed diff `base..HEAD` (`a39e58fc`) against `TASK.md`. No open pull request, earlier report, or cross-review
round record was handed over. Installed skill: `test-authoring` (with `references/javascript/vitest.md`). Not
installed: `jsdoc-authoring`, `english-developer-style`, `change-description-authoring`, and `root-cause-fix`; items
referencing them apply only what `final-review` itself states.

## Item 1: comments consistent with the code and with each other

`comment-drift.py` parses JVM files only, so changed TypeScript members and comments were inspected directly:
`SUMMARY_WINDOW_MINS`, `Bucket`, `summaryResetTime` (`// Untouched summary buckets report a rolling full-window
reset.`), `summaryWindows`, `modelWindows` (unchanged), `fetchWindows` (existing `// Merge endpoints...` comment
still holds; added comment at line 281), and the two added fixture option comments (`resolveSummary` at
`antigravityUsageLimits.test.ts:56`, `beforeResponse` at `antigravityUsageLimits.test.ts:58`). No terms are coined
(`untouched`, `rolling`, `tolerance`, and `cadence` all come from `TASK.md` or existing identifiers/comments at `base`,
including `cadence` in `antigravityUsageLimits.ts:148`).

- **Taste** (`apps/server/src/provider/antigravityUsageLimits.ts:281`):
  `// Capture each request after auth, so refresh latency does not widen the tolerance.`
  "Capture each request" drops "time" (the next line captures `requestedAt = yield* Clock.currentTimeMillis`), and
  refresh latency does not widen the fixed 60-second tolerance—capturing before auth shifts the reference timestamp
  earlier by the refresh duration, skewing the window. Changing it to
  `// Capture each request's timestamp after auth so refresh latency does not skew the tolerance window.` states
  accurately what is captured and how auth latency affects the check without forcing a second read against the next
  line.

## Item 2: claimed cases covered

No pull request title or description was handed over, and the change adds no commands to run. Every hunk in `base..HEAD`
serves the claimed change in `TASK.md` and commit `a39e58fc`; no unclaimed behavior, version, or dependency hunks
appear.

Claimed cases from `TASK.md` and commit `a39e58fc`:

- **Omit summary `resetsAt` for untouched 5-hour bucket (`remainingFraction === 1`, no description, within ±60s of
  `requestedAt + 5h`) while keeping window, label, kind, percentage, and duration**:
  - `omits resetsAt while preserving window metadata when an untouched 5h bucket resets at request time plus 5 hours`
  - `omits resetsAt while preserving window metadata when an untouched 5h bucket resets 60 seconds before request time plus 5 hours`
  - `omits resetsAt while preserving window metadata when an untouched 5h bucket resets 60 seconds after request time plus 5 hours`
- **Omit summary `resetsAt` for untouched 7-day (`weekly`) bucket within ±60s of `requestedAt + 7d` while keeping
  window metadata**:
  - `omits resetsAt while preserving window metadata when an untouched weekly bucket resets at request time plus 7 days`
  - `omits resetsAt while preserving window metadata when an untouched weekly bucket resets 60 seconds after request time plus 7 days`
- **Retain `resetsAt` when `remainingFraction` is not exactly 1 (used or > 1)**:
  - `retains resetsAt when a 5h bucket is partially used`
  - `retains resetsAt when a 5h bucket reports remainingFraction above 1`
- **Retain `resetsAt` when the bucket has a description**:
  - `retains resetsAt when an untouched 5h bucket has a description`
- **Retain `resetsAt` when reset is outside the ±60s tolerance**:
  - `retains resetsAt when an untouched 5h bucket resets 60.001 seconds before request time plus 5 hours`
  - `retains resetsAt when an untouched 5h bucket resets 60.001 seconds after request time plus 5 hours`
  - `retains resetsAt when an untouched weekly bucket resets 60.001 seconds after request time plus 7 days`
- **Retain `resetsAt` when the window is not 5-hour or 7-day**:
  - `retains resetsAt when an untouched bucket has an unknown window cadence`
- **Capture time immediately before each summary request, after authentication (including cached-credential probes)**:
  - `measures rolling-reset tolerance from after OAuth authentication`
  - `measures rolling-reset tolerance from before the summary request rather than after its response`
  - `omits rolling resets on subsequent probes that reuse cached OAuth credentials`
- **Model-quota fallback, endpoint merging, endpoints, and User-Agent stay unchanged**:
  - `retains resetsAt for untouched weekly buckets in the model-quota fallback`
  - Existing `falls back to model quotas without inventing a window duration`, `merges quota groups that only one endpoint reports`, and `keeps one endpoint's quotas when the other fails`.

None missing under this item.

## Item 3: boundaries, partitions, and the negative control

**Rule the bug broke** (`test-authoring` §4): omit `resetsAt` on a summary window only when `remainingFraction === 1`,
the bucket has no description, `window` is `"5h"` or `"weekly"`, and `resetTime` is within ±60 seconds of `requestedAt`
(captured immediately before each summary request, after authentication) plus the window duration; otherwise retain
`resetsAt`, and leave model-quota fallback unchanged. Negative controls staying green on `base` are present for every
condition (used fraction `0.99`, fraction `1.01`, described bucket, `-60.001s` / `+60.001s` 5h and `+60.001s` weekly,
unknown `"monthly"` cadence, post-auth and pre-request control buckets, and model-quota fallback). No new test repeats
another—each fails alone on a distinct wrong implementation:

- `5h +0s` (`:319`): fails if omission fires only at the exact `±60_000` boundary on fresh auth.
- `5h -60s` (`:335`): fails on `delta > -60_000 && delta <= 60_000` (strict lower bound) or a +1 min 5h duration error.
- `5h +60s` (`:351`): fails on a -1 min 5h duration error (passes `5h +0s`, `5h -60s`, and all weekly rows).
- `weekly +0s` (`:367`): fails if weekly checks `delta > 0 && delta <= 60_000` (requiring reset strictly after `+7d`).
- `weekly +60s` (`:383`): fails if weekly duration is short by 1 min (`7 * 24 * 60 - 1`) or uses a 0s tolerance.
- `5h 0.99` (`:413`): fails on `remainingFraction <= 1`.
- `5h 1.01` (`:423`): fails on `remainingFraction >= 1` or checking clamped `usedPercent === 0`.
- `5h description` (`:433`): fails if the `description` guard is omitted.
- `5h -60.001s` (`:444`): fails on `delta >= -60_001` or a -1 min 5h tolerance overrun on the negative side.
- `5h +60.001s` (`:454`): fails on `delta <= 60_001` or a wider 5h tolerance.
- `weekly +60.001s` (`:464`): fails if weekly duration is long by 1 min (`7 * 24 * 60 + 1`) or uses a wider weekly tolerance.
- `monthly` (`:474`): fails if unknown windows default to `5h` (`300` mins) instead of `undefined`.
- `after OAuth authentication` (`:495`): fails if `requestedAt` reuses `now` captured before `/token` and `/userinfo`.
- `before the summary request` (`:541`): fails if `requestedAt` is read after the HTTP response arrives.
- `subsequent probes` (`:592`): fails if `requestedAt` is cached with the OAuth token or captured once at probe creation.
- `model-quota fallback` (`:631`): fails if rolling-reset omission is placed inside shared `quotaWindow`.

Two partition gaps remain (from the diff, `test-authoring` §10):

- **Substantive** (`apps/server/src/provider/antigravityUsageLimits.test.ts:433`, exercising
  `apps/server/src/provider/antigravityUsageLimits.ts:47,112`): The test set varies `description` between omitted
  (`undefined`) and `"5-hour rolling quota"`, leaving out the empty string `""` (and blank whitespace `"   "`) that
  `Bucket`'s `description: Schema.optional(Schema.String)` admits (Item 3; `test-authoring` §4). Because
  `summaryResetTime` checks `bucket.description === undefined` (line 112)—unlike `displayName?.trim()` on lines 130 and
  137 of the same file—an untouched bucket carrying `"description": ""` retains its rolling reset. If declined, neither
  treatment of empty descriptions is pinned by tests, and a payload that serializes empty descriptions as `""` silently
  defeats the workaround (or a later switch to `!bucket.description?.trim()` silently changes behavior untested).
  **Request**: confirm whether an empty/blank description counts as having no description (updating line 112 to
  `!bucket.description?.trim()` if so) and add a row with
  `{ bucketId: "gemini-5h", window: "5h", remainingFraction: 1, description: "", resetTime: "2026-10-09T15:00:00Z" }`
  to the corresponding `it.effect.each` table.
- **Substantive** (`apps/server/src/provider/antigravityUsageLimits.test.ts:411`, exercising
  `apps/server/src/provider/antigravityUsageLimits.ts:114`): `resetTime` (`Schema.optional(Schema.String)`) is varied
  across valid timestamps only when `remainingFraction === 1`, leaving its empty/absent (`undefined` / `""`) and invalid
  (`"invalid"`) partitions untested on the path that reaches `summaryResetTime`'s `Date.parse(bucket.resetTime ?? "")`
  (Item 3; `test-authoring` §4). Existing tests with missing `resetTime` (`:179-180`) or `"invalid"` `resetTime`
  (`:281`) all use `remainingFraction` `0.5`, `0.3`, or `2`, so `bucket.remainingFraction === 1` short-circuits before
  line 114 in every test. If declined, a defect in `summaryResetTime` that throws or mishandles missing or malformed
  `resetTime` once `remainingFraction === 1` passes the whole suite and fails at runtime.
  **Request**: add cases for an untouched 5-hour bucket (`remainingFraction: 1`, `window: "5h"`) with `resetTime`
  omitted (or `""`) and with `resetTime: "invalid"`, asserting that the window is returned with `usedPercent: 0` and no
  `resetsAt`.

No pre-existing state migration, pass-through setting to a new consumer, replaced retry/wait mechanism, or changed work
limit is introduced (`60_000` is a matching tolerance; the 10s request and 30s probe timeouts are unchanged).

## Item 3a: level, placement, and the environment

`none`. All new tests exercise the unit's sole exported interface (`makeAntigravityUsageProbe`) in-process with fake
`HttpClient`, `TestClock`, and scoped temp dir, sit inside `describe("Antigravity subscription limits")` in
`apps/server/src/provider/antigravityUsageLimits.test.ts`, extend the existing `fixture` helper instead of copying
setup, and carry no skips (covered by the `apps/server` sharded CI job in `.github/workflows/ci.yml`).

## Item 4: names by content, not by position

`none`. All added test names, parameterized `$name` values, comments, and assertion messages describe their scenario or
input by content rather than by position or ordinal.

## Item 5: the failure report

`none`. Every added assertion compares actual against expected with Vitest matchers that print both operands
(`toStrictEqual`, `toBe`, `toHaveLength`), groups multi-assertion checks with `expect.soft` and distinct input labels,
and identifies parameterized rows via `$name` rather than `%#`.

## Item 6: what the writer says it verified

- **Substantive** (`apps/server/src/provider/antigravityUsageLimits.test.ts:317`; commit `a39e58fc`; `TASK.md`): Neither
  `TASK.md` nor the single-commit message of `a39e58fc` states a red run of the new regression tests on `base` (nor is
  there a test-first commit ahead of the fix) or a diff-scoped mutation verdict (`test-authoring` §1, §5 *A regression
  test never seen red*; needs a run, `test-authoring` §10). The regression tests concerned are the eight cases asserting
  `resetsAt` omission (`omits resetsAt while preserving window metadata when ...` [5 rows], `measures rolling-reset
  tolerance from after OAuth authentication`, `measures rolling-reset tolerance from before the summary request rather
  than after its response`, and `omits rolling resets on subsequent probes that reuse cached OAuth credentials`). If
  declined, there is no recorded evidence that those tests fail on `base` for the reported rolling-reset symptom.
  **Request**: state the red-run output of the new regression tests against `base` (with failing test names/lines, or a
  test-first commit ahead of the fix) or a diff-scoped mutation verdict.

## Item 7: siblings of the change

`none`. Checked all callers of `summaryResetTime` (`antigravityUsageLimits.ts:138`), `summaryWindows` (`:308`),
`quotaWindow` (`:135`, `:166` in `modelWindows` where `fetchAvailableModels` is intentionally unchanged per `TASK.md`),
`fetchWindows` (`:307`, `:312`), and `makeAntigravityUsageProbe` (`AntigravityDriver.ts:392`), sibling provider limit
modules (`claudeUsageLimits.ts`, `codexUsageLimits.ts`, and `packages/provider-*`), all `resetsAt` consumers across web,
mobile, shared, and contracts, and user/internal docs (`docs/user/providers-antigravity.md:138-139`,
`docs/user/usage.md:96,111`); none shares the Antigravity summary rolling-reset defect or contradicts the new behavior.

## Item 8: cases added at one site

`none`. Zero non-test members reached the three-change screen over `base..HEAD` (1 commit touching
`apps/server/src/provider/antigravityUsageLimits.ts`).

## Findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Missing empty-value `description: ""` test; `bucket.description === undefined` treats `""` as described | Substantive | `apps/server/src/provider/antigravityUsageLimits.test.ts:433` | 3 |
| Missing omitted/empty and `"invalid"` `resetTime` cases when `remainingFraction === 1` | Substantive | `apps/server/src/provider/antigravityUsageLimits.test.ts:411` | 3 |
| No red run on `base` or mutation verdict stated for the new regression tests | Substantive | `apps/server/src/provider/antigravityUsageLimits.test.ts:317` | 6 |
| Inline comment says "Capture each request" and "widen the tolerance" instead of request timestamp and skewing the window | Taste | `apps/server/src/provider/antigravityUsageLimits.ts:281` | 1 |

`scripts/comment-drift.py` parses JVM languages only and produced no output for TypeScript, so changed members and
history were inspected manually, and `jsdoc-authoring`, `english-developer-style`, `change-description-authoring`, and
`root-cause-fix` were not installed.
