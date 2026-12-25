I rewrote the route error tests in `service/internal/kubernetes/route_test.go`. Production code is untouched and nothing is committed. The full suite passes with `-shuffle=on`. I also made 14 one-line breakages of `route.go` (such as `%w` to `%v`, no hint, swapped errors), and the rewritten tests catch every one.

Message for the author:

> **What the tests now cover that they didn't**
> - **Single-mode `DeleteRoute`:** changing `%w` to `%v` in `resolveSingleResourceDeleteResult` passed all the route tests in your commit. The two "delete refused" tests are now one table, with rows for ingress only, gateway API only, and either resource failing in dual mode.
> - **`UpdateOrCreateRoute`:** the commit message says it is covered, but the commit added no test for it. A new table over the same four rows checks that a `Conflict` on update reaches the caller. It shares its error code with `CreateRoute`, so this protects the path rather than closing a hole in the wrapping checks.
> - **HTTPRoute failing on create:** the "already exists, with update hint" and "error reported once" tests only had the ingress failing. Each now has an HTTPRoute row too. The `dualModeRouteError` table you removed had that case for duplication.
> - **Both creates failing:** the test now also checks that the caller reads the HTTPRoute's reason. A test you removed asserted this, and without it, swapping the two errors went unnoticed.
>
> **What changed in form**
> - The "existing route" test now creates the route twice and lets the fake API return `AlreadyExists`, instead of injecting that error.
> - Checks on the returned error use `assert` instead of `require`, so one run shows every mismatch. `require` stays for setup and nil errors.
> - I removed the comments above the tests. They repeated the names or described the old behaviour, which belongs in the commit message.
> - `failRequests` replaces `failingReactor`, so a table row only names the resource that fails. `newGatewayAPIOnlyKubeClient` now calls your `newRouteKubeClient` instead of repeating its body.
>
> **Proposed, not done**
> - Older tests in this file still write the failing reactor and client setup inline. They could use the two helpers, but your commit didn't touch them, so I'd do that separately.
> - Several older tests, such as `Test_CreateRoute_DualMode_BothFailed_ReturnsFullStatusError`, check status text like `httproute: error:`. If callers don't rely on that wording, those checks could go.
> - When both deletes fail for different reasons, the caller currently gets the HTTPRoute's reason. The test checks that both errors are wrapped, but not which reason wins. Is that order intended? If so, it deserves an assertion.
> - The commit message needs an update: it says the delete path has three tests, one per branch of `dualModeDeleteError`. It now has one four-row table plus the test where both deletes fail.
