I rewrote the tests in `route_test.go`. `route.go` is unchanged and nothing is committed. The full test suite passes.

Message for the author:

---

Your tests already go through the exported methods and check what kind of error comes back, and I kept that. I put 16 deliberate breakages into a scratch copy of `route.go`. Your version missed four of them; the rewritten tests catch all 16.

**Gaps closed**
- **`DeleteRoute` in a single mode:** replacing `%w` with `%v` in `resolveSingleResourceDeleteResult` went unnoticed. `Test_DeleteRoute_DeleteForbidden_ReturnsForbidden` now covers both single modes and dual mode.
- **HTTPRoute already gone, ingress delete forbidden:** nothing failed if the caller got `NotFound` instead of `Forbidden`. This is now a row in the same table.
- **`UpdateOrCreateRoute`:** the commit message names it, but the commit added no test for it. An unwrapped HTTPRoute update error went unnoticed. `Test_UpdateOrCreateRoute_UpdateConflict_ReturnsConflict` covers both single modes and either resource failing in dual mode.
- **HTTPRoute error text printed twice:** the old `NoErrorDuplication` table covered this, but its replacement checked only the ingress. Both are checked now.

**Tests restructured**
- **Existing route:** the test now creates the route twice, and the fake API server itself returns `AlreadyExists`. No error is injected.
- **One create failed in dual mode:** the "already exists with hint" and "reported once" tests are now one table. Every row checks the wrapped error, its reason, the update hint and that the text appears once.
- **Deletes with one refusal:** the two separate tests are now rows of the delete table.
- **Assertions:** the rewritten tests use `assert` where checks are independent, so one run shows every mismatch.
- **Comments:** I removed those that repeated the test name or told the history of the change.

**Helpers**
- `newGatewayAPIOnlyKubeClient` now calls your `newRouteKubeClient` instead of building the same client again.
- `failingReactor(nil)` lets the fake client handle the call, so a table row can fail just one resource.

**Question for you**
- When both creates fail for different reasons, which reason should the caller see? Today it is the HTTPRoute's, because that error is wrapped first. A test you removed checked this (`AlreadyExists` on the HTTPRoute, an internal error on the ingress). I found no documented rule, so I left it unchecked. If it is intended, add one assertion to `Test_CreateRoute_DualMode_BothCreatesFailed_WrapsBothErrors`.

**Proposed, not done**
- Several older tests in the file still build the same client inline and could use `newRouteKubeClient` and `failingReactor`.
- The older `…DeleteError`, `…UpdateError` and `…GetError` tests for single modes check only message text. The new tables cover update and delete refusals by reason. Failures of the initial `Get` in `UpdateOrCreateRoute` are still checked only by text.
