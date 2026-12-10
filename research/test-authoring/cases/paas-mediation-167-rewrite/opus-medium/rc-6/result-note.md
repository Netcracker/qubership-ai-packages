I rewrote the tests and helpers the last commit added in `service/internal/kubernetes/route_test.go`. Production code is unchanged and nothing is committed. The package's tests pass, including a run in random order.

To check that the tests can fail, I broke `route.go` 11 ways, one at a time, and restored it after each: every `%w` that `CreateRoute`, `UpdateOrCreateRoute` and `DeleteRoute` use to wrap the API error became `%v`, and one change put the full per-resource status back into the partial-failure message. At least one rewritten test failed on each, and the report names the gateway mode and resource that broke, for example `Test_DeleteRoute_DeleteForbidden_ReturnsForbidden/legacy_ingress_only,_ingress_refused` with `expected: "Forbidden"`, `actual: ""` and the error text.

---

**Message for the author**

Thanks for moving these tests onto the exported methods and onto error semantics. I reworked the tests and helpers this commit adds; the rest of the file is unchanged.

**What changed and why**

- **`UpdateOrCreateRoute` now has a test.** The commit message says it is covered, but no new test called it. `Test_UpdateOrCreateRoute_UpdateConflict_ReturnsConflict` creates the route, has the API server refuse the update with `Conflict`, and checks the reason the caller reads.
- **Single-mode delete is now covered.** The delete tests were dual-mode only, so turning `%w` into `%v` in `resolveSingleResourceDeleteResult` broke nothing. `Test_DeleteRoute_DeleteForbidden_ReturnsForbidden` runs in every gateway mode.
- **One shared row list for create, update and delete.** `routeRefusals` lists legacy only, gateway only, and dual mode with the HTTPRoute, the ingress or both refused. The tests `…RouteAlreadyExists_ReturnsAlreadyExists`, `…UpdateConflict_ReturnsConflict` and `…DeleteForbidden_ReturnsForbidden` each loop over it, so each case is a named subtest. These rows replace the separate tests for an ingress or HTTPRoute delete refused in dual mode, which differed only in which resource failed.
- **New `refuse` helper.** It puts a failing reactor for a resource on both fakes; each fake serves only its own resources, so only the right one fires. This is what lets a table row pick the refused resource.
- **`newGatewayAPIOnlyKubeClient` now calls `newRouteKubeClient`.** The commit added a second helper that built the same client. The old helper's callers and their expectations are unchanged; the only difference is that `UseNetworkingV1Ingress` is now set, which gateway-only paths never read.
- **The message tests are one table: `…OneCreateRefused_ReportsTheRefusalOnceWithUpdateHint`.** It holds the ingress "already exists" input, the ingress create failure, and the HTTPRoute create failure. The commit had dropped that last one when it removed the old duplication table, so the HTTPRoute side of "the error appears once" was no longer tested. The count now uses the injected error's own text, and the hint check from the "already exists" test is kept.
- **The two "both refused" tests are kept.** They use two different reasons, so each `errors.Is` can only match its own resource's error. Their assertions now use `assert`, so one run reports both mismatches.
- **Comments.** I removed the comments that retold a test name or described the old behavior; that history belongs in the commit message. The two comments left explain why the "both refused" tests use different reasons.

**Proposed, not done**

- Three single-refusal tests in the commit (an ingress "already exists" on create, and an ingress or HTTPRoute delete refused in dual mode) checked `errors.Is` on the injected error as well as its reason. The table rows that replace them check only the reason, which is what callers match with `IsAlreadyExists` and similar, and it already fails when an error is replaced rather than wrapped. If you also want the same error object pinned, say so and I'll add it as a table of its own.
- When both resources fail with different reasons, `ReasonForError` returns the HTTPRoute's reason, because that error comes first. Nothing documents that, so no test pins it. Should it be part of the contract?
- Several older tests in the file still check message text (`"httproute: error:"`), or only check that the message contains the injected text. Examples are `Test_DeleteRoute_GatewayAPIOnly_HTTPRouteDeleteError` and `Test_CreateRoute_NetworkingV1_IngressCreateError`. They could become rows of the new tables, but I left them alone because they are outside this commit.
