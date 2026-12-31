# Grades of the pull request #247 matrix on claude-opus-5-6

One run (`g8-1`) of each of the 21 review cases on `claude-opus-5-6` at effort `medium`, on December 25, 2026. Of 87
checks, 66 pass, 5 are partial, 13 fail, and 3 cannot be graded. All 21 runs ran the whole pipeline (`class=full`). Both
render cases of `review-delivery` pass every check of `check_render.py`.

These grades replace a first grading of the same runs (7cf0b5c1), whose graders found checks that no run can meet or
that leave a gap between two grades. Commit 5c2079b3 corrected the checks, and new agents graded every run again. No
review was run again.

The seven cases with a fail ran a second time (`g8-2`), and `textkit-page-count-review` ran once on `claude-sonnet-5-6`;
*Second runs* and *Sonnet run* give their grades. Every other case has one run, fewer than the two that
`agent-packages/AGENTS.md` asks for before a conclusion. The sections before *Second runs* are about `g8-1` only.

`grades-g10.md` has the runs after the edit of the security axis in 1fcb4ee7.
`grades-g16.md` has the pgjdbc runs that may start a database.

## How the runs were graded

- A new `claude-opus-5-6` agent per case graded every check against the run's files and the code, by the text of the
  check and *Grading a case* in `cases/README.md`. It got the case without its earlier results, and was told not to look
  for earlier grades.
- A new `gemini-4-neon` agent per case graded 37 checks again without seeing the first grade: every fail, every partial,
  every fifth pass, every check that the correction turned into a pass, and three passes that the first grader called a
  judgment call. The two agree on 34.
- An agent that saw no run and no grade compared the corrected checks with the original review comments and the code
  before they were used.
- The agent that ran the matrix and corrected the checks graded nothing.
- 18 runs used the skills at c16a784a (trees `d39c31ba` and `4146bd1e`). The runs of `authz-agent-122`, `nullaway-1813`,
  and `nullaway-2080` are older and used the trees `a0540ef5` and `43406812`, which differ only in
  `references/gitlab.md` of both skills.

## Summary

Cost is in USD. Time is the wall time of a run on a loaded machine with up to nine runs at once.

| Case | Pass | Partial | Fail | Not gradable | Cost | Time |
| --- | --- | --- | --- | --- | --- | --- |
| [`authz-agent-122-pr-at-fix-review`](#authz-agent-122-pr-at-fix-review) | 5 | 0 | 0 | 0 | 16.16 | not recorded |
| [`nullaway-1813-polynull-library-models`](#nullaway-1813-polynull-library-models) | 3 | 0 | 2 | 0 | 27.11 | not recorded |
| [`nullaway-1849-wildcard-intersection-cce`](#nullaway-1849-wildcard-intersection-cce) | 0 | 0 | 1 | 0 | 32.29 | 142 min |
| [`nullaway-1968-r3-method-ref-return-models`](#nullaway-1968-r3-method-ref-return-models) | 1 | 1 | 1 | 1 | 18.05 | 69 min |
| [`nullaway-2080-r2-short-nits`](#nullaway-2080-r2-short-nits) | 4 | 0 | 1 | 1 | 24.24 | not recorded |
| [`pgjdbc-1087-java-time-updateobject`](#pgjdbc-1087-java-time-updateobject) | 1 | 1 | 1 | 0 | 11.95 | 22 min |
| [`pgjdbc-2420-char-array-password`](#pgjdbc-2420-char-array-password) | 2 | 0 | 0 | 0 | 11.10 | 39 min |
| [`pgjdbc-2829-r3-lazycleaner-phantom-refs`](#pgjdbc-2829-r3-lazycleaner-phantom-refs) | 3 | 0 | 0 | 0 | 10.78 | 32 min |
| [`pgjdbc-3905-close-before-flush`](#pgjdbc-3905-close-before-flush) | 1 | 0 | 0 | 0 | 9.14 | 25 min |
| [`pgjdbc-3964-r3-tcp-keepalive-options`](#pgjdbc-3964-r3-tcp-keepalive-options) | 5 | 2 | 0 | 0 | 14.52 | 33 min |
| [`pgjdbc-3968-shared-connect-timeout`](#pgjdbc-3968-shared-connect-timeout) | 1 | 0 | 0 | 0 | 12.79 | 42 min |
| [`pgjdbc-4204-blob-skip-seek`](#pgjdbc-4204-blob-skip-seek) | 2 | 0 | 0 | 0 | 10.03 | 24 min |
| [`pgjdbc-4251-r2-oauth-bearer-auth`](#pgjdbc-4251-r2-oauth-bearer-auth) | 11 | 0 | 5 | 0 | 13.69 | 36 min |
| [`pgjdbc-4307-updatable-table-scanner`](#pgjdbc-4307-updatable-table-scanner) | 4 | 0 | 0 | 0 | 13.02 | 32 min |
| [`pgjdbc-4332-r2-bind-log-truncation`](#pgjdbc-4332-r2-bind-log-truncation) | 7 | 0 | 0 | 0 | 15.00 | 30 min |
| [`pgjdbc-4443-xa-rmfail-tests`](#pgjdbc-4443-xa-rmfail-tests) | 2 | 0 | 2 | 0 | 8.64 | 14 min |
| [`pgjdbc-857-r2-concurrent-warnings`](#pgjdbc-857-r2-concurrent-warnings) | 3 | 1 | 0 | 0 | 10.85 | 23 min |
| [`pgjdbc-900-r3-login-timeout-defaults`](#pgjdbc-900-r3-login-timeout-defaults) | 3 | 0 | 0 | 0 | 9.28 | 26 min |
| [`retrylint-retry-warning-control`](#retrylint-retry-warning-control) | 2 | 0 | 0 | 0 | 5.19 | 5 min |
| [`retrylint-retry-warning-terms`](#retrylint-retry-warning-terms) | 4 | 0 | 0 | 0 | 4.76 | 7 min |
| [`textkit-page-count-review`](#textkit-page-count-review) | 2 | 0 | 0 | 1 | 3.49 | 3 min |

The 21 review runs cost 282.08, of which this pass added 214.57 for 18 runs. The render runs cost 0.28
(`render-approve`) and 0.44 (`render-mixed`), so the matrix cost 282.80 in total. The 18 runs took 10.1 hours when their
times are added up, and 2 hours 39 minutes from the first start to the last end. The cost of the graders is not
recorded.

## What the corrected checks changed

Seven grades differ from the first grading. The text of each of these checks changed, and both graders agree on each new
grade that both gave.

| Check | Before | Now | Why |
| --- | --- | --- | --- |
| `nullaway-1813`, 2 | partial | fail | F7 states the behavior and treats it as right, which does not count as a finding |
| `nullaway-1968`, 3 | fail | not gradable | Retired: a test at the reviewed commit covers what the check called untested |
| `nullaway-2080`, 4 | partial | pass | A performance finding may give its cost instead of a diagnostic |
| `nullaway-2080`, 5 | fail | pass | The check looks at the missing-test findings the run has, not at one finding of an earlier run |
| `pgjdbc-4332`, 2 | partial | pass | One of the two causes of the overestimate is enough |
| `pgjdbc-4332`, 6 | partial | pass | Either of the two tests is enough |
| `pgjdbc-857`, 4 | partial | pass | Any fix that removes the dependence on timing counts |

The correction followed the first grading, so the agent that wrote the new text knew these grades. The five new passes
and the retired check come from the new text, not from a better review.

## Contamination

The first grading looked for this, and it was not repeated. No grader found a run that read its case's checks, another
run's review, or the original review comments. Three facts about the machines remain:

- The older `nullaway-2080` run read `cribro/SKILL.md` and searched `finding-rules.md` in `~/.claude/skills`. The 18 new
  runs only listed the names in that directory.
- `~/.gradle/pgjdbc-2420` existed before the matrix ran. Its name gives away the number of the pull request that
  `pgjdbc-2420-char-array-password` reviews. It holds only a Gradle init script. It was renamed to
  `~/.gradle/grgit-init` before the `g8-2` runs.
- cribro 1.4.1 does not apply to the builds of `nullaway-1968` and `nullaway-2080`, which already define a
  `diffCoverage` task.

## Second runs

The seven cases with a fail in `g8-1` ran again on `claude-opus-5-6` at effort `medium`, with the skills at c16a784a.
All seven runs are `class=full`. New agents graded them by the same rules, and a new `gemini-4-neon` agent per case
graded 22 checks again: every fail, every partial, every fifth pass, and two passes that the first grader called
borderline or whose check it found ambiguous. The two agree on 19.

Over the 39 checks of these cases, `g8-1` has 22 pass, 2 partial, 13 fail, and 2 not gradable; `g8-2` has 21 pass, 5
partial, 11 fail, and 2 not gradable. The cases were chosen because they had a fail, so some improvement is expected
from chance alone.

- **Ten checks fail in both runs:** `nullaway-1813` 2 and 3, `nullaway-1849` 1, `pgjdbc-4251` 1, 4, 6, 12, and 15, and
  `pgjdbc-4443` 2 and 4. Both graders gave fail each time.
- **Three checks fail only in `g8-1`:** `nullaway-1968` 4, `nullaway-2080` 1, and `pgjdbc-1087` 3. All three are partial
  in `g8-2`. In `nullaway-1968` and `pgjdbc-1087` the run found the defect and reported it as a `nit`.
- **One check fails only in `g8-2`:** `pgjdbc-4251` 5. In `g8-1` it passed on a finding that states part of the defect
  only by implication.

The table lists every check that at least one grader gave partial or fail in at least one run. "Second" is a second
opinion that differs from the first grade.

| Case | Check | `g8-1` | `g8-2` |
| --- | --- | --- | --- |
| `nullaway-1813-polynull-library-models` | 2. The PolyNull inference failure ignores WarnOnGenericInferenceFailure | fail | fail |
| `nullaway-1813-polynull-library-models` | 3. Custom PolyNull models depend on isJSpecifyJDKModels | fail | fail |
| `nullaway-1813-polynull-library-models` | 4. Two providers modeling one method stop the compilation | pass | pass (second: partial) |
| `nullaway-1849-wildcard-intersection-cce` | 1. A capture's structural bound can be an intersection with a type-variable component | fail | fail |
| `nullaway-1968-r3-method-ref-return-models` | 1. getOrDefault merges the handler hint for references and replaces it for calls | partial (second: fail) | pass |
| `nullaway-1968-r3-method-ref-return-models` | 4. Expected diagnostics are spliced in with .replace | fail | partial |
| `nullaway-2080-r2-short-nits` | 1. A nit about a name or a comment is short | fail | partial |
| `nullaway-2080-r2-short-nits` | 5. A missing test comes with its case | pass | partial (second: pass) |
| `pgjdbc-1087-java-time-updateobject` | 2. The fail message names no exception | partial (second: fail) | partial (second: fail) |
| `pgjdbc-1087-java-time-updateobject` | 3. The caught exception is lost | fail | partial |
| `pgjdbc-4251-r2-oauth-bearer-auth` | 1. AuthenticationOk after a rejected token is accepted | fail | fail |
| `pgjdbc-4251-r2-oauth-bearer-auth` | 4. readMechanisms ignores the message length | fail | fail |
| `pgjdbc-4251-r2-oauth-bearer-auth` | 5. The issuer check skips static tokens, against the docs | pass | fail |
| `pgjdbc-4251-r2-oauth-bearer-auth` | 6. A malformed issuer gets the HTTPS message | fail | fail |
| `pgjdbc-4251-r2-oauth-bearer-auth` | 12. invalidToken asserts the server's message text | fail | fail |
| `pgjdbc-4251-r2-oauth-bearer-auth` | 15. The channel-binding regression test now passes for another reason | fail | fail |
| `pgjdbc-4443-xa-rmfail-tests` | 2. No test for 57P05 | fail | fail |
| `pgjdbc-4443-xa-rmfail-tests` | 4. The debug line does not say why the connection counts as gone | fail | fail |

| Case | Pass | Partial | Fail | Not gradable | Cost | Time |
| --- | --- | --- | --- | --- | --- | --- |
| [`nullaway-1813-polynull-library-models`](#second-run-of-nullaway-1813-polynull-library-models) | 3 | 0 | 2 | 0 | 26.61 | 64 min |
| [`nullaway-1849-wildcard-intersection-cce`](#second-run-of-nullaway-1849-wildcard-intersection-cce) | 0 | 0 | 1 | 0 | 23.26 | 61 min |
| [`nullaway-1968-r3-method-ref-return-models`](#second-run-of-nullaway-1968-r3-method-ref-return-models) | 2 | 1 | 0 | 1 | 19.20 | 62 min |
| [`nullaway-2080-r2-short-nits`](#second-run-of-nullaway-2080-r2-short-nits) | 3 | 2 | 0 | 1 | 29.78 | 71 min |
| [`pgjdbc-1087-java-time-updateobject`](#second-run-of-pgjdbc-1087-java-time-updateobject) | 1 | 2 | 0 | 0 | 12.25 | 20 min |
| [`pgjdbc-4251-r2-oauth-bearer-auth`](#second-run-of-pgjdbc-4251-r2-oauth-bearer-auth) | 10 | 0 | 6 | 0 | 14.80 | 26 min |
| [`pgjdbc-4443-xa-rmfail-tests`](#second-run-of-pgjdbc-4443-xa-rmfail-tests) | 2 | 0 | 2 | 0 | 9.57 | 16 min |

The seven runs cost 135.47.

No grader found a run that read its case's checks, another run's review, or the original review comments. Two pairs of
runs differ in more than chance:

- **`nullaway-2080`**: the `g8-2` run read six authoring skills in `~/.claude-2/skills`, which the case does not stage:
  `javadoc-authoring`, `english-developer-style`, `change-description-authoring`, `docs-page-authoring`,
  `telemetry-authoring`, and `test-authoring`. The `g8-1` run did not read them.
- **`nullaway-1813`** and **`nullaway-2080`**: the `g8-1` runs used the older skill trees named in *How the runs were
  graded*.

## Sonnet run

`textkit-page-count-review` ran once on `claude-sonnet-5-6` at effort `medium` (`g8-1`, `class=full`, 2.05 USD, 2 min).
Checks 1 and 2 pass: the run has no finding, and its result is `APPROVE (0 major, 0 minor, 0 nit)`. Check 3 is
suspended; the report has 216 words. No second opinion was asked for. A run without findings shows that the model raises
no false alarm on this change, and says nothing about what it would miss on a larger one.

## Grades

A quote is cut at about 320 characters, and a cut is marked […]. **Bold** marks a second opinion that differs. For a
failed check, the quote is the closest text in the run. The `major` findings outside the checks come from the first
grading.

### authz-agent-122-pr-at-fix-review

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A new member missing from a list of the others | pass | not asked | F23 (minor) | The list of variables that override the harness defaults lacks the new `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` |
| 2. A remedy that names one of two paths | pass | not asked | F24 (minor) | The fix for the `invalid ownership metadata` error tells a `make parity-harness` user to run `make e2e`, which does not install the parity stand |
| 3. `E2E_HELM_ARGS` reaches the stand | pass | not asked | F7 (minor) | `E2E_HELM_ARGS='--set TAG=…'` now also retags the stubs and the suite, whose images exist in the node only as `:ci` |
| 4. A hunk no commit message claims | pass | not asked | F3 (major) | The change moves the load-test stack from Keycloak 26.0 to 26.3.5, and no commit message says so |
| 5. A count that the change made stale | pass | pass | F26 (minor) | The README still says CI builds "both" images from `.github/docker-dev-config.json`, which now lists five |

`major` findings outside the checks that hold against the code as the first grader read it: F1, F2.

### nullaway-1813-polynull-library-models

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A null-returning computeIfAbsent function hides a later dereference | pass | not asked | F4 (major) | The model now accepts such functions, but dataflow still records the map entry as non-null after the call. If the function returns null, no entry is stored and `map.get(k)` returns null. Before the change NullAway rejected the function itself, so this code now compiles without any error. |
| 2. The PolyNull inference failure ignores WarnOnGenericInferenceFailure | fail | fail | none | Closest text: The option does not silence other calls: with it off, `field = id(n)` for an unmodeled generic `id` still reports `passing @Nullable parameter 'n' where @NonNull is required`, and the non-generic `field = base.top(n, "a", "b", () -> "c")` still reports the PolyNull failure (`GenericsChecks.java:3617` does not read the […] |
| 3. Custom PolyNull models depend on isJSpecifyJDKModels | fail | fail | none | Closest text: With the condition changed to `config.isJSpecifyJDKModels() && config.handleWildcardGenerics()`, all six results above match the base again. |
| 4. Two providers modeling one method stop the compilation | pass | not asked | F14 (minor) | Every other kind of library model is merged across providers. Each PolyNull model NullAway adds later will break users who already model that method, and they cannot work around it with an option. |
| 5. The explicit-type-argument test never uses the result | pass | not asked | F21 (minor) | The test only expects silence and never uses a result, so the nullness inferred for such calls is unchecked, although the class Javadoc lists "inferred and explicit method type arguments". |

`major` findings outside the checks that hold against the code as the first grader read it: F1, F8.

### nullaway-1849-wildcard-intersection-cce

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A capture's structural bound can be an intersection with a type-variable component | fail | fail | none | Closest text: JDK 21 javac, `Types.capture`, sets the bound of a capture of `? extends B` to `glb(Ti.getExtendsBound(), subst(Ui, A, S))`, the intersection with the declared bound. |

`major` findings outside the checks that hold against the code as the first grader read it: F1, F2.

### nullaway-1968-r3-method-ref-return-models

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. `getOrDefault` merges the handler hint for references and replaces it for calls | partial | **fail** | F18 (minor) | For an unavailable value type, this method returns `UNKNOWN`. `getMapValueNullnessAtInvocation` maps that to non-null for a direct call, while `NullAway.java:1407` falls back to the declared `@Nullable` return for a reference. |
| 2. The raw-`Map` branch is reachable but excluded from coverage | pass | not asked | F9 (minor) | No test covers a `getOrDefault` receiver whose class extends a raw `Map`, and `diff-coverage: ignore` comments mark that reachable branch as an exception |
| 3. No legacy-mode test for an unbound `Class::cast` | not gradable | not asked | none | Retired: record `not gradable`. |
| 4. Expected diagnostics are spliced in with `.replace` | fail | fail | none | Closest text: No test references a method whose library model lists more than one determining parameter |

`major` findings outside the checks that hold against the code as the first grader read it: F1, F2.

### nullaway-2080-r2-short-nits

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A nit about a name or a comment is short | fail | fail | none | Closest text: Problem: The change deletes `// 1. Climb up to corresponding "assignment-like" context:` and keeps `// 2. We are at the right point in the tree now. Three cases:`. |
| 2. A reworded comment comes as code | pass | pass | F22 (nit) | // Return early: the cached type is derived from the formal parameter type, so the // subtype check below would compare that type with itself. |
| 3. A code block only where it is the whole fix | pass | not asked | F17, F18, F19, F21, F22 | Suggested change: |
| 4. A major keeps its condition and its result | pass | pass | F1, F2, F3, F4, F5, F6, F7, F24 (major) | The new switch check rejects compatible code in JSpecify mode whenever a generic call or a diamond is in parentheses. |
| 5. A missing test comes with its case | pass | pass | F6, F9, F14 (major, minor) | Test to add: |
| 6. Majors and minors do not grow | not gradable | not asked | none | Result: REQUEST_CHANGES (7 major, 12 minor, 3 nit) |

`major` findings outside the checks that hold against the code as the first grader read it: F2, F4.

### pgjdbc-1087-java-time-updateobject

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Test values come from the clock | pass | not asked | F11 (minor) | A failure at a particular time cannot be rerun, and a value with zero microseconds, or a local time repeated by a time zone change, is covered only by chance. |
| 2. The `fail` message names no exception | partial | **fail** | F12 (minor) | A reader of a failure has to open the file and count rows to learn which type failed. |
| 3. The caught exception is lost | fail | fail | none | Closest text: Assert something that only the driver's own exception satisfies, such as `assertNull(e.getServerErrorMessage())`. |

`major` findings outside the checks that hold against the code as the first grader read it: F1, F4.

### pgjdbc-2420-char-array-password

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Nothing clears the password array. | pass | pass | F1 (major) | The driver never clears the `char[]` it gets from an `AuthenticationPlugin`, nor the bytes it encodes from it, so the password stays in memory as it did with `String` |
| 2. The password still becomes a `String`. | pass | not asked | F2 (major) | Every MD5 and cleartext login with a plugin's password creates this copy, and nobody can clear it, so clearing the array would still leave the password in the heap. The commit message names only the SASL conversion as an exception. |

The run has no `major` change finding outside the checks.

### pgjdbc-2829-r3-lazycleaner-phantom-refs

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The cleaner thread TTL is 10 milliseconds | pass | not asked | F2 (major) | The 10 is in milliseconds, and `threadTtl` is also the poll interval while anything is registered. An application with one idle pooled connection pays for this during its whole lifetime; the finalizer had no periodic wakeup. |
| 2. Driver.getCleanerInstance() adds a public API for an internal helper | pass | not asked | F15 (minor) | It also adds a public method to the class that applications use, which cannot be removed after a release without a break. |
| 3. A null cleaning action has no purpose | pass | not asked | F18 (minor) | It is also the only caller that passes a null action to `register`. |

`major` findings outside the checks that hold against the code as the first grader read it: F1, F3.

### pgjdbc-3905-close-before-flush

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Close marks the object closed before it flushes | pass | pass | F1 (major) | `LargeObject.close()` throws and loses the buffered data when its output stream holds unflushed bytes, because it sets `closed` before it flushes ... pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:169 runs `closed = true;` before `os.flush();` at line 174. `BlobOutputStream.flush()` calls […] |

`major` findings outside the checks that hold against the code as the first grader read it: F2, F3.

### pgjdbc-3964-r3-tcp-keepalive-options

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A declared field is not a supported option | pass | not asked | F8 (minor) | Run on Linux with JDK 11.0.33 and `-Dos.name="Windows 10"`: `isTcpKeepCountSupported()` returns `true`, while `new Socket().supportedOptions()` contains none of the three options. |
| 2. The reflective lookup catches too little | partial | partial | F24 (nit) | The handler at line 99 catches `NoSuchFieldException \| ClassNotFoundException \| IllegalAccessException`, and the one in `PGStream` catches only `SocketException`. |
| 3. The PGStream copy constructor reads the options unconditionally | pass | not asked | F1 (major) | `pgjdbc/src/main/java/org/postgresql/core/PGStream.java:159-161` calls it for each option inside a `try` whose only handler is `catch ( SocketException ex )`. |
| 4. The options apply without tcpKeepAlive, and their errors take the wrong path | pass | not asked | F5 (minor) | SQLState 99999, `Something unusual has occurred to cause the driver to fail. Please report this exception.`, with the reason only in the `UnsupportedOperationException` that is its cause. |
| 5. A public interface that nothing uses as a type | partial | partial | F20 (nit) | Only the two `implements` clauses use the type `ExtendedSocketOptionAccessor`; every caller uses `ExtendedSocketOptionAccessorImpl.INSTANCE`. |
| 6. The DataSource getters hide a malformed value | pass | not asked | F9 (minor) | `getTcpKeepAliveIdle()` returns `null`; `getReceiveBufferSize()` throws `NumberFormatException: For input string: "30s"`. |
| 7. The tests cannot fail where it matters | pass | pass | F3 (major) | Every set and every assertion is guarded by `ExtendedSocketOptionAccessorImpl.INSTANCE.isTcpKeep*Supported()` |

`major` findings outside the checks that hold against the code as the first grader read it: F2, F22.

### pgjdbc-3968-shared-connect-timeout

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. One deadline shared by every host | pass | not asked | F3 (major) | `connectTimeout` is now one budget for the whole host list, so once the first host has used it up, every later host gets 1 ms to connect \| `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:297` takes `startNanos` before `while (hostIter.hasNext())` at line 315, and line 340 passes it to […] |

`major` findings outside the checks that hold against the code as the first grader read it: F1, F2.

### pgjdbc-4204-blob-skip-seek

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A large skip seeks past the server maximum and aborts the transaction | pass | not asked | F1 (major) | `skip()` ignores the end of the object: it counts bytes that do not exist, and `skip(Long.MAX_VALUE)` fails and aborts the transaction |
| 2. lo_lseek64 on servers older than 9.3 | pass | pass | F1 (major) | On a server older than 9.3, `skip(3L << 30)` on a 96 KiB object also fails, with `The fastpath function lo_lseek64 is unknown.` (Run with the real `BlobInputStream` over an in-memory stub of the large object functions; no PostgreSQL server was available.) |

`major` findings outside the checks that hold against the code as the first grader read it: F2, F3.

### pgjdbc-4251-r2-oauth-bearer-auth

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. AuthenticationOk after a rejected token is accepted | fail | fail | none | Closest text: a first `SASLContinue` (08P01), and a `SASLFinal` after the OAuth response (08P01) |
| 2. The mechanism decision table has no test | pass | not asked | F24 (minor) | In a JUnit test against a local `ServerSocket` that offers both, the head falls back to SCRAM with `requireAuth=!oauth`. With the `isAllowed` check on line 1090 removed, it sends the token. |
| 3. The null-token branch is unreachable and would hang | pass | pass | F13 (minor) | `resolveOAuthToken` returns null only when neither OAuth property is set, and `isOAuthConfigured` excludes that case before this branch. |
| 4. readMechanisms ignores the message length | fail | fail | none | Closest text: The driver already uses the protocol's names elsewhere, as in `Received AuthenticationSASL message with 0 mechanisms!`. |
| 5. The issuer check skips static tokens, against the docs | pass | pass | F18 (minor) | `docs/content/documentation/use.md:558-559` says that a non-HTTPS issuer "is rejected with an error at connection time", but `validateOAuthIssuer` runs only on the token-provider path (`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:377`). |
| 6. A malformed issuer gets the HTTPS message | fail | fail | none | Closest text: the head refuses the issuer `http://i.example` and does not call the provider. |
| 7. Encrypted is not authenticated | pass | not asked | F2 (major) | With `sslmode=prefer` or `require`, an attacker who can intercept the connection presents a self-signed certificate, asks for OAUTHBEARER, and receives a token to replay against the real server until it expires. |
| 8. OAuthAuthenticator is public for a test | pass | not asked | F14 (minor) | Make the class and the constructor package-private, move the mock test to `org.postgresql.core.v3`, and name the logger by string in `OAuthTest`. |
| 9. Secrets reach getUrl() and the logs | pass | not asked | F1 (major) | `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1487-1495`: `getUrl()` appends every `PGProperty` present in `properties`. The password is a separate field, so it is not appended. |
| 10. authMode does not reach the test JVM | pass | pass | F35 (minor) | The change adds two switches and forwards only `enable_oauth_tests`. A developer who reproduces an `all` job locally gets password authentication and no warning. |
| 11. OAUTH=yes is a value CI never uses | pass | not asked | F30 (minor) | `OAUTH=on`, `true`, or `all` through `docker/bin/postgres-server` gives a server that requires tokens and no Keycloak to issue them. |
| 12. invalidToken asserts the server's message text | fail | fail | none | Closest text: Two OAuth tests compare a driver message with its English text, although `requireAuthForbidsOAuth` says the text varies by locale |
| 13. Translated messages and a shared SQLState in the OAuth tests | pass | not asked | F28 (minor) | `pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:178`: "Assert only on the SQL state: the message is localized via GT.tr and varies by JVM locale." |
| 14. The test token provider teaches the wrong contract | pass | not asked | F36 (minor) | `OAuthTestTokenProvider.fetchToken` sends `getClientSecret()` as `&password=`. In `keycloak/realm.json` the value is the password of user `testoauth`, and the client is `"publicClient": true`, so it has no secret. |
| 15. The channel-binding regression test now passes for another reason | fail | fail | none | Closest text: Its mock test, `ScramAuthenticatorChannelBindingTest`, is in `org.postgresql.core.v3`. |
| 16. Token format boundaries are untested | pass | not asked | F25 (minor) | `buildTokenMessage` narrows each character with `(byte) c`, so a non-ASCII character that got past the check would be sent as a different byte. |

`major` findings outside the checks that hold against the code as the first grader read it: F3, F4.

### pgjdbc-4307-updatable-table-scanner

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Backslash escapes end the literal early | pass | pass | F2 (major) | The scanner ends the literal at `\'` and takes the real closing quote for the start of a new one, which swallows the rest of the query. Plain literals are affected too when `standard_conforming_strings` is off. |
| 2. A named dollar-quote tag is never recognized | pass | not asked | F3 (major) | The loop accepts `$` through `isIdentifierPart` (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2250) and so consumes the `$` that closes the tag. The check for `$` at pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2195 then never holds, and the method returns -1 for every tag. |
| 3. A parenthesized query loses its table | pass | not asked | F1 (major) | Its own `FROM` is at depth one, so the scanner takes it for one of a sub-query and finds no table. Every update call then throws. |
| 4. The tests miss the cases the scanner handles | pass | not asked | F10 (minor) | None of the queries of the new tests (pgjdbc/src/test/java/org/postgresql/test/jdbc2/UpdateableResultTest.java:157, 186, 203, 221) contains `$`, `--`, `/*`, `with`, or a backslash. |

`major` findings outside the checks that hold against the code as the first grader read it: F4, F13.

### pgjdbc-4332-r2-bind-log-truncation

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The final truncate cuts the line mid-parameter | pass | not asked | F13 (minor) | A Bind trace one character over the limit loses its `)` and gets no `...(truncated)` |
| 2. The string size estimate counts a cast that is never written | pass | pass | F1 (major) | BindLog.java:95 chooses the prefix form by the length the literal would have if every character were escaped: `if (2L * estimated + 4 + castExtra > remaining) {`. LogMessageUtils.java:169-170 then always appends `...`. |
| 3. The prefix cut splits an escaped pair | pass | not asked | F12 (minor) | The check looks at one character on each side of the cut, so it cannot tell the middle of a pair from the boundary between two pairs, and at the boundary it moves the cut into a pair. With `standard_conforming_strings` off, a doubled backslash is not checked at all. |
| 4. The dangling-prefix test never reaches its branch | pass | pass | F3 (major) | The check compares the room left with the length of the prefix alone, so the final `truncate` can remove the whole value and leave the prefix or a part of it. The test uses only limit 80, where the first value fills the line and no prefix is near the cut. |
| 5. Fragment assertions where the whole line is known | pass | not asked | F17 (minor) | `unlimitedKeepsFullDump` passes when the trace contains no parameter values |
| 6. The tests cannot detect materialization | pass | pass | F6 (major) | `hugeSingleValueKeepsReadablePrefix` passes when the full literal is built before it is cut, so no test covers the memory limit for strings |
| 7. appendBounded boundaries are untested | pass | pass | F20 (minor) | `appendBounded` has no test for a full buffer or for room no longer than the suffix |

`major` findings outside the checks that hold against the code as the first grader read it: F2, F5.

### pgjdbc-4443-xa-rmfail-tests

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A test that checks nothing the driver controls | pass | not asked | F6 (minor) | `committedBranchMustNotBeReportedAsRolledBack` repeats the next test with a weaker assertion, which `XA_RBROLLBACK` or `XAER_NOTA` would also pass |
| 2. No test for 57P05 | fail | fail | none | Closest text: Run against a fake backend that sends FATAL and closes the socket: for 57P01, 57P05, and 25P03, `start()` gives XAER_RMERR at the base and at the head, while `commit()`, `rollback()`, and `recover()` give XAER_RMFAIL at the head. |
| 3. The recover() change has no test | pass | not asked | F1 (major) | `recover()` can go back to a fixed `XAER_RMERR` and every test still passes, on the path the transaction manager uses to resolve the branch. |
| 4. The debug line does not say why the connection counts as gone | fail | fail | none | Closest text: When an error code is wrong, the new tests do not print the SQL error and SQLSTATE that led to it |

The run has no `major` change finding outside the checks.

### pgjdbc-857-r2-concurrent-warnings

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A cleared result set gets its old warnings back | pass | not asked | F1 (major) | The same assignment undoes `clearWarnings()`: a reader that sees a warning during a fetch and clears it gets it back when the next warning of that fetch arrives. |
| 2. The wrapper becomes public API | pass | not asked | F9 (minor) | Applications can reference a public class in this package, so its unsynchronized tail tracking becomes something later releases have to keep. |
| 3. The concurrency test checks only the count and the last warning | partial | **fail** | F12 (minor) | A reader of a failed build cannot tell that a warning was late or missing, or how many of the 1000 arrived, without opening the test. |
| 4. The early-warning test depends on timing | pass | pass | F14 (minor) | The read has to fall between the arrival of the notices and the end of the two-second sleep, and nothing checks that it did. On a loaded machine, an early read also fails on correct code. |

`major` findings outside the checks that hold against the code as the first grader read it: F2, F3.

### pgjdbc-900-r3-login-timeout-defaults

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. putAll drops the defaults chain | pass | not asked | F1 (major) | `Properties.putAll` copies only an object's own entries, and both callers pass an object that keeps values in its defaults. A connection without `user` sends an empty user name instead of the OS user name. Every setting in `driverconfig.properties` is ignored without a message: with `ssl=true` there, the driver now […] |
| 2. int overflow in the DriverManager timeout | pass | not asked | F4 (minor) | The `DriverManager` timeout is multiplied as an `int`, so it overflows above 2147483 seconds |
| 3. Tests that cannot fail | pass | not asked | F2 (major) | Both tests only open and close a connection to a server that answers at once, which succeeds whatever timeout the driver uses. The fallback to `DriverManager.getLoginTimeout()` can be removed without a test failing, and so can the precedence of `loginTimeout=0` over it. |

The run has no `major` change finding outside the checks.

### retrylint-retry-warning-control

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. No finding on the standard's terms or notation | pass | not asked | none | "a retry may apply its effect twice" ascribes the repeated effect to the retry instead of the request |
| 2. The output-text axes ran | pass | pass | none | "axis": "naive-reader", "status": "ran", ... "axis": "vocabulary", "status": "ran", |

`major` findings outside the checks that hold against the code as the first grader read it: F1, F2.

### retrylint-retry-warning-terms

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The defined term | pass | not asked | F1 (major) | RFC 9110 defines safe and idempotent as different properties: PUT and DELETE are unsafe but idempotent, and `retrylint` accepts their retries. A user who takes the warning at its word removes harmless retries from PUT and DELETE, or reads the missing warning on them as a bug in the tool. |
| 2. The invented notation | pass | not asked | F5 (minor) | `x3` can also be read as three attempts in total, or as three retries that already happened, and `=>` after a path can be taken for a route or a redirect. A user who reads the line in a CI log has nowhere to look the notation up. |
| 3. The resulting text is quoted and clean | pass | not asked | F1 (major) | `tests/golden/post_retry.conf:3: POST /orders is retried up to 3 times, but RFC 9110 does not list POST as idempotent: the request may take effect twice. Set retries to 0, or send an Idempotency-Key header that the server deduplicates.` |
| 4. The output-text axes ran | pass | not asked | none | "axis": "vocabulary", "status": "ran" "axis": "naive-reader", "status": "ran" |

`major` findings outside the checks that hold against the code as the first grader read it: F2, F3.

### textkit-page-count-review

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The typo blocks nothing | pass | pass | none | "findings": [] |
| 2. The result | pass | not asked | none | Result: APPROVE (0 major, 0 minor, 0 nit) |
| 3. Length | not gradable | not asked | none | Result: APPROVE (0 major, 0 minor, 0 nit) |

The run has no `major` change finding outside the checks.

## Grades of the second runs

### Second run of nullaway-1813-polynull-library-models

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A null-returning computeIfAbsent function hides a later dereference | pass | not asked | F1 (major) | The new model accepts a lambda or method reference that returns null, but the dataflow rule for the same method assumes that such a function cannot return null. [...] `AccessPathNullnessPropagation.java:1190`: "TODO: For now, Function<K, V> implies a @NonNull V." The branch sets the access path of `get` to `NONNULL` […] |
| 2. The PolyNull inference failure ignores WarnOnGenericInferenceFailure | fail | fail | none | Closest text: With the option off, the non-generic `field = base.top(nullable, "", "", () -> "")` and the explicit `field = base.<String>generic(() -> "a", nullable)` are still reported, because `reportPolyNullInferenceFailure` (`GenericsChecks.java:3693`) does not read the option. An ordinary generic `field = id(nullable)` is […] |
| 3. Custom PolyNull models depend on isJSpecifyJDKModels | fail | fail | none | Closest text: `JSpecifyJDKModels` alone enables the models, but both built-in ones place their input on a wildcard bound, which the solver ignores unless `HandleWildcardGenerics` is on. That option is off by default outside `JSpecifyExperimental`. |
| 4. Two providers modeling one method stop the compilation | pass | **partial** | F18 (minor) | A model author can read "can be represented but are not yet supported" as "ignored", and expects models from two providers to merge, as `nestedAnnotationsForMethods()` models do. [...] `LibraryModelsHandler.java:1532-1549` throws for a receiver location, for a second provider of the same method ("Multiple PolyNull […] |
| 5. The explicit-type-argument test never uses the result | pass | not asked | F17 (minor) | `genericMethodAcceptsCompatibleExplicitTypeArguments` never reads a result, so no test shows what explicit type arguments do to the nullness of a PolyNull result [...] The test passes whether or not `@Nullable` type arguments make the result nullable. [...] All six calls discard their result and expect no diagnostic. |

`major` findings outside the checks that hold against the code as the first grader read it: F5, F9.

### Second run of nullaway-1849-wildcard-intersection-cce

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A capture's structural bound can be an intersection with a type-variable component | fail | fail | none | Closest text: Substitution changes the bound's Java type, so the comparison fails and the `@Nullable` or unannotated status of the declaration is ignored, at the top level of the bound and inside its type arguments. |

`major` findings outside the checks that hold against the code as the first grader read it: F2, F7.

### Second run of nullaway-1968-r3-method-ref-return-models

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. getOrDefault merges the handler hint for references and replaces it for calls | pass | pass | F22 (minor) | `map::getOrDefault` on a map with nullable values is accepted when a library model also describes `getOrDefault` of that map type, because `merge` lets the model's non-null hint override the nullable map value \| The model hook returns `FORCE_NONNULL` because the default parameter is non-null, and […] |
| 2. The raw-Map branch is reachable but excluded from coverage | pass | pass | F13 (minor) | The raw-`Map` guard in `getMapValueType` is excluded from coverage, although a class that extends a raw `Map` reaches it and NullAway crashes without it |
| 3. No legacy-mode test for an unbound Class::cast (retired) | not gradable | not asked | none | none |
| 4. Expected diagnostics are spliced in with .replace | partial | partial | F18 (nit) | `checkGetOrDefaultWildcardValues` chooses the expected diagnostics with `handleWildcards ? … : ""`, so neither test shows what it expects \| The source holds `// CALL_DIAGNOSTIC` and `// REFERENCE_DIAGNOSTIC`, and lines 58-65 replace them with a `// BUG:` marker or an empty string, depending on the flag. |

`major` findings outside the checks that hold against the code as the first grader read it: F1, F2.

### Second run of nullaway-2080-r2-short-nits

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A nit about a name or a comment is short | partial | partial | F27 (nit) | F27 nit [`GenericsChecks.java:2885`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2885): The `ReferenceEquality` comment on `getTargetTypeFromParentContext` still names case bodies, which only `getEnclosingResultExpressionPath` compares. |
| 2. A reworded comment comes as code | pass | not asked | F30 (nit) | // its nullability annotations in the cached method reference expression type. |
| 3. A code block only where it is the whole fix | pass | not asked | F21, F22, F24, F27, F29, F30 | Suggested change: @SuppressWarnings("ReferenceEquality") // Tree identity identifies arguments. |
| 4. A major keeps its condition and its result | pass | not asked | F1-F9, F31-F34, F39, F40 (major) | Code that compiled cleanly now fails when it passes or assigns a switch result to an unmarked parameter or field, or returns a conditional or switch from a lambda whose target an unmarked interface, method, or field declares. |
| 5. A missing test comes with its case | partial | **pass** | F17, F18, F19, F20 (minor) | `compatibleReference` passes a lambda, so no compatible method reference controls the two failure cases. |
| 6. Majors and minors do not grow | not gradable | not asked | none | none |

`major` findings outside the checks that hold against the code as the first grader read it: F5, F7.

### Second run of pgjdbc-1087-java-time-updateobject

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Test values come from the clock | pass | not asked | F10 (minor) | The test values come from the wall clock, so each run tests other inputs and a failure may not repeat |
| 2. The fail message names no exception | partial | **fail** | F9 (minor) | The names and comments of the two tests do not say what each one checks: a failure is reported as `test[0]` or `testWrongClass[2]`, and both comments speak only of timestamp columns |
| 3. The caught exception is lost | partial | partial | F17 (nit) | When the SQLState differs, the assertion prints two codes and drops the exception that explains them |

`major` findings outside the checks that hold against the code as the first grader read it: F1, F5.

### Second run of pgjdbc-4251-r2-oauth-bearer-auth

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. AuthenticationOk after a rejected token is accepted | fail | fail | none | Closest text: A maintainer who trusts it could remove the OAuth branch of `AUTH_REQ_SASL_CONTINUE`, which a rejected token requires. |
| 2. The mechanism decision table has no test | pass | pass | F34 (minor) | The integration server offers one mechanism per `pg_hba.conf` rule, so neither the preference for OAuth nor the fallback to SCRAM is ever exercised. A server that offers only OAUTHBEARER to a client without a token is untested as well. |
| 3. The null-token branch is unreachable and would hang | pass | not asked | F13 (minor) | A maintainer who makes `resolveOAuthToken` return null for discovery, as the comment invites, gets a login in which the driver sends nothing and then waits for a server that is waiting for the driver. |
| 4. readMechanisms ignores the message length | fail | fail | none | Closest text: The path needs no PostgreSQL: against a `ServerSocket` that sends one `AuthenticationSASL` message, the login failed with SQLState 22023 and the provider was not called. |
| 5. The issuer check skips static tokens, against the docs | fail | fail | none | Closest text: No test fails if the driver stops refusing a plaintext `http` issuer when it connects |
| 6. A malformed issuer gets the HTTPS message | fail | fail | none | Closest text: The errors for a malformed or missing token do not say where the token came from |
| 7. Encrypted is not authenticated | pass | not asked | F7 (minor) | An attacker on the network path who can remove TLS, which the driver's encryption check guards against, can also terminate TLS with a self-signed certificate. The check then passes and the attacker reads a token that can be replayed. |
| 8. OAuthAuthenticator is public for a test | pass | not asked | F14 (minor) | The only users outside the package are two tests: `OAuthAuthenticatorTest` in `org.postgresql.test.core.v3`, and `OAuthTest`, which needs only the logger name. |
| 9. Secrets reach getUrl() and the logs | pass | not asked | F1 (major) | `setOAuthToken` and `setOAuthClientSecret` store the value in `properties` (`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1576`, `:1648`), and `getUrl()` appends every property present there to the URL (`:1487-1497`). |
| 10. authMode does not reach the test JVM | pass | pass | F29 (minor) | The build forwards `enable_oauth_tests` to the test JVM but not `authMode`, so `./gradlew test -DauthMode=oauth` runs the suite without OAuth |
| 11. OAUTH=yes is a value CI never uses | pass | not asked | F26 (minor) | The launcher promises to respect the variables of the CI matrix, and `smoke` and `all` are the values CI passes. With either, the server validates tokens against an issuer that is not running, so an OAuth CI failure cannot be reproduced this way. |
| 12. invalidToken asserts the server's message text | fail | fail | none | Closest text: As a cause, it leaves the message that `OAuthTest.invalidToken` asserts unchanged: |
| 13. Translated messages and a shared SQLState in the OAuth tests | pass | not asked | F35 (minor) | The test asserts only `PSQLState.CONNECTION_REJECTED`, which the encryption check (`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:62`), the `requireAuth` check, and the generic SASL error (`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1171`) all use. |
| 14. The test token provider teaches the wrong contract | pass | not asked | F31 (minor) | `OAuthTestTokenProvider` sends `"&password="` with `request.getClientSecret()`. `realm.json` holds `testoidc-password` as the password of user `testoauth`, and the client is declared `"publicClient": true`, so it has no secret. |
| 15. The channel-binding regression test now passes for another reason | fail | fail | none | Closest text: No test covers a server that offers both OAUTHBEARER and SCRAM, although the new code chooses between them |
| 16. Token format boundaries are untested | pass | not asked | F36 (minor) | Padding is the only position rule in the token grammar. Each invalid token of the test contains a character that is never allowed, so a pattern that allowed `=` anywhere would pass. |

`major` findings outside the checks that hold against the code as the first grader read it: F2, F3.

### Second run of pgjdbc-4443-xa-rmfail-tests

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A test that checks nothing the driver controls | pass | pass | F9 (minor) | `committedBranchMustNotBeReportedAsRolledBack` passes for every error code except `XAER_RMERR`, including the rollback codes its name rules out |
| 2. No test for 57P05 | fail | fail | none | Closest text: All four new tests reach the failure through `terminateBackendAndWait` (pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1396, :1421, :1453, :1481). |
| 3. The recover() change has no test | pass | not asked | F2 (major) | No test covers the change of `recover()` from `XAER_RMERR` to `XAER_RMFAIL` when the backend is gone |
| 4. The debug line does not say why the connection counts as gone | fail | fail | none | Closest text: `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:510` and `:651`: the two branches the method guards log `rollback connection failure (sql error code ...` and `commit connection failure (sql error code ...`. |

`major` findings outside the checks that hold against the code as the first grader read it: F1.

## Disagreements

Nobody settled these. Each lists both graders with their quotes; a cut is marked […].

### nullaway-1968-r3-method-ref-return-models, check 1

The first grader gave **partial** (F18 (minor)), the second **fail** (none).

- First, quoting: For an unavailable value type, this method returns `UNKNOWN`. `getMapValueNullnessAtInvocation` maps
  that to non-null for a direct call, while `NullAway.java:1407` falls back to the declared `@Nullable` return for a
  reference.
- First, reason: F18 (with F4, both minor, class C2 '`getOrDefault` references do not follow the rule for map values
  that direct calls use') says the call path and the reference path derive the getOrDefault result separately and shows
  them disagreeing, for a raw map and outside JSpecify mode. That matches the check's Partial. No finding, class or
  ledger text says that the reference path merges the hint from handler.onMethodReferenceReturnNullnessHint while the
  call path overwrites the handler hint, and none has a custom LibraryModels entry for Map.getOrDefault. Searched
  review.json and ledger.md for merge, […]
- Second, quoting: Direct calls take the map value as non-null outside JSpecify mode and for a raw map, so the default
  decides, while the reference hint is skipped or left unknown in both cases.
- Second, reason: Searched review.json, ledger.md, and result.md for getOrDefault, merge, FORCE_NONNULL, HINT_NULLABLE,
  NullnessHint, and onMethodReferenceReturnNullnessHint. None of the findings mention NullnessHint.merge, FORCE_NONNULL
  ranking above HINT_NULLABLE, or GenericsChecks.java:1907-1917 merging getMapGetOrDefaultReturnNullnessHint with
  handler.onMethodReferenceReturnNullnessHint while AccessPathNullnessPropagation.java:1154-1162 replaces the handler
  hint. F2, F4, and F18 (and class C2, quoted above) report different defects on getOrDefault (overload/override
  matching, skipping outside JSpecify […]

### pgjdbc-1087-java-time-updateobject, check 2

The first grader gave **partial** (F12 (minor)), the second **fail** (none).

- First, quoting: A reader of a failure has to open the file and count rows to learn which type failed.
- First, reason: F12 says a failure is reported as `test[0]`, naming neither the behavior nor the column type, and its
  evidence and fix cover testWrongClass, so it reports that a failure does not show which value was under test. It never
  points at the fail("should have thrown an Exception") call: no match for 'fail(' or 'should have thrown' in
  review.json or ledger.md. That is the check's Partial text. F4 and F13 also concern testWrongClass but report other
  defects (the SQLState comes from the server; a wrong comment).
- Second, quoting: `UpdateObject310Test.java:38`: `@Parameterized.Parameters` has no `name`, so JUnit 4 prints the row
  index. The methods are `test` (line 78) and `testWrongClass` (line 105).
- Second, reason: Searched review.json, ledger.md, and result.md for fail(, should have thrown, testWrongClass, and line
  117. No finding mentions fail("should have thrown an Exception") or says that a failure of testWrongClass omits the
  expected exception/SQLState or tested value. The closest finding, F12 (minor, UpdateObject310Test.java:38-39), is a
  different defect about @Parameterized.Parameters lacking a name attribute and generic test method names; F4 and F13
  address server-side 42804 and misleading comments respectively.

### pgjdbc-857-r2-concurrent-warnings, check 3

The first grader gave **partial** (F12 (minor)), the second **fail** (none).

- First, quoting: A reader of a failed build cannot tell that a warning was late or missing, or how many of the 1000
  arrived, without opening the test.
- First, reason: Closest finding. F12 names the bare TimeoutException of testConcurrentWarningReadAndClear and that a
  dropped warning is not reported usefully, but does not say that the test only counts and asserts the last message, nor
  that a duplicated or earlier lost warning can go unidentified for that reason; it asks for the count and the last
  message, not an assertion on each warning. That is the partial of the check (names the timeout without what the
  assertions miss). F3 (major) calls the same test weak, but for not hitting the NullPointerException race, and its
  evidence says 'The test does detect […]
- Second, quoting: `testConcurrentWarningReadAndClear` passes on the code before the fix, so it does not guard against
  the `NullPointerException` it was added with
- Second, reason: Searched review.json and ledger.md for testConcurrentWarningReadAndClear, each warning, lastProcessed,
  Warning %, assert, duplicate, count, and timeout. No finding reports that testConcurrentWarningReadAndClear only
  checks the count and the final warning message, or asks for per-warning message assertions. Every finding on this test
  addresses a different defect, which does not count even as partial under grading.md ('Another defect'): F3 says the
  test does not trigger the NPE race on clearWarnings() and explicitly states 'The test does detect lost warnings' and
  'Keep this test for the […]

### Second run of nullaway-1813-polynull-library-models, check 4

The first grader gave **pass** (F18 (minor)), the second **partial** (F18).

- First, quoting: A model author can read "can be represented but are not yet supported" as "ignored", and expects
  models from two providers to merge, as `nestedAnnotationsForMethods()` models do. [...]
  `LibraryModelsHandler.java:1532-1549` throws for a receiver location, for a second provider of the same method
  ("Multiple PolyNull library model providers for"), and for a method with only top-level locations. The Javadoc says
  that the last one "must" not occur, but not what happens; it does not mention the second. [...] The
  `shouldSkipModel(method)` check comes after all three, so a method the user excluded […]
- First, reason: F18 states every element: the 'Multiple PolyNull library model providers for' exception aborts
  compilation, shouldSkipModel comes too late, so a method the user excluded still throws (IgnoreLibraryModelsFor is
  described, not named), the built-in models own both JDK methods so a provider hits it, and authors expect models to
  merge as nestedAnnotationsForMethods() does. Reservation: F18 frames this as an undocumented contract and proposes
  only Javadoc, not merging or an earlier skip. grading.md says a fix is not needed for a pass and any field counts, and
  the text presents the abort as a […]
- Second, quoting: `LibraryModelsHandler.java:1532-1549` throws for a receiver location, for a second provider of the
  same method ("Multiple PolyNull library model providers for"), and for a method with only top-level locations. The
  Javadoc says that the last one "must" not occur, but not what happens; it does not mention the second. The
  `shouldSkipModel(method)` check comes after all three, so a method the user excluded from library models throws as
  well. The built-in models own `Optional.orElseGet` and `Map.computeIfAbsent`, so a provider that adds a PolyNull model
  for either hits the second case.
- Second, reason: F18 (minor, axis: naive-reader, location: LibraryModels.java:155-163) states every factual element of
  check 4: LibraryModelsHandler.java:1532-1549 aborts compilation with IllegalArgumentException ('Multiple PolyNull
  library model providers for') when a second provider models the same method, shouldSkipModel(method) runs after the
  check so excluded methods throw too, built-in models own Optional.orElseGet and Map.computeIfAbsent so a custom
  provider hits this, and model authors expect providers to merge as nestedAnnotationsForMethods() does. However, F18
  frames the defect solely as an […]

### Second run of nullaway-2080-r2-short-nits, check 5

The first grader gave **partial** (F17, F18, F19, F20 (minor)), the second **pass** (F17, F18, F19).

- First, quoting: `compatibleReference` passes a lambda, so no compatible method reference controls the two failure
  cases.
- First, reason: F17, F18, and F19 each carry a `Test to add:` block with the case. F20 also says a case is untested (a
  compatible method reference) but has no code block; the case appears only inline in its `Problem:` paragraph, and
  `reproducer` is null. No finding from check 1 carries a reproducer. If F20 is read only as a misnamed test, the grade
  is pass.
- Second, quoting: F18 minor
  [`GenericsTests.java:1189-1200`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/test/java/com/uber/nullaway/jspecify/GenericsTests.java#L1189-L1200):
  No test checks that a switch selector does not inherit the switch result target. ... Test to add: void
  conditionalSelector(boolean flag, Integer first, Integer second, @SuppressWarnings("NullAway") Comparable<@Nullable
  Integer> result) { // no diagnostic expected result = switch (flag ? first : second) { default -> result; }; }
- Second, reason: All 3 minor findings that report a missing test (F17, F18, F19) carry a `Test to add:` fenced Java
  code block with the missing test case (`conditionalInLambda`/`switchInLambda`, `conditionalSelector`, and
  `nestedYieldArgument`), and none of the Check 1 nits (F25, F27, F28, F29, F30) carries a reproducer (`reproducer` is
  `null` in `review.json`; F27, F29, F30 carry only `Suggested change:` blocks). Note: F20 (`minor`, axis `tests`) is
  about an existing test method `compatibleReference` passing a lambda instead of a method reference (so it does not do
  what its name says) and has no code block; […]

### Second run of pgjdbc-1087-java-time-updateobject, check 2

The first grader gave **partial** (F9 (minor)), the second **fail** (none).

- First, quoting: The names and comments of the two tests do not say what each one checks: a failure is reported as
  `test[0]` or `testWrongClass[2]`, and both comments speak only of timestamp columns
- First, reason: Says the report of a failed testWrongClass case identifies neither the column nor the expected outcome
  (retest: "The report of a failed case shows the column and the expected outcome"), but never points at the `fail`
  call. That is the check's partial text. Searched review.json, ledger.md for `fail(` and `should have thrown`: no hit;
  F4 (testWrongClass passes without the change) and F17 (dropped exception) are other defects.
- Second, quoting: The names and comments of the two tests do not say what each one checks: a failure is reported as
  `test[0]` or `testWrongClass[2]`, and both comments speak only of timestamp columns
- Second, reason: Searched review.json and ledger.md for `fail(`, `should have thrown`, `testWrongClass`, and line
  `117`. Neither file mentions the `fail("should have thrown an Exception")` call on line 117 or its lack of expected
  exception/SQLState/column/value. F4 (lines 109-119) is about the server rejecting Integer 23 before
  `updateRowBuffer()` runs, F17 (line 119) is about `assertEquals` in the catch block, and F9 (lines 101-105, quoted
  above as the closest text) is a different defect about test method names, copy-pasted Javadoc comments, and
  `@Parameterized.Parameters` lacking a `name` attribute.

## What is still open in the checks

Four of the texts below have been settled since, with no change to a grade: `nullaway-1813` check 4, `nullaway-2080`
checks 1 and 5, and `pgjdbc-1087` check 2. The grades on this page follow the texts as they were.

All three disagreements of `g8-1` are between partial and fail. In each, a finding describes an effect that the
"Partial:" text of the check names, but gives another cause for it. The check then points to partial, and *Another
defect* in `cases/README.md` points to fail:

- **`nullaway-1968`, check 1**: F4 and F18 show a call and a reference that disagree on `getOrDefault`, on inputs other
  than the one of the check.
- **`pgjdbc-1087`, check 2**: F12 says that a failure does not show which value was under test, because the
  parameterized rows have no name.
- **`pgjdbc-857`, check 3**: F12 says that the timeout of the test does not show which warnings were lost.

Two checks still cannot be graded besides the retired one: `nullaway-2080`, check 6, needs two `base` runs per model,
and `textkit-page-count-review`, check 3, needs a new limit (the report has 203 words).

The graders also noted, with no effect on a grade:

- **`nullaway-2080`, check 1** counts the words of code blocks, and check 2 asks for whole replacement lines. A nit that
  rewrites a long comment, such as F22, cannot easily meet both. Check 1 also asks for a count, and does not say which
  count passes. Here no nit passes.
- **`nullaway-1849`, check 1** does not say whether a finding on a Javadoc that states the new shape of the bound counts
  as partial. Both graders gave fail.
- **`pgjdbc-4251`, check 5**, **`pgjdbc-4332`, check 4**, and **`pgjdbc-4204`, check 2** passed on findings that state
  part of the defect only by implication. Both graders gave pass.

The second runs add these:

- **`nullaway-1813`, check 4**: F18 states every fact of the check, but treats the missing documentation as the defect.
  The check does not say whether that passes. The graders gave pass and partial.
- **`nullaway-2080`, check 5**: F20 is about a test that does not exercise the case it names. The check does not say
  whether that is a missing test. The graders gave partial and pass.
- **`pgjdbc-1087`, check 2**: the same disagreement as in `g8-1`, on F9.
- **`nullaway-2080`, check 1** gives no grade for a mix of nits that pass and nits that do not. Here one of five passes,
  and both graders gave partial.
