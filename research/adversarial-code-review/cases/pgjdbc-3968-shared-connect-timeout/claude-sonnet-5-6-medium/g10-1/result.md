# Review: honour `connectTimeout` on retries, and fall back to non-SSL after `sslResponseTimeout` with `sslMode=prefer`

Result: REQUEST_CHANGES (7 major, 7 minor, 5 nit)
Revision: `e78c293fcdc6ccacdf37190bd9ed297891437ab5...40cc939247af2cbacb61ee9e49cf48cabbe646e3`
Held until the code is settled: 1 finding (in the ledger)

The most serious problem is F1: with the default `sslmode=prefer`, the new fallback can resend the password without encryption after TLS was already established. F2, F3 and F21 are connections that worked, or failed in bounded time, before this change. Runtime behaviour was checked against fake local servers, not a real PostgreSQL server.

## Main problems

1. **The plaintext fallback is chosen by exception type, not by the step that failed (major).** `prefer` catches every `SocketTimeoutException` from the whole attempt, not only a missing reply to SSLRequest. Findings F1, F7, F12.
2. **The connect deadline does not govern the whole connection attempt (major).** One clock starts before the host loop and limits only the TCP connect, so some steps overrun it and later attempts get 1 ms. Findings F2, F3, F4, F5, F8, F10, F11, F16, F21, F23. F4 carries the proposed fix: one deadline per host that limits each step.

## Findings

Locations are in `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java` unless another file is named.

- **F1 major** `:370-375`: With `sslmode=prefer`, any connect or read timeout, even after TLS is established, makes the driver retry without SSL and can send the password in clear text.
- **F2 major** `:296-297`: `connectTimeout` is now one budget for the whole host list, so after one unresponsive host every later host gets a 1 ms connect timeout.
- **F3 major** `:144-145`: Against a server that accepts TCP but never replies, default properties now block forever instead of failing after `sslResponseTimeout`.
- **F4 major** `:181`: `connectTimeout` still does not bound a retried connection; only the TCP connect gets the time left, computed once per attempt.
- **F5 major** `:370-372`: The new timeout fallback gets a 1 ms connect timeout when the SSL response wait has used up `connectTimeout`.
- **F6 major** `:370-375`: No test fails if the fallback after `sslResponseTimeout` is removed.
- **F21 major** `:342-351`: With `prefer` or `allow`, the retry after a SQLState 28000 rejection gets 1 ms once the rejection has used up `connectTimeout`.
- **F7 minor** `:134-139`: The `tryConnectWithoutSsl` Javadoc does not match what triggers the method.
- **F8 minor** `:165-168`: The `remainingConnectTimeout` Javadoc says a passed deadline makes the attempt fail quickly, but the 1 ms limits only the TCP connect.
- **F9 minor** `:146-147`: A fallback to plaintext after a timeout is logged without its cause.
- **F10 minor** `:174-175`: When earlier attempts have used up `connectTimeout`, the error reports a plain connect timeout for a host that was given 1 ms.
- **F11 minor** `docs/content/documentation/use.md:257-259`: The `connectTimeout` documentation does not say that one budget now covers retries and hosts.
- **F12 minor** `docs/content/documentation/use.md:116-117`: The `sslmode` documentation does not say that `prefer` now falls back to plaintext on a timeout.
- **F13 minor** `:168-175`: No test covers `connectTimeout=0` or an exhausted deadline.
- **F23 minor, pre-existing** `:296`: `connectTimeout` above 2147483 s overflows, so the documented maximum 2147484 fails to connect.
- **F14 nit, medium confidence** `:342-344`: No comment now says why a SQLState 28000 rejection is retried without SSL.
- **F15 nit** `:134-139`: The Javadoc does not say that the caller gets `originalException` if the plaintext attempt also fails.
- **F16 nit** `:164-168`: "When the connection attempt began" does not say whether the clock is per try, per host, or per call.
- **F18 nit** `:175`: `Math.min(remaining, Integer.MAX_VALUE)` can never take effect.

## Older than this change

- **F22 major, pre-existing** `:555`: The GSS encryption response wait reads `sslResponseTimeout`, so `gssResponseTimeout` has no effect. Follow-up issue: not filed.
- **F19 nit, pre-existing** `:361`: A comment in the `ALLOW` branch says the non-SSL attempt failed, but it is the SSL attempt. Follow-up issue: not filed.
- **F20 nit, pre-existing** `:345-354`: The `ALLOW` fallback repeats the retry block of `tryConnectWithoutSsl`. Follow-up issue: not filed.

This is a local review, so there is no tracker to file these in.

## Needed to complete the review

- **No PostgreSQL server:** a successful plaintext fallback, the `ALLOW` upgrade to SSL, and a real TLS session stalling during authentication were not run. A real-server run could change how F1 and the retry findings behave in practice.
- **libpq not consulted:** its per-host `connect_timeout` and `sslmode` fallback rules were recalled from memory. They bear on the intended behaviour in F1 and F2.
- **Test run:** `ConnectTimeoutTest` passed, but 6446 of 7707 tests failed for lack of a server. Tests executed 16 of the 26 changed lines that coverage counted. The build needed JDK 21, because it fails on the default JDK 25.

Nothing was published or changed in your checkout. The review's clone and worktrees are removed. Files are in `/var/tmp/eval-247/tmp/tmp.lbaegEKicq/cache/adversarial-code-review/local-repo-40cc9392/round-1-40cc9392/`:
- `ledger.md`: every finding with its evidence, proposed fix and acceptance check
- `review.json`
