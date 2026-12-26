I rewrote the tests from the last commit in `service/internal/kubernetes/route_test.go`. Production code is unchanged and nothing is committed. `go vet` and the package tests pass, and the `Route` tests also pass three times in shuffled order.

---

**What changed in the tests, and why**

- **Comments:** I removed the long comments above the new tests. They mostly repeated the test names or described how the code used to behave.
- **Assertions:** the new tests now use `assert` for the checks, so one run reports every mismatch. `require` is kept for setup and for a nil error that the next line would dereference.
- **Delete refusals:** the two single-refusal tests differed only in the resource, so they are now one table, `Test_DeleteRoute_DualMode_OneDeleteRefused_ReturnsForbidden`.
- **Error text reported once:** this is now a table covering both a failed HTTPRoute create and a failed ingress create. The commit had kept only the ingress side of the removed `dualModeRouteError` cases.
- **Which reason wins when both creates fail:** `BothCreatesFailed` now also asserts `Forbidden`, the HTTPRoute's reason. A removed test checked this precedence and nothing replaced it. It pins current behavior, and the failure message says so.
- **Helpers:** `newGatewayAPIOnlyKubeClient` built the same client as the new `newRouteKubeClient`, so it now calls it.

**Mutation checks**

I broke `route.go` by hand in a scratch copy, one change at a time. The tests caught 11 of 13 changes, including `%w` to `%v` in both single-mode create branches. The two that survived are gaps in coverage:

**Proposed, not done**

1. **Single-mode delete:** changing `%w` to `%v` in `resolveSingleResourceDeleteResult` passes every `Route` test. I suggest an `errors.Is` and reason test for gateway-only and ingress-only delete.
2. **`UpdateOrCreateRoute`:** replacing the HTTPRoute update error with a plain one also passes. The commit message names this method, but the commit adds no test for it. I suggest tests for the get and update errors of both resources.
3. **Commit message:** it says no earlier delete test could tell a wrapped error from a replaced one. That isn't right: the existing `...IngressDeleteError...` and `...HTTPRouteDeleteError...` tests check `IsInternalError`, and they failed on those `%w` to `%v` changes. Please correct that sentence.
4. **Reason depends on order:** if the HTTPRoute create fails with an internal error and the ingress already exists, `IsAlreadyExists` returns false. If callers should see `AlreadyExists` there, that needs a production change.
5. **Repeated client setup:** several older tests still build the client inline and could use `newRouteKubeClient`. I left them alone because the commit didn't touch them.
