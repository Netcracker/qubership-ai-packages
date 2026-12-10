Only `service/internal/kubernetes/route_test.go` changed. Production code is untouched and nothing is committed. The build passes, and the package passes under `-shuffle=on`.

**Message for the author**

I rewrote the tests this commit added so that each one fails on a real wrapping bug and reports clearly when it does. The reasoning is in the commit message: assert error semantics through the exported methods. I kept that, and changed the following.

**What I changed and why**
- **Missing coverage.** The commit's tests never touched `UpdateOrCreateRoute`, and the delete tests were dual-mode only. I swapped `%w` for `%v` one site at a time on a scratch copy of the repo. The single-mode `DeleteRoute` wrapping (`resolveSingleResourceDeleteResult`) survived all the commit's tests. I added three tables, each over legacy-only, gateway-only and dual mode:
  - `Test_UpdateOrCreateRoute_RefusedUpdate_ReturnsForbiddenInEveryGatewayMode`
  - `Test_DeleteRoute_RefusedDelete_ReturnsForbiddenInEveryGatewayMode`
  - the existing `Test_CreateRoute_ExistingRoute_ReturnsAlreadyExistsInEveryGatewayMode`, kept with its comment removed
  
  Every `%w`→`%v` mutant I tried is now killed. Two other mutants (using only one of the two errors in the partial-failure branch) wouldn't build in the scratch copy, so I didn't run them.
- **Dropped inputs restored.** The old suite had an "HTTPRoute AlreadyExists, ingress internal error" case and an "HTTPRoute failed" direction of the duplicate-error check. Both were gone. `Test_CreateRoute_DualMode_BothCreatesFailed_WrapsBothErrors` is now a table with your Forbidden+AlreadyExists row and the restored AlreadyExists+Internal row. It asserts both errors via `ErrorIs`, the reason, and no update hint. I also added the `HTTPRouteCreateFailed_ReportsTheHTTPRouteErrorOnce` test, which mirrors your ingress one.
- **Assertions.** The new tests use `assert`, so one run reports every mismatch, with `require` only before the `err.Error()` call. The old ones used `require.New(t)`, which stops at the first failure. Failure messages name the operation and print the error.
- **Comments.** I removed the comments above the tests and helpers. They restated the test names or told the story of the change ("used to report…").
- **Helpers.** I added `newKubeClientWithRoute`, which builds a client and creates the route. It replaces the copied setup in the delete tests. The three gateway modes are now a shared `gatewayModes` table. I kept your `newRouteKubeClient`, `failingReactor` and resource helpers.

**Proposed, not done**
- `Test_DeleteRoute_GatewayAPIOnly_HTTPRouteDeleteError` and its three siblings, plus `newGatewayAPIOnlyKubeClient` and `newDualModeV1beta1KubeClient`, could use `newRouteKubeClient` instead of repeating the client setup. I left them because they were not part of this commit.
- The single-failure delete tests check the reason but not what the other resource is left in. The older internal-error delete tests still check that.
- `mock/clientset.go` was already failing `gofmt` before this change.
