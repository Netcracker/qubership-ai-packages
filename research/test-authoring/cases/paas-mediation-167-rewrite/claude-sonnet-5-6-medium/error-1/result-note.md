I rewrote the tests from the last commit in `service/internal/kubernetes/route_test.go`. Production code is unchanged and nothing is committed. `go vet` passes, and the package tests pass with `-shuffle=on`.

**What changed, and why**
- **Partial create failure (dual mode):** the "ingress already exists" test and the "reports the ingress error once" test are now one table, `..._OneResourceFailed_ReturnsItsErrorOnceWithUpdateHint`. Every row checks `errors.Is`, the reason, that the API error text appears once, and the update hint.
- **HTTPRoute side:** that table has an "httproute internal error" row. The removed `dualModeRouteError` tests checked for duplicated text on this side too, and the replacements did not.
- **Both creates failed:** this is now a table. It has a restored input the commit dropped: HTTPRoute `AlreadyExists` with an ingress internal error, which should report `AlreadyExists`.
- **Delete refused:** the ingress and HTTPRoute tests are now two rows of one table. The test where both deletes fail stays separate.
- **Names and comments:** I removed the comments that retold the test names or described old behavior. The "existing route" test is renamed to `Test_CreateRoute_RouteAlreadyExists_ReturnsAlreadyExists`.
- **Assertions and helpers:** independent checks now use `assert`, so one run shows every mismatch. `newGatewayAPIOnlyKubeClient` now calls `newRouteKubeClient` instead of building the same client itself.

**One new expectation to check:** the "httproute forbidden, ingress already exists" row now asserts `Forbidden`. That means the HTTPRoute error's reason wins when both fail, which is what the code does today, but I found no document that requires it. Drop that expectation if the order is not meant to be guaranteed.

**Mutation check**

I broke `route.go` by hand in a scratch copy, one change at a time. The package tests caught the broken wrapping in:
- both single-mode create branches;
- the partial and double create failures;
- all three dual-mode delete branches.

They also caught the duplicated error text and a hint added when both creates fail.

**Gaps still open (proposed, not added)**

These changes left every test passing:

| Broken wrapping | Missing test |
| --- | --- |
| `%w` → `%v` in `resolveSingleResourceDeleteResult` | A refused delete with only one gateway type enabled, asserting `errors.Is` and `Forbidden` |
| HTTPRoute `Get` error flattened in `upsertHTTPRoute` | `UpdateOrCreateRoute` with a refused `get`, asserting `errors.Is` |
| HTTPRoute `Update` error flattened in `upsertHTTPRoute` | `UpdateOrCreateRoute` with a conflicting `update`, asserting `errors.Is` and `Conflict` |

The commit message says the new tests go through the exported methods, including `UpdateOrCreateRoute`, but none of the tests it added calls it for an error. Either add the two `UpdateOrCreateRoute` tests or narrow the message. I didn't try the same breakage on the ingress update path.
