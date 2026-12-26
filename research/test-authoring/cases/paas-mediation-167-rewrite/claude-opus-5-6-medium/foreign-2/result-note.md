I rewrote the tests from the last commit in `service/internal/kubernetes/route_test.go`. The full test suite passes, and the route package also passes in shuffled order. `route.go` is unchanged and nothing is committed.

To check that the tests can fail, I temporarily made 15 one-line breaks in `route.go`. They covered each `%w` → `%v`, the update hint, the status summary and the update error returns. The rewritten tests caught every one, and I restored the file afterwards.

Message for the author:

> **What changed in the tests**
>
> - **`DeleteRoute`:** the two "refused" tests made the same assertions, so they are now rows of `Test_DeleteRoute_DeleteRefused_ReturnsForbidden`. I added rows for legacy ingress only and gateway API only. Nothing checked the wrapping there: the existing single-mode delete tests look only at the message text.
> - **`UpdateOrCreateRoute`:** the commit message says this method is covered, but the commit added no test for it. `Test_UpdateOrCreateRoute_UpdateConflict_ReturnsConflict` now checks that a Conflict reaches the caller in single and dual mode, whichever resource fails in dual mode.
> - **Two dropped cases are back:**
>   - An existing HTTPRoute with an ingress internal error still reports AlreadyExists.
>   - The "error text appears once" test now also covers a failed HTTPRoute, not just a failed ingress.
> - **Assertions:** independent checks now use `assert`, so one run shows every mismatch. `require` stays for setup and for nil guards.
> - **Names and comments:** I removed the comments above the tests, which repeated the names or described the old behaviour. The test for both creates failing now says in its name that there is no update hint.
> - **Helpers:** `failRequests` replaces `failingReactor`, so a table row only names the resource that fails. `newGatewayAPIOnlyKubeClient` now calls `newRouteKubeClient` instead of building the same client again.
>
> **Proposed, not done**
>
> - **Commit message:** it needs an update. It describes one table over three gateway types and three delete tests, which no longer matches.
> - **Missing delete case:** nothing tests a dual-mode delete where one resource is already gone and the other is refused. From the code, the caller should get Forbidden, not NotFound.
> - **Older tests:** several still build the client inline, such as `Test_CreateRoute_DualMode_BothFailed_ReturnsFullStatusError` and the `GatewayAPIOnly_*Error` tests. They could use `newRouteKubeClient` and `failRequests`. I left them because this commit did not touch them.
> - **Question about `route.go`:** when only one resource fails in a dual-mode `UpdateOrCreateRoute`, the error says "try using Update endpoint", although the caller just used it. An existing test expects that text. Is it intended?
