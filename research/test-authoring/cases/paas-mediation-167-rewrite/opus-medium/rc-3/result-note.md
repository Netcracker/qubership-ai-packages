I rewrote the commit's tests in `service/internal/kubernetes/route_test.go`; nothing is committed and `route.go` is unchanged. The full package passes, including a `-shuffle=on` run. I also ran a mutation check: each of the 10 `%w` in `route.go` changed to `%v` one at a time. Every one of those changes now fails at least one test. On the commit as it was, the change at `route.go:451` failed nothing.

**Message for the author of the pull request**

Moving the error tests onto `CreateRoute`/`UpdateOrCreateRoute`/`DeleteRoute` and asserting `errors.Is` and the reason is the right direction. I changed these things in the tests:

1. **Single-mode delete was unguarded.** In a legacy-only or gateway-only setup, changing `%w` to `%v` in `resolveSingleResourceDeleteResult` (`route.go:451`) failed no test. I added `Test_DeleteRoute_RefusedDelete_ReturnsForbiddenInEveryGatewayMode`, a table over the three gateway modes like the one you wrote for create.
2. **`UpdateOrCreateRoute` had no test of its own**, although the commit message names it. Its errors were only covered through `resolveRouteResult`, which it shares with create. I added `Test_UpdateOrCreateRoute_ConflictingUpdate_ReturnsConflictInEveryGatewayMode`, so a refactoring that separates the two methods stays covered.
3. **I restored inputs the old tests had that the rewrite dropped:**
   - **HTTPRoute fails, ingress is created.** The removed `dualModeRouteError_NoErrorDuplication` table had this row. It is now the second subtest of `Test_CreateRoute_DualMode_OneCreateFailed_ReportsItsErrorOnce`, and `Test_CreateRoute_DualMode_HTTPRouteAlreadyExists_ReturnsAlreadyExistsWithUpdateHint` covers the same direction with an AlreadyExists error, mirroring your ingress test.
   - **HTTPRoute AlreadyExists plus ingress InternalError.** This is now the input of `…_BothCreatesFailed_WrapsBothErrorsWithoutUpdateHint`. That test asserts both errors are in the chain, the reason is AlreadyExists (as the old test had it), and there is no hint. Your Forbidden/AlreadyExists pair was a second value from the same class.
   - **No "try using Update endpoint" hint when the route already exists.** The old `BothAlreadyExists` test asserted this; it is now asserted in the create table.
   - **The `httproute: created, ingress: error` summary** that the old partial-create test checked is asserted again.
4. **Report and assertion form:**
   - Several assertions on one result now use `assert`, after a single `require.Error` that guards `err.Error()`, so one run reports every mismatch.
   - I removed the comments that repeated the test name or described what the code used to do. The one I kept says why the "error appears once" test exists.
5. **Helpers:**
   - The three gateway-mode rows are now one `routeGatewayModes` table shared by create, update and delete.
   - `newGatewayAPIOnlyKubeClient` built what your `newRouteKubeClient` builds, so it now delegates to it. Its callers are unchanged.

Proposed, not done:
- **The commit message needs fixing.** It says "the delete path had no test that could tell a wrapped error from a replaced one". The dual-mode one-sided branches (`route.go:465`, `:467`) were already caught by the existing `IsInternalError` tests. The uncaught branch was single-mode, and it isn't mentioned. It also doesn't mention the update test.
- **Weak neighbor tests.** The older dual-mode error tests inject `InternalError` and assert `IsInternalError`. That can't tell a wrapped error from one replaced by a new `InternalError`, which is the defect #125 fixed. Switching them to a non-internal reason plus `ErrorIs` would make them able to fail on that.
- **Repeated client setup.** Several of those neighbors still build the client inline: `…_BothFailed_ReturnsFullStatusError`, `…_HTTPRouteFailed_IngressCreated_…`, and the `GatewayAPIOnly_*Error` tests. They could use `newRouteKubeClient` and `failingReactor`.
- **An open question.** When both dual-mode operations fail with different reasons, the HTTPRoute's reason wins. Nothing specifies that; the test pins it as #125's tests had it, and its assertion message says so. Please decide whether that is the contract.
