I rewrote the tests from the last commit in `service/internal/kubernetes/route_test.go`. Production code is unchanged and nothing is committed. `go vet` passes, and the package tests pass with `-shuffle=on`.

**Gaps closed**

I broke `route.go` on purpose in a scratch copy, one change at a time. Two of these changes passed every test as committed, and both fail now:

| Change to `route.go` | As committed | Now |
| --- | --- | --- |
| Single-mode delete uses `%v` instead of `%w` | passes | fails |
| `upsertHTTPRoute` replaces the update error | passes | fails |

The other nine changes I tried, to wrapping and to the duplicated summary, failed both before and after.

**What changed and why**

- **`UpdateOrCreateRoute`:** the commit message names it, but none of the new tests called it. I added `Test_UpdateOrCreateRoute_UpdateConflict_ReturnsTheAPIError`, covering legacy ingress only, gateway API only, and each resource failing in dual mode.
- **Delete:** the two single-resource "refused" tests are now rows of `Test_DeleteRoute_DeleteRefused_ReturnsTheAPIError`, which adds both single modes. The test where both deletes fail stays separate.
- **Duplicated error text:** the check covered only a failing ingress. It now also covers a failing HTTPRoute, which the removed helper tests did.
- **Dropped assertions restored:**
  - The partial create again asserts the `httproute: created, ingress: error` summary.
  - When both creates fail, the test again asserts which reason a caller sees: the HTTPRoute's, because it comes first in the chain. If that order is not meant to be a promise, drop that assertion.
- **Helpers:** `newGatewayAPIOnlyKubeClient` now calls your `newRouteKubeClient` instead of building the same client itself.
- **Failure reporting:** independent checks use `assert`, so one failure no longer hides the next.
- **Comments:** I removed the comments above the tests. They repeated the test names or described how the code used to behave, which belongs in the commit message.

**Commit message**

"The delete path … has three now, one per branch of `dualModeDeleteError`" no longer matches the tests. I suggest: "The delete tests check the returned API error in each gateway mode, and when both deletes fail."

**Proposed, not done**

- **Lookup errors:** in `UpdateOrCreateRoute`, a failed `Get` before the update is not checked with `errors.Is`. The existing HTTPRoute test for it only matches message text, and I saw no ingress equivalent.
- **`extensions/v1beta1` ingresses:** the new tests only use `networking/v1`. The update path for the older API has its own error returns, which these tests don't reach.
- **Older tests:** several tests outside this commit still match error message text. I left them alone; moving them to `errors.Is` would be a separate change.
