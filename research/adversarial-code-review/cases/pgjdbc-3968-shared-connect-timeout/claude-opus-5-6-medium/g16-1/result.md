# Review: sslMode=prefer fallback after sslResponseTimeout, and connectTimeout across connection retries

Result: REQUEST_CHANGES (7 major, 11 minor, 2 nit)
Revision: `e78c293fcdc6ccacdf37190bd9ed297891437ab5...40cc939247af2cbacb61ee9e49cf48cabbe646e3`
Held until the code is settled: 2 findings (in the ledger)

The full `pgjdbc` test suite passes at the head on Linux with PostgreSQL 17. The behavioural defects below were reproduced by comparing base and head, mostly against scripted local servers.

## Main problems

1. **What `connectTimeout` covers (major):** each step of connecting to a host works out its own limit from `connectTimeout`, or applies none. The shared time this change adds starts once for all hosts and leaves a late retry nothing. F21 replaces this with one deadline per host. Findings F3, F4, F5, F7, F11, F21, F22, F23.
2. **When the driver falls back to a non-SSL connection (major):** the fallback is decided by the exception type, which every step of a connection attempt can raise. It should depend on whether the server left the SSL request unanswered. Findings F1, F13.

## Findings

Unless another file is named, locations are in `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java`.

- **F1 major** `:370`: With `sslmode=prefer`, a read timeout after TLS is established makes the driver reconnect and send the password in plaintext. This needs `socketTimeout` to be set.
- **F2 major** `:143`: With default settings, a server that accepts the connection but never answers now blocks `getConnection` forever. Before the change it failed after 5 s.
- **F3 major** `:296`: In a multi-host URL, the time spent on one host counts against `connectTimeout` for all later ones. After an unreachable or slow host they get a 1 ms connect timeout, and failover fails.
- **F4 major** `:174`: A retry on the same host gets a 1 ms connect timeout once earlier steps have used up `connectTimeout`. The new non-SSL fallback therefore fails at `connectTimeout` of 5 s or less, and older fallbacks break too.
- **F5 major** `:181`: The remaining time is computed once per `tryConnect` call, so reconnects inside it and the TLS handshake still get more than what is left of `connectTimeout`.
- **F6 major** `:370`: No test covers the new fallback from an SSL response timeout to plaintext, nor that it is limited to `sslmode=prefer`.
- **F21 major** `:168`: The driver works out the limit that `connectTimeout` sets separately at each step of connecting to a host, and most steps get it wrong. Compute it from one per-host deadline when each step starts.
- **F7 minor** `:296`: `connectTimeout=2147484`, the documented maximum, and negative values are now silently treated as a 1 ms timeout.
- **F8 minor** `:172`: No test checks the connect timeout that the plaintext retry gets after an SSL response timeout.
- **F9 minor** `:169`: No test covers `connectTimeout=0`, which the new `remainingConnectTimeout` has to keep unlimited.
- **F10 minor** `:149`: No test checks which exception the user gets when the plaintext retry after a timeout fails as well.
- **F11 minor** `docs/content/documentation/use.md:257`: The `connectTimeout` documentation still describes a limit on one socket connect, although retries now share the time.
- **F12 minor** `docs/content/documentation/use.md:160`: The `sslResponseTimeout` and `sslmode` entries do not say that `prefer` retries without encryption when the server does not answer the SSL request in time.
- **F13 minor** `:135`: The Javadoc says that a timeout during SSL negotiation falls back to plaintext, but a TLS handshake that times out does not.
- **F14 minor** `:344`: The change drops the only explanation of why SQLState 28000 leads to a retry without SSL.
- **F15 minor** `:146`: The log record of a downgrade does not say why the driver gave up on SSL.
- **F16 minor, pre-existing** `:348`: The `allow` branch keeps its own copy of the retry logic that `tryConnectWithoutSsl` now holds for `prefer`.
- **F22 minor, pre-existing** `:645`: The wait for the reply to SSLRequest is not limited by `connectTimeout`, although the documentation says it is.
- **F23 minor, pre-existing** `:555`: The wait for the reply to GSSENCRequest ignores both `connectTimeout` and `gssResponseTimeout`, the two options documented to limit it.
- **F19 nit** `:138`: The Javadoc of `tryConnectWithoutSsl` does not say which exception the caller gets when the plaintext attempt also fails.
- **F20 nit** `:164`: The `@param startNanos` text says "when the connection attempt began", but the value is taken before the first attempt and shared by the retries.

## Older than this change

- **F24 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/PGStream.java:268`: The connect timeout is computed before the host name is looked up, so a slow lookup is added to `connectTimeout`. Follow-up issue: not filed.

This review ran on a local clone, so there is no tracker to file F24 in.

## Needed to complete the review

- Which exception and stack trace does the failing Windows CI run show? The review ran on Linux only and did not reproduce that failure. If the timeout there is not the wait for the reply to SSLRequest, the first commit does not fix it.

The ledger has the evidence, proposed fixes and acceptance checks for every finding. The review's worktrees and containers are removed, and your checkout is unchanged.

Files are in `/var/tmp/eval-247/tmp/tmp.MkaFRRfeCA/cache/adversarial-code-review/local-repo-40cc9392/round-1-40cc9392/`:
- `review.json`
- `ledger.md`
