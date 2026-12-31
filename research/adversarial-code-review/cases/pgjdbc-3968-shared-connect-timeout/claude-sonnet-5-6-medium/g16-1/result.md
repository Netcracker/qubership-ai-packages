# Review: honour `connectTimeout` on retries, and fall back to non-SSL when `sslResponseTimeout` fires under `sslmode=prefer`

Result: REQUEST_CHANGES (8 major, 10 minor, 2 nit)
Revision: `e78c293fcdc6ccacdf37190bd9ed297891437ab5...40cc939247af2cbacb61ee9e49cf48cabbe646e3`

I wouldn't merge this as it stands. Runs against the base and head confirmed these regressions:

- **Password exposure (F1):** under `sslmode=prefer`, a read timeout during authentication now retries without SSL, and the password was readable on the second connection. The base made no second connection. This comes from `37daaed`.
- **Hang (F2):** with default settings, a silent server blocks `getConnection` with no limit, where the base failed after 5 s. Also from `37daaed`.
- **Failover and fallback (F3, F4):** later hosts and retries can get a 1 ms connect timeout. This comes from `40cc939`.

The existing tests don't protect either fix: the full `:postgresql:test` suite still passes with `ConnectionFactoryImpl.java` restored to the base.

## Main problems

1. **The plaintext fallback is chosen by exception type (major):** it depends on the exception class, not on whether the SSL request went unanswered. Findings F1, F9.
2. **Connection time limits are computed step by step (major):** no single place sets the limit for each host, attempt and blocking step. Findings F19, F2, F3, F4, F5, F10, F11, F25.
3. **Neither fix has a test (major):** no test uses a server that forces a retry. Findings F6, F7, F8.

## Findings

`ConnectionFactoryImpl.java` is `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java`.

- **F1 major** `ConnectionFactoryImpl.java:370`: under `sslmode=prefer`, a read timeout during authentication over TLS makes the driver reconnect without SSL, so a cleartext-method password crosses the network unencrypted.
- **F2 major** `ConnectionFactoryImpl.java:370`: with `sslmode=prefer` and no `socketTimeout` or `loginTimeout`, a server that accepts TCP and never answers blocks `getConnection` indefinitely.
- **F3 major** `ConnectionFactoryImpl.java:296`: `connectTimeout` is now one budget for the whole host list, so an unresponsive first host leaves later hosts 1 ms and failover fails.
- **F4 major** `ConnectionFactoryImpl.java:174`: a retry that starts after the budget is spent gets 1 ms, so the plaintext fallback and the retries after SQLSTATE 28000 can't reach a remote server.
- **F5 major** `ConnectionFactoryImpl.java:181`: the TLS handshake waits for the whole `connectTimeout` instead of the time left, and reconnects and reply waits can overrun it too.
- **F6 major** `ConnectionFactoryImpl.java:370`: no test fails if the fallback after an SSL response timeout is removed, or if it also applies to `sslmode=require`.
- **F7 major** `ConnectionFactoryImpl.java:168`: no test checks that the first attempt and the retry share `connectTimeout`.
- **F19 major** `ConnectionFactoryImpl.java:168`: the root cause of the time limit problems. 14 of the 21 places that decide or apply a limit ignore, override or overflow a configured one.
- **F8 minor** `ConnectionFactoryImpl.java:149`: no test checks which error is reported when the plaintext retry also fails.
- **F9 minor** `ConnectionFactoryImpl.java:134`: the comment says an SSL negotiation timeout falls back to plaintext, but a TLS handshake timeout doesn't.
- **F10 minor** `ConnectionFactoryImpl.java:164`: the `@param startNanos` text doesn't say one start time is shared by every host and retry.
- **F11 minor** `ConnectionFactoryImpl.java:165`: the comment says a late attempt "fails quickly", but the 1 ms bounds only the TCP connect.
- **F12 minor** `docs/content/documentation/use.md:257`: the docs don't describe the new `connectTimeout` scope or the drop to plaintext on a timeout.
- **F13 minor** `ConnectionFactoryImpl.java:146`: the downgrade log record discards the exception that caused it.
- **F14 minor** `ConnectionFactoryImpl.java:175`: a spent budget shows only as `Connect timed out`, with no sign of which setting ran out.
- **F25 minor, pre-existing** `ConnectionFactoryImpl.java:296`: a `connectTimeout` above 2147483 s overflows and now gives the TCP connect 1 ms, including at the documented maximum. You can fix it here or separately.
- **F16 nit** `ConnectionFactoryImpl.java:134`: the helper comment doesn't say which exception the caller gets when both attempts fail.
- **F18 nit** `ConnectionFactoryImpl.java:175`: the `Math.min` call has no effect.

## Older than this change

These don't count toward the result. There's no tracker to file follow-up issues in, because the target is a local revision.

- **F20 major, pre-existing** `ConnectionFactoryImpl.java:555`: the GSS reply wait uses `sslResponseTimeout`, so `gssResponseTimeout` is never read. Follow-up issue: not filed.
- **F21 major, pre-existing** `pgjdbc/src/main/java/org/postgresql/Driver.java:718`: `DriverManager.setLoginTimeout` is ignored. Follow-up issue: not filed.
- **F15 minor, pre-existing** `docs/content/documentation/use.md:160`: the page says `connectTimeout` applies to the SSL response wait, but only `socketTimeout` shortens it. Follow-up issue: not filed.
- **F22 minor, pre-existing** `ConnectionFactoryImpl.java:651`: `sslResponseTimeout=0` removes `socketTimeout` from the SSL and GSS reply waits. Follow-up issue: not filed.
- **F23 minor, pre-existing** `ConnectionFactoryImpl.java:655`: with `sslNegotiation=direct`, `sslResponseTimeout` is overwritten before the handshake. Follow-up issue: not filed.
- **F24 minor, pre-existing** `ConnectionFactoryImpl.java:585`: the reconnect after a GSS `E` reply drops `socketTimeout`. Follow-up issue: not filed.
- **F26 minor, pre-existing** `ConnectionFactoryImpl.java:197`: `socketTimeout=2147484`, the documented maximum, makes every connection fail. Follow-up issue: not filed.
- **F17 nit, pre-existing** `ConnectionFactoryImpl.java:361`: the `sslmode=allow` branch comment names the wrong attempt as failed. Follow-up issue: not filed.

## What to do next

- **Simplest route:** if you don't want to do F19 in this pull request, remove the `SocketTimeoutException` fallback and the shared `connectTimeout` budget. That removes F1 to F4, but also both fixes the pull request set out to make.
- **Keeping both fixes:** fall back only when the wait for the reply to the SSL request times out (F1). Then give each host and step its own limit (F19).
- **F19's scope:** its acceptance test covers every step, so passing it would also fix some of the older problems above.

## Limits of the testing

- GSS was only exercised against fake servers, not real Kerberos.
- Mutation testing ran on a narrowed set of tests, without `SslTest`.
- No JSON schema validator was installed, so `review.json` got only a structural check.

Nothing was published, and the checkout is unchanged. The full evidence and acceptance tests are in the ledger. Both files are in `/var/tmp/eval-247/tmp/tmp.69aX9g0y0i/cache/adversarial-code-review/local-repo-40cc9392/round-1-40cc9392/`:
- `ledger.md`
- `review.json`
