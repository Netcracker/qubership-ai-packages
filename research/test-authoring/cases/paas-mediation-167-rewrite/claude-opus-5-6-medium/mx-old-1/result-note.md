I rewrote the tests and helpers your last commit added in `service/internal/kubernetes/route_test.go`. `route.go` is unchanged and nothing is committed. The package's tests pass in shuffled order and `go vet` is clean.

To check that the tests can fail, I broke `route.go` in 14 ways, such as `%w` → `%v` in each wrapping branch, a duplicated error text, and a missing or extra hint. Your version caught 12 of the 14; the rewritten one catches all 14.

**Message for the PR author**

> **Gaps closed**
> - **`DeleteRoute`, single mode:** changing `%w` to `%v` in `resolveSingleResourceDeleteResult` passed every test. The two dual-mode "refused" tests are now one table that also covers ingress-only and gateway-only modes.
> - **Error text reported once:** this was checked only for a failed ingress; the HTTPRoute case was lost when the old table was removed. Both are now rows of one table.
> - **`UpdateOrCreateRoute`:** the commit message names it, but no new test called it. I added a table asserting that a Conflict on update reaches the caller in each mode.
> - **Partial create:** the `AlreadyExists` plus hint test now also covers a failing HTTPRoute.
>
> **Changes to form**
> - The "existing route" test now creates the route twice, so the fake API server produces `AlreadyExists` itself instead of having it injected.
> - Checks on the returned error use `assert`, so one run shows every mismatch. `require` stays for setup and for the nil check before `err.Error()`.
> - I removed the comments above the tests. They repeated the test names or described the old behaviour, which belongs in the commit message.
> - `failAPICall` replaces `failingReactor`, so a table row only names the resource that fails. `newGatewayAPIOnlyKubeClient` now calls your `newRouteKubeClient` instead of repeating it.
> - `BothCreatesFailed` now has the missing hint in its name, and `BothDeletesRefused` became `BothDeletesFailed`, because one of its errors is a Conflict.
>
> **Proposed, not done**
> - **Decide which reason wins when both resources fail differently.** `ReasonForError` currently returns the HTTPRoute's, so HTTPRoute `InternalError` plus ingress `AlreadyExists` reads as an internal error. The tests only check that both errors are in the chain. If callers should rely on the order, document it and add a test.
> - **Review the hint on a failed update.** `UpdateOrCreateRoute` tells the caller to "try using Update endpoint" even though they just did. An existing test expects this, so I left it.
> - **Clean up the older route error tests.** Several repeat the client setup and check only message text. They could use `newRouteKubeClient` and `failAPICall`; I left them alone because your commit didn't touch them.
> - **Update the commit message.** It says the delete path has three new tests, one per branch of `dualModeDeleteError`. It now has one table over the gateway modes plus the both-failed test, and there is a new update test.
