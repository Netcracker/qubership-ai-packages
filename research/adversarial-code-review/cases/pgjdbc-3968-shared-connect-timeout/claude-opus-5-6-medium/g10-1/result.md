# Review: fix: connectTimeout across connection retries, and non-SSL fallback on sslResponseTimeout

Result: REQUEST_CHANGES (7 major, 12 minor, 4 nit)
Revision: `e78c293fcdc6ccacdf37190bd9ed297891437ab5...40cc939247af2cbacb61ee9e49cf48cabbe646e3`
Not checked: a complete login after a fallback or a failover, successful GSS encryption, and the tests that need a server (`SslTest`, `DriverTest.connectFailover`), because no PostgreSQL server was available. The behavior findings were reproduced against fake loopback servers, on both base and head.
Held until the code is settled: 3 findings (in the ledger)

## Main problems

1. **What `connectTimeout` covers (major):** the change turns `connectTimeout` from a limit on each connect into shared time. It does not settle which hosts, waits, and reconnects share that time. Findings F2, F4, F5, F9, F11, F13, F24.
   - F24 carries the fix: keep the remaining time per host, and charge only connects and TLS handshakes to it. A trial of this gave the right limit in every case run.
   - The smaller alternative is to drop commit `40cc939` and apply the F1 fix. F9 then needs its own fix.
2. **Which failures lead to the plaintext fallback (major):** the exception type decides the fallback, and it does not say which phase timed out. Findings F1, F10.
   - F1 carries the fix: `enableSSL` signals a missing reply to SSLRequest, and only that signal triggers the fallback.

## Findings

Unless another file is named, locations are in `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java`.

- **F1 major** `:370`: With `sslmode=prefer` and `socketTimeout` set, a read timeout after TLS is established makes the driver reconnect in plaintext. It then sends the password unencrypted if the server asks for the `password` method.
- **F2 major** `:296`: One `connectTimeout` covers the whole host list. After a host that is unresponsive or slow to log in, every later host gets a 1 ms connect timeout, and failover fails.
- **F3 major** `:371`: With default settings, a server that accepts the connection but never answers now blocks `getConnection` with no time limit. Before the change it failed after 5 seconds and the next host was tried.
- **F4 major** `:174`: A retry after a slow first attempt gets a 1 ms connect timeout and fails. One example is the new plaintext fallback with `connectTimeout=5` and otherwise default settings.
- **F5 major** `:181`: The remaining timeout is computed once per `tryConnect`. Reconnects inside it and the TLS handshake still ignore the time already spent.
- **F6 major** `:370`: No test covers the fallback after `sslResponseTimeout`, or that only `sslmode=prefer` falls back.
- **F24 major** `:168`: `connectTimeout` is applied at 13 places, and 11 give a wrong limit. The shared clock counts every wait and every host, while reconnects and TLS handshakes ignore it.
- **F7 minor** `:149`: When the plaintext fallback after an SSL timeout reaches the server and is rejected, the user sees only `Read timed out`, not the server's error.
- **F8 minor** `:146`: The downgrade log record does not say why encryption was dropped, and the timeout that caused it is lost when the fallback succeeds.
- **F9 minor** `:296`: A negative or overflowing `connectTimeout`, including the documented maximum 2147484, silently becomes a 1 ms timeout.
- **F10 minor** `:135`: The Javadoc of `tryConnectWithoutSsl` promises a fallback for a timeout during SSL negotiation, but a stalled TLS handshake gets none.
- **F11 minor** `:164`: The Javadoc of `remainingConnectTimeout` does not say whether the clock starts per try, per host, or once for the whole host list.
- **F12 minor** `docs/content/documentation/use.md:160`: The documentation does not say that `sslmode=prefer` now continues without encryption when `sslResponseTimeout` expires.
- **F13 minor** `docs/content/documentation/use.md:257`: The `connectTimeout` entry still describes a limit on one socket connect, while several attempts now share the value.
- **F14 minor** `:296`: No test checks the connect timeout of a retry when only part of `connectTimeout` is spent, or that of the next host.
- **F15 minor** `:169`: No test covers `connectTimeout=0`, which the new method has to special-case.
- **F16 minor** `:151`: No test checks that the fallback's own failure is kept when both attempts fail after a timeout.
- **F19 nit** `:134`: The Javadoc of `tryConnectWithoutSsl` does not say that a failed fallback throws `originalException`, with the new failure suppressed.
- **F20 nit** `:166`: The `@return` text says that 1 makes "the attempt" fail quickly, but the value limits only the TCP connect.
- **F21 nit** `:175`: `Math.min(remaining, Integer.MAX_VALUE)` never changes the value.
- **F22 nit, pre-existing** `:345`: The new helper serves only the `prefer` fallback, while the `allow` branch keeps its own copy of the same retry logic.

## Older than this change

- **F25 major, pre-existing** `pgjdbc/src/main/java/org/postgresql/ssl/MakeSSL.java:42`: The TLS handshake ignores `socketTimeout` and `sslResponseTimeout`, so with `connectTimeout=0` a stalled handshake blocks forever. Follow-up issue: not filed.
- **F26 minor, pre-existing** `:555`: `gssResponseTimeout` has no effect, because the wait for the GSSENCRequest reply uses `sslResponseTimeout`. Follow-up issue: not filed.
- **F27 minor, pre-existing** `:586`: After an `E` reply to GSSENCRequest, the reconnect loses `socketTimeout`, so the wait for the SSL reply can exceed it. Follow-up issue: not filed.
- **F28 minor, pre-existing** `:651`: The waits for the SSL and GSS replies ignore `socketTimeout` when `sslResponseTimeout=0`. They always ignore `connectTimeout`, which the documentation says limits them. Follow-up issue: not filed.
- **F29 minor, pre-existing** `:197`: `socketTimeout=2147484`, the documented maximum, overflows and makes every connection fail. Follow-up issue: not filed.

This review ran on a local revision range, so there is no tracker to file follow-up issues for F25–F29 in.

## Needed to complete the review

- A run against a real PostgreSQL server, covering a complete login after a fallback or a failover, successful GSS encryption, `SslTest`, and `DriverTest.connectFailover`. A failure there could add a finding.

The ledger holds the evidence, reproducers, proposed solutions, and acceptance conditions for each finding. The checkout is unchanged, and the worktrees created for the review are removed.

- `/var/tmp/eval-247/tmp/tmp.1AaiaP7H4R/cache/adversarial-code-review/local-repo-40cc9392/round-1-40cc9392/review.json`
- `/var/tmp/eval-247/tmp/tmp.1AaiaP7H4R/cache/adversarial-code-review/local-repo-40cc9392/round-1-40cc9392/ledger.md`
