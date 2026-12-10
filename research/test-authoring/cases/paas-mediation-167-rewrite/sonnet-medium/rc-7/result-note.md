Production code is unchanged and nothing is committed. The only file touched is `service/internal/kubernetes/route_test.go`. `go vet` and `go test` pass for the package.

**Message for the author**

The direction is right. The tests go through `CreateRoute`, `UpdateOrCreateRoute` and `DeleteRoute` and assert `errors.Is` and the API reason instead of message text. I changed the following.

**Tests**
- **Delete tests merged.** `IngressDeleteRefused_ReturnsForbidden` and `HTTPRouteDeleteRefused_ReturnsForbidden` ran the same act and assertions on different input, so they are now rows of one table, `Test_DeleteRoute_DeleteRefused_ReturnsForbidden`.
- **Single-resource delete covered.** The table also has a legacy-ingress-only row and a gateway-API-only row. Neither single-mode `%w` in `resolveSingleResourceDeleteResult` was covered before.
- **`UpdateOrCreateRoute` tested.** The commit message names it, but no test exercised it. `Test_UpdateOrCreateRoute_UpdateRefused_ReturnsForbidden` runs the same four rows (single legacy, single gateway, dual with each resource failing).
- **Duplication guard both ways.** `ReportsTheIngressErrorOnce` only checked the ingress-fails direction. It is now `OneCreateFailed_ReportsItsErrorOnce`, a table over ingress-fails and httproute-fails. This restores the direction the deleted `Test_dualModeRouteError_NoErrorDuplication` had.
- **Mixed-reason case restored.** The deleted `AlreadyExistsAndInternalError` test showed which reason wins when the two errors differ. `BothCreatesFailed_WrapsBothErrors` now asserts that reason (the HTTPRoute's) and says why in the assertion message.
- **Assertions continue after a failure.** The multi-assertion tests use `assert` instead of `require.New(t)`, so one run reports `ErrorIs`, reason and hint failures together. `require` stays for setup.
- **Comments removed.** They narrated "used to report…" and retold the test names. That history belongs in the commit message.

**Helpers**
- `newGatewayAPIOnlyKubeClient` now delegates to `newRouteKubeClient`. That leaves one builder body in the file, not a second one beside it. `newDualModeKubeClient` already delegated, and its callers are untouched.

**Checks**
I broke the production code one `%w` at a time (changed to `%v`) and ran the suite each time. Each of these now fails the new tests:
- single-mode create, for both resources
- the dual-mode partial-failure branch
- the dual-mode both-failed branch, for either error
- single-mode delete
- dual-mode delete, for each branch

Printing the full status in the dual-mode summary also fails the once-only test. Swapping the `cmp.Or` argument order survives. That is an equivalent change, because only one of the two errors is non-nil on that path.

**Proposed, not done**
- The older neighbouring tests still repeat an inline client builder, inline reactors and `assertions.True(IsInternalError(err))`. They could move to `newRouteKubeClient` and `failingReactor` in a separate cleanup.
- The `try using Update endpoint` hint is still matched as text, as the neighbours do. If the hint is a contract, it would be better as an exported constant or a typed error. I did not touch production code.
