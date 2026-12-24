I rewrote the tests your commit added, only in `service/internal/kubernetes/route_test.go`. `route.go` is unchanged and nothing is committed. `go test ./...` passes.

## Message for the author

Going through the exported methods and asserting `errors.Is` and the reason was the right move, and I kept it. To check the tests, I broke `route.go` in 14 ways: swapping `%w` for `%v` at each wrap, replacing the update errors, printing the error twice, and dropping the hint. The rewritten tests catch all 14. With the commit's version, the package's route tests missed two:
- **Single-mode delete:** the error was no longer wrapped in `resolveSingleResourceDeleteResult`.
- **HTTPRoute update:** the error was replaced in `upsertHTTPRoute`.

**What changed**
- **`UpdateOrCreateRoute`:** the commit message names it, but no added test called it. A new table refuses the update with `Conflict`, for each resource in dual mode and for each single mode.
- **`DeleteRoute`:** the two "delete refused" tests differed only in the resource, so they are now one table, with rows added for the two single modes. The test where both deletes fail stays separate.
- **`CreateRoute`, one resource fails:** the "already exists with hint" and "error reported once" tests are now one table. Every row checks the wrapped error, its reason, that its text appears once, and the hint. I restored the case where the HTTPRoute fails, which the commit had dropped from the duplication check.
- **`CreateRoute`, both fail:** I restored the dropped input where the HTTPRoute already exists and the ingress hits an internal error. Both rows now also check the reason.
- **`CreateRoute`, existing route:** the test now creates the route twice, so `AlreadyExists` comes from the fake API server's own state instead of an injected error.
- **Failure reports:** checks on the result use `assert`, so one run shows every mismatch. `require` remains for setup and for checks that must hold before the next line.
- **Comments:** I removed those that repeated the test name or described the old behaviour.
- **Helpers:** `newGatewayAPIOnlyKubeClient` now calls your `newRouteKubeClient` instead of repeating the builder.

**Please confirm**
- When both creates fail, `ReasonForError` returns the HTTPRoute's reason, because that error is wrapped first. The deleted test relied on this, but I found no documentation of it. If callers shouldn't depend on it, drop `wantReason` from the both-creates-failed table. I left the order unchecked for deletes.

**Proposed, not done**
- Older tests in this file still copy the client builder and write their failing reactors inline. They could use `newRouteKubeClient` and `failingReactor`.
- Some older error tests check only message text, such as `Test_DeleteRoute_GatewayAPIOnly_HTTPRouteDeleteError`. The new tables now cover several of these, so they could be trimmed.
- In `UpdateOrCreateRoute`, no test checks that the API error stays wrapped when the initial read fails, or when the create after "not found" fails.
- The commit message needs updating: it says the delete path has three tests, one per branch, and doesn't mention the update or single-mode delete coverage.
