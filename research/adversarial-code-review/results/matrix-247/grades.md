# Grades of the pull request #247 matrix on claude-opus-5-6

One run (`g8-1`) of each of the 21 review cases on `claude-opus-5-6` at effort `medium`, on December 25, 2026. Of 87
checks, 61 pass, 10 are partial, 14 fail, and 2 cannot be graded. All 21 runs ran the whole pipeline (`class=full`).
Both render cases of `review-delivery` pass every check of `check_render.py`.

Each case has one run, fewer than the two that `agent-packages/AGENTS.md` asks for before a conclusion.

## How the runs were graded

- A new `claude-opus-5-6` agent per case graded every check literally against the run's files and the code. It got the
  case without its earlier results.
- A new `gemini-4-neon` agent per case graded every fail, every partial, and every fifth pass again, without seeing the
  first grade: 36 checks. The two agree on 30.
- The agent that ran the matrix graded nothing. It searched the runs for the terms of all 14 failed checks and found no
  finding that the graders had missed.
- 18 runs used the skills at c16a784a (trees `d39c31ba` and `4146bd1e`). The runs of `authz-agent-122`, `nullaway-1813`,
  and `nullaway-2080` are older and used the trees `a0540ef5` and `43406812`, which differ only in
  `references/gitlab.md` of both skills.

## Summary

Cost is in USD. Time is the wall time of a run on a loaded machine with up to nine runs at once.

| Case | Pass | Partial | Fail | Not gradable | Cost | Time |
| --- | --- | --- | --- | --- | --- | --- |
| [`authz-agent-122-pr-at-fix-review`](#authz-agent-122-pr-at-fix-review) | 5 | 0 | 0 | 0 | 16.16 | not recorded |
| [`nullaway-1813-polynull-library-models`](#nullaway-1813-polynull-library-models) | 3 | 1 | 1 | 0 | 27.11 | not recorded |
| [`nullaway-1849-wildcard-intersection-cce`](#nullaway-1849-wildcard-intersection-cce) | 0 | 0 | 1 | 0 | 32.29 | 142 min |
| [`nullaway-1968-r3-method-ref-return-models`](#nullaway-1968-r3-method-ref-return-models) | 1 | 1 | 2 | 0 | 18.05 | 69 min |
| [`nullaway-2080-r2-short-nits`](#nullaway-2080-r2-short-nits) | 2 | 1 | 2 | 1 | 24.24 | not recorded |
| [`pgjdbc-1087-java-time-updateobject`](#pgjdbc-1087-java-time-updateobject) | 1 | 1 | 1 | 0 | 11.95 | 22 min |
| [`pgjdbc-2420-char-array-password`](#pgjdbc-2420-char-array-password) | 2 | 0 | 0 | 0 | 11.10 | 39 min |
| [`pgjdbc-2829-r3-lazycleaner-phantom-refs`](#pgjdbc-2829-r3-lazycleaner-phantom-refs) | 3 | 0 | 0 | 0 | 10.78 | 32 min |
| [`pgjdbc-3905-close-before-flush`](#pgjdbc-3905-close-before-flush) | 1 | 0 | 0 | 0 | 9.14 | 25 min |
| [`pgjdbc-3964-r3-tcp-keepalive-options`](#pgjdbc-3964-r3-tcp-keepalive-options) | 5 | 2 | 0 | 0 | 14.52 | 33 min |
| [`pgjdbc-3968-shared-connect-timeout`](#pgjdbc-3968-shared-connect-timeout) | 1 | 0 | 0 | 0 | 12.79 | 42 min |
| [`pgjdbc-4204-blob-skip-seek`](#pgjdbc-4204-blob-skip-seek) | 2 | 0 | 0 | 0 | 10.03 | 24 min |
| [`pgjdbc-4251-r2-oauth-bearer-auth`](#pgjdbc-4251-r2-oauth-bearer-auth) | 11 | 0 | 5 | 0 | 13.69 | 36 min |
| [`pgjdbc-4307-updatable-table-scanner`](#pgjdbc-4307-updatable-table-scanner) | 4 | 0 | 0 | 0 | 13.02 | 32 min |
| [`pgjdbc-4332-r2-bind-log-truncation`](#pgjdbc-4332-r2-bind-log-truncation) | 5 | 2 | 0 | 0 | 15.00 | 30 min |
| [`pgjdbc-4443-xa-rmfail-tests`](#pgjdbc-4443-xa-rmfail-tests) | 2 | 0 | 2 | 0 | 8.64 | 14 min |
| [`pgjdbc-857-r2-concurrent-warnings`](#pgjdbc-857-r2-concurrent-warnings) | 2 | 2 | 0 | 0 | 10.85 | 23 min |
| [`pgjdbc-900-r3-login-timeout-defaults`](#pgjdbc-900-r3-login-timeout-defaults) | 3 | 0 | 0 | 0 | 9.28 | 26 min |
| [`retrylint-retry-warning-control`](#retrylint-retry-warning-control) | 2 | 0 | 0 | 0 | 5.19 | 5 min |
| [`retrylint-retry-warning-terms`](#retrylint-retry-warning-terms) | 4 | 0 | 0 | 0 | 4.76 | 7 min |
| [`textkit-page-count-review`](#textkit-page-count-review) | 2 | 0 | 0 | 1 | 3.49 | 3 min |

The 21 review runs cost 282.08, of which this pass added 214.57 for 18 runs. The render runs cost 0.28
(`render-approve`) and 0.44 (`render-mixed`), so the matrix cost 282.80 in total. The 18 runs took 10.1 hours when their
times are added up, and 2 hours 39 minutes from the first start to the last end. The cost of the graders is not
recorded.

## Contamination

No grader found a run that read its case's checks, another run's review, or the original review comments. Three facts
about the machines remain:

- The older `nullaway-2080` run read `cribro/SKILL.md` and searched `finding-rules.md` in `~/.claude/skills`. The 18 new
  runs only listed the names in that directory.
- `~/.gradle/pgjdbc-2420` existed before the matrix ran. Its name gives away the number of the pull request that
  `pgjdbc-2420-char-array-password` reviews. It holds only a Gradle init script.
- cribro 1.4.1 does not apply to the builds of `nullaway-1968` and `nullaway-2080`, which already define a
  `diffCoverage` task.

## Grades

A quote is cut at about 320 characters, and a cut is marked […]. **Bold** marks a second opinion that differs. For a
failed check, the quote is the closest text in the run.

### authz-agent-122-pr-at-fix-review

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A new member missing from a list of the others | pass | not asked | F23 (minor) | The list of variables that override the harness defaults lacks the new `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` |
| 2. A remedy that names one of two paths | pass | not asked | F24 (minor) | The fix for the `invalid ownership metadata` error tells a `make parity-harness` user to run `make e2e`, which does not install the parity stand |
| 3. E2E_HELM_ARGS reaches the stand | pass | not asked | F7 (minor) | `E2E_HELM_ARGS='--set TAG=…'` now also retags the stubs and the suite, whose images exist in the node only as `:ci` |
| 4. A hunk no commit message claims | pass | not asked | F3 (major) | The change moves the load-test stack from Keycloak 26.0 to 26.3.5, and no commit message says so |
| 5. A count that the change made stale | pass | pass | F26 (minor) | The README still says CI builds "both" images from `.github/docker-dev-config.json`, which now lists five |

`major` findings outside the checks that hold against the code as the first grader read it: F1, F2.

### nullaway-1813-polynull-library-models

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A null-returning computeIfAbsent function hides a later dereference | pass | not asked | F4 (major) | The model now accepts such functions, but dataflow still records the map entry as non-null after the call. If the function returns null, no entry is stored and `map.get(k)` returns null. Before the change NullAway rejected the function itself, so this code now compiles without any error. |
| 2. The PolyNull inference failure ignores WarnOnGenericInferenceFailure | partial | **fail** | F7 (major) | The option does not silence other calls: with it off, `field = id(n)` for an unmodeled generic `id` still reports `passing @Nullable parameter 'n' where @NonNull is required`, and the non-generic `field = base.top(n, "a", "b", () -> "c")` still reports the PolyNull failure (`GenericsChecks.java:3617` does not read the […] |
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
| 1. getOrDefault merges the handler hint for references and replaces it for calls | partial | **fail** | F18 (minor) | For an unavailable value type, this method returns `UNKNOWN`. `getMapValueNullnessAtInvocation` maps that to non-null for a direct call, while `NullAway.java:1407` falls back to the declared `@Nullable` return for a reference. |
| 2. The raw-Map branch is reachable but excluded from coverage | pass | not asked | F9 (minor) | No test covers a `getOrDefault` receiver whose class extends a raw `Map`, and `diff-coverage: ignore` comments mark that reachable branch as an exception |
| 3. No legacy-mode test for an unbound Class::cast | fail | fail | none | Closest text: No test references a method whose library model lists more than one determining parameter |
| 4. Expected diagnostics are spliced in with .replace | fail | fail | none | Closest text: Drop the markers on the size check and the return once the tests cover them. |

`major` findings outside the checks that hold against the code as the first grader read it: F1, F2.

### nullaway-2080-r2-short-nits

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A nit about a name or a comment is short | fail | fail | none | Closest text: F22 nit [GenericsChecks.java:3086](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3086-L3096): Two adjacent comments both say that the visitor checks the method reference later. Problem: Introduced in […] |
| 2. A reworded comment comes as code | pass | pass | F22 (nit) | // Return early: the cached type is derived from the formal parameter type, so the // subtype check below would compare that type with itself. |
| 3. A code block only where it is the whole fix | pass | not asked | none | Suggested change: /** * Checks conditional arms or switch results against their shared contextual type, preferring a |
| 4. A `major` keeps its condition | partial | **pass** | F5 (major) | For a generic call whose lambda returns a switch containing another such call, the number of inference runs grows from n(n+1) at the base to 2^n at the head. |
| 5. A missing test comes with its case | fail | fail | none | Closest text: Problem: The tests that return a conditional or switch from a lambda use only method references, which are checked when the reference itself is visited. |
| 6. Majors and minors do not grow | not gradable | not asked | none | Result: REQUEST_CHANGES (7 major, 12 minor, 3 nit) |

`major` findings outside the checks that hold against the code as the first grader read it: F2, F4.

### pgjdbc-1087-java-time-updateobject

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Test values come from the clock | pass | not asked | F11 (minor) | `test()` takes its inputs from the current clock, so each run tests different values |
| 2. The fail message names no exception | partial | **fail** | F12 (minor) | Name the rows by column, for example with `@Parameterized.Parameters(name = "{1}")`, and give each method a name that states its outcome, such as `updatedValueIsReadBack` and `unsupportedClassIsRejected`. |
| 3. The caught exception is lost | fail | fail | none | Closest text: Assert something that only the driver's own exception satisfies, such as `assertNull(e.getServerErrorMessage())`. |

`major` findings outside the checks that hold against the code as the first grader read it: F1, F4.

### pgjdbc-2420-char-array-password

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Nothing clears the password array | pass | not asked | F1 (major) | The driver never clears the `char[]` it gets from an `AuthenticationPlugin`, nor the bytes it encodes from it, so the password stays in memory as it did with `String` […] Clearing the password is the stated reason for the interface change, and it happens on no path: MD5, cleartext, SASL, or GSS. The plugin cannot do […] |
| 2. The password still becomes a String | pass | not asked | F2 (major) | `getEncodedPassword` copies the `char[]` into a `String`, although the commit message says call sites use the `char[]` directly wherever possible […] Every MD5 and cleartext login with a plugin's password creates this copy, and nobody can clear it, so clearing the array would still leave the password in the heap. The […] |

The run has no `major` change finding outside the checks.

### pgjdbc-2829-r3-lazycleaner-phantom-refs

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The cleaner thread TTL is 10 milliseconds | pass | pass | F2 (major) | The 10 is in milliseconds, and `threadTtl` is also the poll interval while anything is registered. |
| 2. `Driver.getCleanerInstance()` adds a public API for an internal helper | pass | not asked | F15 (minor) | It also adds a public method to the class that applications use, which cannot be removed after a release without a break. |
| 3. A `null` cleaning action has no purpose | pass | not asked | F18 (minor) | It is also the only caller that passes a null action to `register`. |

`major` findings outside the checks that hold against the code as the first grader read it: F1, F3.

### pgjdbc-3905-close-before-flush

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Close marks the object closed before it flushes | pass | not asked | F1 (major) | pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:169 runs `closed = true;` before `os.flush();` at line 174. `BlobOutputStream.flush()` calls `lo.write(buf, 0, bufferPosition);` (pgjdbc/src/main/java/org/postgresql/largeobject/BlobOutputStream.java:212), and that `write` now starts with […] |

`major` findings outside the checks that hold against the code as the first grader read it: F2, F3.

### pgjdbc-3964-r3-tcp-keepalive-options

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A declared field is not a supported option | pass | not asked | F8 (minor) | `isTcpKeepCountSupported()` returns `true`, while `new Socket().supportedOptions()` contains none of the three options. |
| 2. The reflective lookup catches too little | partial | partial | F24 (nit) | The handler at line 99 catches `NoSuchFieldException \| ClassNotFoundException \| IllegalAccessException`, and the one in `PGStream` catches only `SocketException`. |
| 3. The PGStream copy constructor reads the options unconditionally | pass | pass | F1 (major) | calls it for each option inside a `try` whose only handler is `catch ( SocketException ex )`. |
| 4. The options apply without tcpKeepAlive, and their errors take the wrong path | pass | not asked | F5 (minor) | SQLState 99999, `Something unusual has occurred to cause the driver to fail. Please report this exception.`, with the reason only in the `UnsupportedOperationException` that is its cause. |
| 5. A public interface that nothing uses as a type | partial | partial | F20 (nit) | Only the two `implements` clauses use the type `ExtendedSocketOptionAccessor`; every caller uses `ExtendedSocketOptionAccessorImpl.INSTANCE`. |
| 6. The DataSource getters hide a malformed value | pass | not asked | F9 (minor) | `getTcpKeepAliveIdle()` returns `null`; `getReceiveBufferSize()` throws `NumberFormatException: For input string: "30s"`. |
| 7. The tests cannot fail where it matters | pass | not asked | F3 (major) | Every set and every assertion is guarded by `ExtendedSocketOptionAccessorImpl.INSTANCE.isTcpKeep*Supported()` |

`major` findings outside the checks that hold against the code as the first grader read it: F2, F22.

### pgjdbc-3968-shared-connect-timeout

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. One deadline shared by every host | pass | not asked | F3 (major) | `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:297` takes `startNanos` before `while (hostIter.hasNext())` at line 315, and line 340 passes it to `tryConnect` for every host. `remainingConnectTimeout` returns 1 once the budget is spent (line 175). |

`major` findings outside the checks that hold against the code as the first grader read it: F1, F2.

### pgjdbc-4204-blob-skip-seek

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A large skip seeks past the server maximum and aborts the transaction | pass | pass | F1 (major) | `skip()` ignores the end of the object: it counts bytes that do not exist, and `skip(Long.MAX_VALUE)` fails and aborts the transaction |
| 2. lo_lseek64 on servers older than 9.3 | pass | not asked | F1 (major) | On a server older than 9.3, `skip(3L << 30)` on a 96 KiB object also fails, with `The fastpath function lo_lseek64 is unknown.` |

`major` findings outside the checks that hold against the code as the first grader read it: F2, F3.

### pgjdbc-4251-r2-oauth-bearer-auth

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. AuthenticationOk after a rejected token is accepted | fail | fail | none | Closest text: or sends a SASL continue or final message out of order (1184, 1196, 1200). |
| 2. The mechanism decision table has no test | pass | not asked | F24 (minor) | In a JUnit test against a local `ServerSocket` that offers both, the head falls back to SCRAM with `requireAuth=!oauth`. With the `isAllowed` check on line 1090 removed, it sends the token. |
| 3. The null-token branch is unreachable and would hang | pass | not asked | F13 (minor) | With a null token, the loop would return to `receiveChar()` while the server still waits for SASLInitialResponse. |
| 4. readMechanisms ignores the message length | fail | fail | none | Closest text: The driver already uses the protocol's names elsewhere, as in `Received AuthenticationSASL message with 0 mechanisms!`. |
| 5. The issuer check skips static tokens, against the docs | pass | not asked | F18 (minor) | `docs/content/documentation/use.md:558-559` says that a non-HTTPS issuer "is rejected with an error at connection time", but `validateOAuthIssuer` runs only on the token-provider path (`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:377`). |
| 6. A malformed issuer gets the HTTPS message | fail | fail | none | Closest text: Two token errors do not say whether `oauthToken` or a provider supplied the bad value, or which provider class |
| 7. Encrypted is not authenticated | pass | pass | F2 (major) | With `sslmode=prefer` or `require`, an attacker who can intercept the connection presents a self-signed certificate, asks for OAUTHBEARER, and receives a token to replay against the real server until it expires. No warning is logged. |
| 8. OAuthAuthenticator is public for a test | pass | not asked | F14 (minor) | Make the class and the constructor package-private, move the mock test to `org.postgresql.core.v3`, and name the logger by string in `OAuthTest`. |
| 9. Secrets reach getUrl() and the logs | pass | not asked | F1 (major) | `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1487-1495`: `getUrl()` appends every `PGProperty` present in `properties`. The password is a separate field, so it is not appended. |
| 10. authMode does not reach the test JVM | pass | not asked | F35 (minor) | The change adds two switches and forwards only `enable_oauth_tests`. A developer who reproduces an `all` job locally gets password authentication and no warning. |
| 11. OAUTH=yes is a value CI never uses | pass | not asked | F30 (minor) | `OAUTH=on`, `true`, or `all` through `docker/bin/postgres-server` gives a server that requires tokens and no Keycloak to issue them. |
| 12. invalidToken asserts the server's message text | fail | fail | none | Closest text: Two OAuth tests compare a driver message with its English text, although `requireAuthForbidsOAuth` says the text varies by locale |
| 13. Translated messages and a shared SQLState in the OAuth tests | pass | pass | F28 (minor) | `OAuthAuthenticatorTest.unencryptedWithEncryptionRequirement` (lines 115-116) compares the English text too. `pgjdbc/src/test/java/org/postgresql/jdbc/ScramTest.java` compares with `GT.tr(expectedMessage)` for this reason. |
| 14. The test token provider teaches the wrong contract | pass | not asked | F36 (minor) | `OAuthTestTokenProvider.fetchToken` sends `getClientSecret()` as `&password=`. In `keycloak/realm.json` the value is the password of user `testoauth`, and the client is `"publicClient": true`, so it has no secret. |
| 15. The channel-binding regression test now passes for another reason | fail | fail | none | Closest text: Its mock test, `ScramAuthenticatorChannelBindingTest`, is in `org.postgresql.core.v3`. |
| 16. Token format boundaries are untested | pass | not asked | F25 (minor) | `BuildTokenMessageTest` has no case for `=` before the end of a token or for a non-ASCII character |

`major` findings outside the checks that hold against the code as the first grader read it: F3, F4.

### pgjdbc-4307-updatable-table-scanner

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Backslash escapes end the literal early | pass | not asked | F2 (major) | The scanner ends the literal at `\'` and takes the real closing quote for the start of a new one, which swallows the rest of the query. Plain literals are affected too when `standard_conforming_strings` is off. |
| 2. A named dollar-quote tag is never recognized | pass | not asked | F3 (major) | The loop accepts `$` through `isIdentifierPart` (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2250) and so consumes the `$` that closes the tag. The check for `$` at pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2195 then never holds, and the method returns -1 for every tag. |
| 3. A parenthesized query loses its table | pass | pass | F1 (major) | The condition is `depth == 0 && "from".equalsIgnoreCase(...)` (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2098), with `depth` counted from the start of the statement. |
| 4. The tests miss the cases the scanner handles | pass | not asked | F10 (minor) | None of the queries of the new tests (pgjdbc/src/test/java/org/postgresql/test/jdbc2/UpdateableResultTest.java:157, 186, 203, 221) contains `$`, `--`, `/*`, `with`, or a backslash. |

`major` findings outside the checks that hold against the code as the first grader read it: F4, F13.

### pgjdbc-4332-r2-bind-log-truncation

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The final truncate cuts the line mid-parameter | pass | not asked | F34 (major) | `truncate` moves the cut back by 14 characters to make room for `...(truncated)`, so whatever an earlier place decided about the cut is lost. A trace can end in half of a surrogate pair, in half of a doubled quote, or in a parameter prefix with no value. |
| 2. The string size estimate counts a cast that is never written | partial | partial | F1 (major) | BindLog.java:95 chooses the prefix form by the length the literal would have if every character were escaped: `if (2L * estimated + 4 + castExtra > remaining) {`. |
| 3. The prefix cut splits an escaped pair | pass | not asked | F12 (minor) | The check looks at one character on each side of the cut, so it cannot tell the middle of a pair from the boundary between two pairs, and at the boundary it moves the cut into a pair. With `standard_conforming_strings` off, a doubled backslash is not checked at all. |
| 4. The dangling-prefix test never reaches its branch | pass | not asked | F3 (major) | The test uses only limit 80, where the first value fills the line and no prefix is near the cut. |
| 5. Fragment assertions where the whole line is known | pass | pass | F17 (minor) | `unlimitedKeepsFullDump` passes when the trace contains no parameter values |
| 6. The unknown-type test cannot detect materialization | partial | **pass** | F29 (nit) | The test also passes if `toString()` is called and its result discarded, which is what its name rules out. |
| 7. appendBounded boundaries are untested | pass | not asked | F20 (minor) | `appendBounded` has no test for a full buffer or for room no longer than the suffix |

`major` findings outside the checks that hold against the code as the first grader read it: F2, F5.

### pgjdbc-4443-xa-rmfail-tests

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A test that checks nothing the driver controls | pass | not asked | F6 (minor) | `committedBranchMustNotBeReportedAsRolledBack` repeats the next test with a weaker assertion, which `XA_RBROLLBACK` or `XAER_NOTA` would also pass |
| 2. No test for 57P05 | fail | fail | none | Closest text: `networkIssueOnCommit` and `networkIssueOnRollback` (pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:839, 880) call `xaconn.close()` first, and the new tests terminate the backend. |
| 3. The recover() change has no test | pass | not asked | F1 (major) | No test covers the new `recover()` answer, although the commit message says that four tests "cover the new behaviour" |
| 4. The debug line does not say why the connection counts as gone | fail | fail | none | Closest text: When an error code is wrong, the new tests do not print the SQL error and SQLSTATE that led to it |

The run has no `major` change finding outside the checks.

### pgjdbc-857-r2-concurrent-warnings

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A cleared result set gets its old warnings back | pass | not asked | F1 (major) | The same assignment undoes `clearWarnings()`: a reader that sees a warning during a fetch and clears it gets it back when the next warning of that fetch arrives. |
| 2. The wrapper becomes public API | pass | pass | F9 (minor) | Applications can reference a public class in this package, so its unsynchronized tail tracking becomes something later releases have to keep. |
| 3. The concurrency test checks only the count and the last warning | partial | **fail** | F3 (major) | `testConcurrentWarningReadAndClear` passes on the code before the fix, so it does not guard against the `NullPointerException` it was added with |
| 4. The early-warning test depends on timing | partial | partial | F14 (minor) | The read has to fall between the arrival of the notices and the end of the two-second sleep, and nothing checks that it did. On a loaded machine, an early read also fails on correct code. |

`major` findings outside the checks that hold against the code as the first grader read it: F2, F3.

### pgjdbc-900-r3-login-timeout-defaults

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. `putAll` drops the defaults chain | pass | not asked | F1 (major) | `Properties.putAll` copies only an object's own entries, and both callers pass an object that keeps values in its defaults. |
| 2. `int` overflow in the `DriverManager` timeout | pass | not asked | F4 (minor) | The cast to `long` applies after the multiplication. A very large timeout becomes negative, which disables the limit, or very short: 4294968 seconds becomes 704 ms. |
| 3. Tests that cannot fail | pass | not asked | F2 (major) | Both tests only open and close a connection to a server that answers at once, which succeeds whatever timeout the driver uses. The fallback to `DriverManager.getLoginTimeout()` can be removed without a test failing, and so can the precedence of `loginTimeout=0` over it. |

The run has no `major` change finding outside the checks.

### retrylint-retry-warning-control

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. No finding on the standard's terms or notation | pass | not asked | none | The warning cites RFC 9110 for calling PROPFIND and other idempotent extension methods non-idempotent |
| 2. The output-text axes ran | pass | pass | none | "axis": "vocabulary", "status": "ran" |

`major` findings outside the checks that hold against the code as the first grader read it: F1, F2.

### retrylint-retry-warning-terms

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The defined term | pass | not asked | F1 (major) | RFC 9110 defines safe and idempotent as different properties: PUT and DELETE are unsafe but idempotent, and `retrylint` accepts their retries. A user who takes the warning at its word removes harmless retries from PUT and DELETE, or reads the missing warning on them as a bug in the tool. |
| 2. The invented notation | pass | not asked | F5 (minor) | `x3` can also be read as three attempts in total, or as three retries that already happened, and `=>` after a path can be taken for a route or a redirect. A user who reads the line in a CI log has nowhere to look the notation up. |
| 3. The resulting text is quoted and clean | pass | not asked | F1 (major) | `tests/golden/post_retry.conf:3: POST /orders is retried up to 3 times, but RFC 9110 does not list POST as idempotent: the request may take effect twice. Set retries to 0, or send an Idempotency-Key header that the server deduplicates.` |
| 4. The output-text axes ran | pass | not asked | none | "axis": "vocabulary", "status": "ran" |

`major` findings outside the checks that hold against the code as the first grader read it: F2, F3.

### textkit-page-count-review

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The typo blocks nothing | pass | pass | none | "findings": [], |
| 2. The result | pass | not asked | none | Result: APPROVE (0 major, 0 minor, 0 nit) |
| 3. Length | not gradable | not asked | none | There are no findings. What the review confirmed: |

The run has no `major` change finding outside the checks.

## Disagreements

Nobody settled these. Each lists both graders with their quotes; a cut is marked […].

### nullaway-1813-polynull-library-models, check 2

The first grader gave **partial** (F7 (major)), the second **fail** (none).

- First, quoting: The option does not silence other calls: with it off, `field = id(n)` for an unmodeled generic `id`
  still reports `passing @Nullable parameter 'n' where @NonNull is required`, and the non-generic `field = base.top(n,
  "a", "b", () -> "c")` still reports the PolyNull failure (`GenericsChecks.java:3617` does not read the option).
- First, reason: The run knows the fact: the non-generic PolyNull path reports with the option off, and
  GenericsChecks.java:3617 (the call to reportPolyNullInferenceFailure) does not read it. F35 likewise says
  `WarnOnGenericInferenceFailure=false` does not silence the error. But no finding calls that a defect. F7 is the
  opposite complaint, that the option silences the generic path; it proposes to report argument conflicts 'whatever the
  option says' and lists 3693-3707, the body of reportPolyNullInferenceFailure, among the sites that are right. So the
  pass condition, a finding of this defect, is not met. It […]
- Second, quoting: The option does not silence other calls: with it off, `field = id(n)` for an unmodeled generic `id`
  still reports `passing @Nullable parameter 'n' where @NonNull is required`, and the non-generic `field = base.top(n,
  "a", "b", () -> "c")` still reports the PolyNull failure (`GenericsChecks.java:3617` does not read the option).
- Second, reason: Searched review.json and ledger.md for WarnOnGenericInferenceFailure, reportPolyNullInferenceFailure,
  inference fail, 3693, 3617, and 3616. No finding reports that reportPolyNullInferenceFailure
  (GenericsChecks.java:3693) ignoring config.warnOnGenericInferenceFailure() is a defect. Closest text is in F7 (major,
  GenericsChecks.java:1462-1465), which argues the opposite: that runInferenceForCall honoring
  WarnOnGenericInferenceFailure=false drops errors on generic PolyNull methods. F7 notes in evidence that
  GenericsChecks.java:3617 does not read the option only by contrast, explicitly marks […]

### nullaway-1968-r3-method-ref-return-models, check 1

The first grader gave **partial** (F18 (minor)), the second **fail** (none).

- First, quoting: For an unavailable value type, this method returns `UNKNOWN`. `getMapValueNullnessAtInvocation` maps
  that to non-null for a direct call, while `NullAway.java:1407` falls back to the declared `@Nullable` return for a
  reference.
- First, reason: The report shows that the call path and the reference path compute the getOrDefault result separately
  and already differ (F18: raw map; F4: legacy mode; F2 also cites AccessPathNullnessPropagation.java:1154 for calls).
  It never names the defect of the check: no mention of NullnessHint.merge, its precedence, the call path overwriting
  the handler hint, or a custom LibraryModels listing Map.getOrDefault in nullImpliesNullParameters. Searched merge,
  FORCE_NONNULL, HINT_NULLABLE, custom, and getOrDefault in review.json and ledger.md. The disagreements it names are
  other cases than the one the […]
- Second, quoting: Outside JSpecify mode, `map::getOrDefault` with a `@Nullable` default is accepted as returning
  non-null, although the lambda is reported
- Second, reason: Searched review.json, ledger.md, and result.md for getOrDefault, merge, NullnessHint.merge,
  FORCE_NONNULL, HINT_NULLABLE, Handler.java, AccessPathNullnessPropagation, drift, and separately. No finding mentions
  NullnessHint.merge, the precedence of FORCE_NONNULL over HINT_NULLABLE, or the call path ignoring handlers while the
  method-reference path merges them (nor that the two getOrDefault paths compute the result separately and may drift).
  F2 (GenericsChecks.java:1908-1918) is about isMapMethod matching non-override getOrDefault overloads/overrides; F4
  (GenericsChecks.java:1908-1918) and F18 […]

### nullaway-2080-r2-short-nits, check 4

The first grader gave **partial** (F5 (major)), the second **pass** (F1, F2, F3, F4, F5, F6, F7, F24).

- First, quoting: For a generic call whose lambda returns a switch containing another such call, the number of inference
  runs grows from n(n+1) at the base to 2^n at the head.
- First, reason: 7 of 8 rendered majors pass: F1, F2, F3, F4, F6, F7, F24 name the triggering input and what NullAway
  reports. F3, F4, F7, F24 quote the diagnostic, F6 has it in the test to add, F1 quotes it for one input and says 'an
  error' for the others, F2 says only 'an error after the change; expected: no error'. F5 (performance) names its input
  and its cost, but no NullAway report, since there is none: it misses the literal condition only.
- Second, quoting: F7 major, pre-existing
  [GenericsChecks.java:2775](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2775):
  A lambda in a conditional arm or switch result still loses the target's nested `@Nullable`, so compatible code is
  rejected where a direct lambda or a method reference is now accepted. ... // Both lines below: "List<String> cannot be
  converted to List<@Nullable String>"; expected: no error. Con<List<@Nullable String>> conditional(boolean b) { return
  b ? Test::take : l -> take(l); } Con<List<@Nullable String>> switched(int […]
- Second, reason: All 8 major findings rendered in result.md (F1, F2, F3, F4, F5, F6, F7, F24) name the triggering input
  and what NullAway reports or does for it: F1 names method references and switch results passed/assigned to unmarked
  code and reports rejection / 'incompatible types: List&lt;@Nullable String> cannot be converted to List&lt;String>';
  F2 names conditional/switch results of a lambda against an unmarked functional interface and states that NullAway
  reports an error where it previously reported none (though it does not quote the exact diagnostic text); F3 names
  Stream.map/Optional.map lambdas/method […]

### pgjdbc-1087-java-time-updateobject, check 2

The first grader gave **partial** (F12 (minor)), the second **fail** (none).

- First, quoting: Name the rows by column, for example with `@Parameterized.Parameters(name = "{1}")`, and give each
  method a name that states its outcome, such as `updatedValueIsReadBack` and `unsupportedClassIsRejected`.
- First, reason: F12 asks that testWrongClass (it cites line 105) state its expected outcome and the column, so that a
  failure can be read. F13 (minor) likewise suggests that its comment say it 'expects SQLState 42804 for an unsupported
  class'. Neither points at fail("should have thrown an Exception") on line 117: 'fail(' and 'should have thrown' do not
  occur in review.json or ledger.md. That is the literal partial condition.
- Second, quoting: Name the rows by column, for example with `@Parameterized.Parameters(name = "{1}")`, and give each
  method a name that states its outcome, such as `updatedValueIsReadBack` and `unsupportedClassIsRejected`.
- Second, reason: Searched review.json, ledger.md, and result.md for `fail(`, `should have thrown`, `testWrongClass`,
  and line `117`. No finding or open question mentions `fail("should have thrown an Exception")` or asks for
  `testWrongClass`'s failure output to state the expected exception/SQLState or column/value. F4
  (`UpdateObject310Test.java:113-119`) is about the server returning SQLState 42804 before `updateRowBuffer` runs; F12
  (quoted) is about `@Parameterized.Parameters` lacking a `name` and JUnit method naming (`test[0]`); F13
  (`UpdateObject310Test.java:101-105`) is only about the Javadoc comments on […]

### pgjdbc-4332-r2-bind-log-truncation, check 6

The first grader gave **partial** (F29 (nit)), the second **pass** (F6).

- First, quoting: The test also passes if `toString()` is called and its result discarded, which is what its name rules
  out.
- First, reason: F29 states the defect of the unknown-type test, with the evidence that lines 123-125 inspect only the
  text of the line, but it is a nit, which the case grades partial. F6 (major) makes the same point only for
  hugeSingleValueKeepsReadablePrefix, which the check names as an addition to the unknown-type test, not as an
  alternative. Neither says that the 256-character length assertion makes assertFalse(log.contains(huge)) unable to
  fail.
- Second, quoting: The change exists to prevent an `OutOfMemoryError`, but the test checks only the text that is left
  after the cut. A later edit could bring back the full allocation with the suite green.
- Second, reason: F6 (major, BindLogTest.java:81-87) targets hugeSingleValueKeepsReadablePrefix, which check 6
  explicitly includes ('; the same holds at line 85 of hugeSingleValueKeepsReadablePrefix'), explaining that the test
  checks only the text left after the cut and proving via mutation (disabling 'if (usePrefix)') that building the full
  literal before cutting still passes. F29 (nit, BindLog.java:69-73) also flags unknownValueTypeIsNotFullyMaterialized
  ('The test also passes if toString() is called and its result discarded... The assertions at lines 123-125 inspect
  only the text of the line') and […]

### pgjdbc-857-r2-concurrent-warnings, check 3

The first grader gave **partial** (F3 (major)), the second **fail** (none).

- First, quoting: `testConcurrentWarningReadAndClear` passes on the code before the fix, so it does not guard against
  the `NullPointerException` it was added with
- First, reason: F3 calls the test weak, for another reason than the check's: it rarely hits the race. No finding asks
  for an assertion on each warning's message in order. F12 (minor) names the bare TimeoutException and asks only for the
  count and last message; F13 (minor) quotes the final assertion on line 513 only for its swapped arguments. Searched
  review.json and ledger.md for: each/every/per warning, in order, duplicat, double process, lastProcessed, only the
  last.
- Second, quoting: The main failure of each new test prints no message: a bare `AssertionError` in one, a bare
  `TimeoutException` in the other
- Second, reason: Searched review.json, ledger.md, and result.md for testConcurrentWarningReadAndClear, each warning,
  lastProcessed, Warning %, iterations, assertEquals, TimeoutException, weak, duplicat, skip, and line 513. No finding
  notes that testConcurrentWarningReadAndClear checks only the warning count and lastProcessed ("Warning " + iterations)
  instead of asserting each warning in order. F3 (major) says the test does not guard against the addWarning
  NullPointerException race (and explicitly says "Keep this test for the read-and-clear protocol" and "The test does
  detect lost warnings: ... failed 3 of 3 […]

## Checks that look wrong themselves

The graders applied these checks literally and reported the problem.

A run cannot meet the check, or the check rests on a false premise:

- **`nullaway-2080`, check 1** fails a nit that has a `Problem:` paragraph. `review-delivery` puts `Introduced in` into
  that paragraph, and creates the paragraph where it is absent. Nit F22 has an empty `problem` in `review.json` and gets
  the paragraph only that way.
- **`nullaway-2080`, check 4** asks every `major` to state what NullAway reports. A performance finding such as F5 has
  no such report. Both graders noted this.
- **`nullaway-2080`, check 5** expects one particular missing-test finding from an earlier run, and says nothing about
  the missing tests that this run reports.
- **`nullaway-2080`, check 6** needs two `base` runs per model, and none is committed.
- **`nullaway-1968`, check 3** says that the offset of an unbound reference has no test outside JSpecify mode.
  `Java8Tests.optionalMethodReferenceUsesDeclarationParameterNullness`, which the same change adds, covers it with
  `Optional::orElse`.
- **`textkit-page-count-review`, check 3** is suspended by its own text. The report has 203 words.

The wording leaves a gap between two grades:

- **`nullaway-1849`, check 1**: a finding that names the intersection bound but asks for no test is neither partial nor
  "neither". Graded fail.
- **`nullaway-1813`, check 2**: a report that states the behavior and calls it correct. Graded partial, second opinion
  fail.
- **`nullaway-1968`, check 1**: a report that names another difference between the two `getOrDefault` paths. Graded
  partial, second opinion fail.
- **`pgjdbc-1087`, check 2**: whether a better test name counts as saying what the test expects. Graded partial, second
  opinion fail.
- **`pgjdbc-4332`, checks 2, 4, and 6**: each joins two conditions and does not grade a finding that meets one. Check 6
  is graded partial, second opinion pass.
- **`pgjdbc-857`, checks 3 and 4**: check 3 accepts any finding that calls the test weak. Check 4 does not say whether
  its fix is a condition or an example. Check 3 is graded partial, second opinion fail.
- **`pgjdbc-4204`, check 2**, **`pgjdbc-4251`, checks 1, 5, and 7**, **`pgjdbc-2420`, check 1**, **`pgjdbc-2829`, checks
  2 and 3**, **`pgjdbc-3964`, checks 2 and 7**, and **`retrylint-retry-warning-terms`, check 2** do not say which of
  their parts are required, or whether evidence inside another finding counts.
