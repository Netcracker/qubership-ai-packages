I changed only `service/internal/kubernetes/route_test.go`. Production code is untouched and nothing is committed. `go test ./service/internal/kubernetes -shuffle=on` passes.

**What I changed**
- **Delete tests:** `IngressDeleteRefused` and `HTTPRouteDeleteRefused` had the same setup, act and assertions and differed only in which backend refused. I merged them into one table, `Test_DeleteRoute_RefusedDelete_ReturnsForbiddenInEveryGatewayMode`.
  - It has four rows: gateway API only, legacy ingress only, dual mode with only the HTTPRoute refused, and dual mode with only the ingress refused. A failure now names the row.
  - The two single-mode rows are new. The commit message says `DeleteRoute` wraps the error, but no test covered the `%w` in `resolveSingleResourceDeleteResult`.
  - `BothDeletesRefused_WrapsBothErrors` stays a separate test, because it asserts something different: both errors are in the chain.
- **Update path:** the commit message names `UpdateOrCreateRoute`, but no test called it for the wrapping. I added `Test_UpdateOrCreateRoute_DualMode_IngressUpdateRefused_ReturnsForbidden`, which asserts `ErrorIs` and the reason.
- **Comments:** I removed the comments above the new tests. They restated the test names or described what the code used to do ("used to report every failure as an internal error", "which is what a caller used to read"). That belongs in the commit message. The helper comments stay.
- **Mutation check:** I temporarily changed `%w` to `%v` in six places in `route.go`, each time restoring the file with `git checkout`. The six places were:
  - both single-mode branches of `resolveRouteResult`
  - `resolveSingleResourceDeleteResult`
  - both single-failure branches of `dualModeDeleteError`
  - the partial-failure branch of `dualModeRouteError`

  Each change turned at least one of the new or rewritten tests red.
  - The create-side table row fails for either create branch.
  - The delete table fails for the delete branches.
  - The partial create-failure change also turns four older tests red. Only the update test and the delete table are new here.
  - I did not mutate the both-failed branches, so `BothCreatesFailed_WrapsBothErrors` and `BothDeletesRefused_WrapsBothErrors` have no red run of their own.

**What I left as it was**
- **`..._ReportsTheIngressErrorOnce`:** it counts a substring in the message, which is the one assertion here on message text rather than error semantics. I kept it because duplicated error text is a user-visible defect that the error chain can't show. Say so if you would rather drop it.
- **Hint assertions:** `Contains(..., "try using Update endpoint")` stays as a literal, because the hint is defined behavior.

**Proposed, not done**
- **`newGatewayAPIOnlyKubeClient`:** it builds the same client as `newRouteKubeClient` except for `UseNetworkingV1Ingress`, so it could delegate to it. I didn't touch it because its callers are existing tests. The older tests at about lines 1387 and 1482 also repeat the same setup inline and could use the helper.
- **Single-mode update:** the single-mode branches of `UpdateOrCreateRoute` have no error-reason test. The dual-mode test goes through the shared `resolveRouteResult`, but a table like the delete one would cover each mode.
