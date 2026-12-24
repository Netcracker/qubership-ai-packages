I reworked the error tests in `service/internal/kubernetes/route_test.go`. `route.go` is unchanged, nothing is committed, and the full `go test ./...` run passes.

Your approach stays: go through the exported methods and assert error semantics. I checked it by breaking `route.go` in 15 ways in a scratch copy, for example `%w` → `%v`, a dropped hint, or repeated error text. Your version missed three of them, and the new one catches all 15.

**Gaps closed**
- **Delete in single mode:** replacing `%w` with `%v` in `resolveSingleResourceDeleteResult` passed every test. The two dual-mode "delete refused" tests are now one table, `Test_DeleteRoute_OneDeleteRefused_ReturnsForbidden`, with added rows for ingress-only and Gateway-API-only mode.
- **Error text printed once:** only the ingress failure was checked, although the deleted `NoErrorDuplication` test also covered a failing HTTPRoute. `Test_CreateRoute_DualMode_OneCreateFailed_ReportsItsErrorOnce` now covers both.
- **`UpdateOrCreateRoute`:** the commit message names it, but the commit added no test for it, and an HTTPRoute update error could lose its reason unnoticed. I added `Test_UpdateOrCreateRoute_UpdateConflicts_ReturnsConflict`, with one row per single mode.
- **Both creates failing:** the test now also asserts which reason the caller reads. The deleted tests did this; the replacement checked only that both errors were wrapped.

**Clearer tests**
- The "existing route" table now creates the route twice, so the fake API server produces `AlreadyExists` itself instead of returning an injected error.
- Checks on one error use `assert` rather than `require`, so one failure doesn't hide the next.
- I removed the comments above tests that repeated the name or described the old behaviour. The latter belongs in the commit message.
- `newGatewayAPIOnlyKubeClient` now calls your `newRouteKubeClient` instead of repeating the same setup.

**Please confirm:** when both creates fail, `ReasonForError` returns the HTTPRoute's reason because that error is wrapped first. The test now fixes that order. If it isn't meant to be a guarantee, delete that one assertion.

**Proposed, not done**
- Older tests such as `Test_CreateRoute_DualMode_BothFailed_ReturnsFullStatusError` still build the client inline and could use `newRouteKubeClient`.
- Several older single-mode error tests, such as `Test_DeleteRoute_GatewayAPIOnly_HTTPRouteDeleteError`, check only message text. They could assert the error itself or be folded into the new tables.
- There is no test for a dual-mode delete where one resource is already gone and the other delete is refused. The caller should see `Forbidden`, not `NotFound`.
