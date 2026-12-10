Only `service/internal/kubernetes/route_test.go` changed. Production code is untouched and nothing is committed. `go vet` and `go test` on the package pass.

**Message for the PR author**

Your replacement of the `dualModeRouteError` tests is the right direction. Going through `CreateRoute`, `UpdateOrCreateRoute` and `DeleteRoute` and asserting `errors.Is` and the reason is what I kept. I reworked the new tests as follows:

- **`UpdateOrCreateRoute` had no new test.** The commit message says it is covered, but none of the added tests called it. I added two:
  - `Test_UpdateOrCreateRoute_ExistingRoute_UpdateConflict_ReturnsConflictInEveryGatewayMode` is a table over the three gateway system types. It asserts `ErrorIs` and the Conflict reason.
  - `Test_UpdateOrCreateRoute_DualMode_IngressUpdateConflict_ReturnsConflictWithUpdateHint` covers the partial-failure branch.
- **The delete path had a gap.** I mutated production to turn `%w` into `%v` in six places, one at a time. The new tests caught five. The single-mode delete wrapping in `resolveSingleResourceDeleteResult` survived, because the delete tests only ran in dual mode.
- **The delete tests are now one table.** `IngressDeleteRefused` and `HTTPRouteDeleteRefused` were the same act and assertions with a different resource. They are now `Test_DeleteRoute_ResourceDeleteRefused_ReturnsForbidden`, with rows for legacy only, gateway only, dual with ingress refused, and dual with HTTPRoute refused. With that table, the surviving mutant above now fails the legacy-only and gateway-only rows.
- **Assertions continue after a failure.** The new tests used `require.New(t)` for every check, so the first failed assertion hid the rest. They now use `assert` for the checks and `require` only where the next line would dereference `err` or needs setup to have worked. This adds the `testify/assert` import.
- **`IngressAlreadyExists_…WithUpdateHint` now checks state.** It asserts that the HTTPRoute the failed create left behind exists, since the hint tells the caller to finish the job with Update.
- **Comments are removed.** The comments above the new tests restated the test names and narrated what the code used to do. That belongs in the commit message.
- **Kept as they were:** `newRouteKubeClient`, `failingReactor` and the two resource helpers. `newDualModeKubeClient` is now a thin wrapper over `newRouteKubeClient`, so existing callers are unchanged.

**Proposed, not done**
- `newGatewayAPIOnlyKubeClient`, `newDualModeV1beta1KubeClient` and several inline `NewKubernetesClientBuilder()` blocks still build almost the same client as `newRouteKubeClient`. They could take it as a parameter, but that means editing older tests, so I left them.
- `Test_CreateRoute_DualMode_IngressCreateFailed_ReportsTheIngressErrorOnce` counts occurrences in the message text. It guards against a real duplication, but it is a wording check. If the message format is meant to change freely, replace it with an assertion on `ErrorIs`.
- Several older tests still assert message substrings and use `require`-only chains. I did not touch them.
