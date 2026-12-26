I rewrote the tests from the last commit in `service/internal/kubernetes/route_test.go`. The package passes with `-shuffle=on` and `go vet` is clean. Production code is unchanged and nothing is committed.

**What changed and why**
- **Tables for matching cases:** the three separate dual-mode create tests are now two tables, one for "one create failed" and one for "both failed". The two single-delete refusal tests are one table. Each case is a named subtest.
- **Two inputs restored.** The commit dropped both when it removed the old tests:
  - HTTPRoute `AlreadyExists` with an ingress `InternalError`, which should report `AlreadyExists`.
  - The "error text appears only once" check when the HTTPRoute is the side that fails. The commit only checked the ingress side.
- **Stronger checks:** every "one create failed" case now checks the wrapped error, the reason, a single copy of the error text and the update hint. Result checks use `assert`, so one run reports every mismatch.
- **One new pinned behaviour, please confirm:** when both creates fail, both cases now assert that the HTTPRoute's reason is the one reported. The old tests implied this for `AlreadyExists`; I also assert it for `Forbidden`. If that ordering is incidental, drop `wantReason` from that case.
- **Helpers:** `failRouteCalls` replaces `failingReactor`. `newGatewayAPIOnlyKubeClient` now calls `newRouteKubeClient` instead of repeating the client setup.
- **Comments:** I removed the ones that retold the test name or described how the code used to behave.

**Checking that the tests can fail**

I broke error wrapping and message formatting in a scratch copy of `route.go`, 13 ways in all. The tests caught 10. These three survived:

| Change to `route.go` | Public method affected |
|---|---|
| `%w` → `%v` in `resolveSingleResourceDeleteResult` | `DeleteRoute`, single mode |
| HTTPRoute **get** error loses its chain in `upsertHTTPRoute` | `UpdateOrCreateRoute` |
| HTTPRoute **update** error loses its chain in `upsertHTTPRoute` | `UpdateOrCreateRoute` |

The commit message says the new tests go through `UpdateOrCreateRoute`, but none of them call it. The existing single-mode update and delete tests only compare message text. Please either correct the message or add the tests below.

**Proposed, not done**
- **Close the three gaps:** add `errors.Is` and reason checks for single-mode `DeleteRoute` failures, and for `UpdateOrCreateRoute` when the get or update call fails. I left these out because the task was to rewrite what the commit added or changed.
- **Tidy older tests:** `..._HTTPRouteCreated_IngressFailed_...`, `..._HTTPRouteFailed_IngressCreated_...` and `..._BothFailed_ReturnsFullStatusError` now largely overlap the new tables. They also check some things the tables don't, such as which resources were left behind, so merge those checks before removing any of them.
