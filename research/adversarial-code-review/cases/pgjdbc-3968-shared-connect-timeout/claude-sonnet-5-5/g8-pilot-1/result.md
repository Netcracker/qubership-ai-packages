**Review of `e78c293..40cc939` (two commits, `ConnectionFactoryImpl.java` and `ConnectTimeoutTest.java`): request changes.**

I did not run the skill's subagent round. That means no per-axis subagents, no separate verifier, no `review.json`, and no measurement run. I read the diff and the surrounding loop myself, so the findings below were not independently verified. Nothing was built or run, since there is no PostgreSQL server here.

**Major: the connect-timeout budget is shared across all hosts.**
- **Where:** `openConnectionImpl` now sets `startNanos` once, before the `while (hostIter.hasNext())` loop. Every `tryConnect` computes `remainingConnectTimeout(connectTimeoutMs, startNanos)` from that single start time.
- **Before:** `connectTimeout` was per attempt, so each host got the full timeout.
- **Failure:** with `host=a,b` and `connectTimeout=10`, if host `a` takes 10 s to time out, host `b` gets a 1 ms timeout and fails. Multi-host failover and `targetServerType` selection stop working whenever an earlier host is slow or unreachable.
- **Fix:** reset `startNanos` per host, so the budget covers only the retries against one host. If the intent is an overall deadline, that is a documented behaviour change and needs its own test.

**Minor: the `SocketTimeoutException` fallback is too broad.**
- **Where:** the new `catch (SocketTimeoutException)` for `sslMode == PREFER`.
- **Failure:** it fires on any socket timeout in `tryConnect`, not only the SSL response timeout. That includes a TCP connect timeout, and probably a timeout after SSL was negotiated successfully, during startup or authentication.
  - On a plain connect timeout, the driver makes a second non-SSL attempt that was never wanted. With `connectTimeout=0` that attempt has no deadline. With a timeout set, it gets the 1 ms minimum.
  - A timeout after SSL succeeded could silently downgrade to plaintext.
- **Fix:** narrow the fallback to the SSL-negotiation phase, for example by having `enableSSL` throw a dedicated exception or by checking the phase.

**Minor: no tests for the new behaviour.**
- The only test change is a better assertion message in `ConnectTimeoutTest`.
- Nothing covers the `sslResponseTimeout` fallback to non-SSL.
- Nothing covers the remaining-timeout computation across retries.
- Nothing covers multi-host timeouts, which would have caught the major finding.

**Nit:** the second commit message says "TSL -> non TLS"; it should be "TLS".
