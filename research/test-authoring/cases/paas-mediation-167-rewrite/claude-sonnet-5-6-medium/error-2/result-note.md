I rewrote the tests from your last commit in `service/internal/kubernetes/route_test.go`. Production code is unchanged and nothing is committed. `go vet` passes, and the package tests pass with `-shuffle=on`.

**What changed, and why**

- **Restored inputs the commit had dropped:**
  - HTTPRoute "already exists" combined with an internal ingress error.
  - The check that an HTTPRoute error appears only once in the message; only the ingress side was left.
  - For two "already exists" errors, the checks that both resources are reported and that no update hint appears.
- **Create, one resource failed:** the update-hint test and the report-once test are now one table. Each row checks the wrapped error, the reason, the status summary, a single copy of the error text and the hint.
- **Create, both failed:** this is now a table that also checks which reason a caller sees. The HTTPRoute's reason wins.
- **Create, one gateway system:** the dual-mode row moved to the both-failed table, which checks more. The two remaining rows now also check `errors.Is`.
- **Delete:** the two single-refusal tests are now one table.
- **Helpers:** `newGatewayAPIOnlyKubeClient` now calls `newRouteKubeClient` instead of building the same client itself. `failingReactor(nil)` now lets the fake handle the call, so table rows can fail either side.
- **Comments:** I removed the ones that repeated test names or described old behavior.

To check that the tests can fail, I broke the code in a scratch copy, one change at a time: `%w` to `%v` at each wrapping point for create and dual-mode delete, and the full status in place of the summary. The tests caught all eight changes.

**Proposed, not done**

1. **`UpdateOrCreateRoute` is still mostly unprotected**, although the commit message names it. I replaced each error returned by the update path with a text-only copy. For five of the six API calls (get and update, across HTTPRoute and both ingress versions), every test still passed. Only the `networking/v1` ingress update is covered. I suggest a table that injects an error into each call and checks `errors.Is`.
2. **Delete with a single gateway system is also unprotected.** Changing `%w` to `%v` in `resolveSingleResourceDeleteResult` fails no test. One table for gateway-only and ingress-only would cover it.
3. **The commit message needs a small update.** Its "table over the three gateway system types" now has two rows, with dual mode covered in the both-failed table. Until item 1 is done, it also overstates what is covered for `UpdateOrCreateRoute`.
4. **Some older tests still build the client inline** and could use `newRouteKubeClient`, for example `Test_CreateRoute_DualMode_BothFailed_ReturnsFullStatusError`. I left them alone because your commit didn't touch them.
