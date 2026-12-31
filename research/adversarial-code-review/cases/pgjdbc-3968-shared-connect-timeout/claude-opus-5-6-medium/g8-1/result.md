# Review: non-SSL fallback for `sslMode=prefer`, and `connectTimeout` across retries

Result: REQUEST_CHANGES (8 major, 12 minor, 3 nit)
Revision: `e78c293fcdc6ccacdf37190bd9ed297891437ab5...40cc939247af2cbacb61ee9e49cf48cabbe646e3`
Not checked: a complete login against a real PostgreSQL server, including the `sslmode=allow` and SQLSTATE 28000 retries and a real GSS handshake. No server was available, so these were checked against a fake local server or by reading, and the driver's database tests could not run.
Held until the code is settled: 2 findings (in the ledger)

## Main problems

1. No single place decides how much of `connectTimeout` a connect gets (major). The limit, the start of the clock, the subtraction, and the moment of use are decided separately. A connect can therefore get 1 ms, an overflowed value, or a value from before the wait. F25 carries the fix; if that is too much for this change, take 40cc9392 out. Findings F3, F4, F5, F9, F13, F25.

## Findings

`ConnectionFactoryImpl.java` below is `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java`.

- **F1 major** `ConnectionFactoryImpl.java:370`: With `sslmode=prefer`, any socket timeout triggers the plaintext retry. A slow login over an established TLS connection makes the driver resend the login, password included, without encryption.
- **F2 major** `ConnectionFactoryImpl.java:370`: With default settings, a server that accepts the connection and never answers now blocks `getConnection` forever instead of failing after 5 seconds.
- **F3 major** `ConnectionFactoryImpl.java:296`: `connectTimeout` is now one budget for the whole host list, so once the first host has used it up, every later host gets 1 ms to connect.
- **F4 major** `ConnectionFactoryImpl.java:371`: A retry gets 1 ms to connect once `connectTimeout` is used up, so the new non-SSL fallback fails whenever `connectTimeout` is not longer than `sslResponseTimeout`.
- **F5 major** `ConnectionFactoryImpl.java:181`: The commit message says the remaining timeout is computed "for every attempt", but the reconnects after a refused SSL or GSS request still use the value from the start of `tryConnect`.
- **F6 major** `ConnectionFactoryImpl.java:370`: No test covers the plaintext fallback after an SSL response timeout, the behavior the first commit adds.
- **F7 major** `ConnectionFactoryImpl.java:350`: No test checks the remaining `connectTimeout` of the `sslmode=allow` retry, or of a fallback that starts with part of the budget left.
- **F25 major** `ConnectionFactoryImpl.java:168`: How much time `connectTimeout` allows is decided in eight places, and seven of them get it wrong for some input.
- **F9 minor** `ConnectionFactoryImpl.java:296`: `connectTimeout=2147484`, the documented maximum, overflows to a negative value, which now becomes a 1 ms connect timeout.
- **F10 minor** `ConnectionFactoryImpl.java:134`: The Javadoc of `tryConnectWithoutSsl` promises a plaintext fallback for any SSL failure, but a TLS handshake timeout gets none. It also no longer mentions the server that accepts only non-SSL connections.
- **F11 minor** `ConnectionFactoryImpl.java:164`: `@param startNanos` says "when the connection attempt began" but not which attempt: this retry, the first attempt to the host, or the whole `openConnectionImpl` call.
- **F12 minor** `ConnectionFactoryImpl.java:146`: The "Downgraded to non-encrypted connection" record does not say why the driver dropped SSL.
- **F13 minor** `ConnectionFactoryImpl.java:171`: Nothing reports that an attempt ran with a 1 ms timeout because `connectTimeout` was already used up.
- **F14 minor** `docs/content/documentation/use.md:257`: The `connectTimeout` entry does not say that connection attempts now share the value.
- **F15 minor** `docs/content/documentation/use.md:160`: No page says that a timeout with `sslmode=prefer` now makes the driver reconnect without SSL.
- **F16 minor** `ConnectionFactoryImpl.java:168`: No test covers `connectTimeout=0`, which must stay unlimited on the first attempt and on a retry.
- **F17 minor** `ConnectionFactoryImpl.java:149`: No test asserts that both failures reach the caller when the SSL attempt times out and the plaintext attempt fails too.
- **F18 minor, pre-existing** `ConnectionFactoryImpl.java:345`: The `ALLOW` branch still holds its own copy of the retry logic that this change extracts for `PREFER`.
- **F19 minor** `ConnectionFactoryImpl.java:175`: `Math.min(remaining, Integer.MAX_VALUE)` can never change the value.
- **F20 minor, medium confidence, question** `ConnectionFactoryImpl.java:370`: On the Windows runners that motivated the fallback, does the server answer the non-SSL attempt?
- **F22 nit** `ConnectionFactoryImpl.java:138`: The Javadoc of `tryConnectWithoutSsl` does not say that a failed fallback throws `originalException`, with its own failure only as a suppressed exception.
- **F23 nit** `ConnectionFactoryImpl.java:160`: The Javadoc sentence "Uses `System#nanoTime()` for monotonic elapsed-time measurement" describes the body, and `@param startNanos` already names the clock.

## Older than this change

- **F8 major, pre-existing** `ConnectionFactoryImpl.java:572`: `gssEncMode=prefer` does not fall back when the server ignores the GSS encryption request, although the documentation says it does. Follow-up issue: not filed.

This review ran on a local clone, so there is no tracker here to file F8 in.

## Needed to complete the review

- Does a complete login succeed after the new fallback, and does the `sslmode=allow` retry work, against a real PostgreSQL server? Both were checked only with a fake server or by reading, and a defect there would add a finding.

The evidence, reproducers, proposed solutions, and acceptance checks are in the ledger. The checkout is unchanged, and the review's worktrees are removed.

Files, in `/var/tmp/eval-247/tmp/tmp.DZNtwpokfJ/cache/adversarial-code-review/local-repo-40cc9392/round-1-40cc9392/`:
- `review.json`
- `ledger.md`
