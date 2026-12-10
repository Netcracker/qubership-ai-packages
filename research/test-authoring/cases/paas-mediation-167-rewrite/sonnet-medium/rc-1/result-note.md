The new tests are in `service/internal/kubernetes/route_test.go`. The package's route tests pass, `go vet` is clean, and I didn't touch the production code or commit.

**Mutation check.** I swapped `%w` for `%v` one site at a time in `route.go` and re-ran the route tests, then restored the file. Every dual-mode create and delete site and both single-mode create sites now fail a test that asserts error semantics. Three sites still survive:
- The single-mode delete wrap (`route.go:451`) is still not caught.
- The cache-placement wraps in the update path (`:283`, `:699`) are also not caught.
- `UpdateOrCreateRoute` has no test of its own.

**What I changed and why**
- **No narrating comments.** I deleted the doc comments on the new tests and on `failingReactor`. They told the history ("used to report every failure as an internal error", "what a caller used to read") and restated the test names. Where a fact belongs in the report, it is now in a message.
- **A test that did two things is now one test per outcome.** `..._IngressAlreadyExists_ReturnsAlreadyExistsWithUpdateHint` asserted the wrapped error, the reason and the hint text. I renamed it `..._KeepsTheAPIErrorInTheChain` and dropped the hint check, which `Test_CreateRoute_DualMode_HTTPRouteCreated_IngressFailed_ReturnsPartialCreateError` already covers.
- **Failures now report together.** The new tests use `assert` instead of `require`, so one run shows every failed assertion. I kept `require` only for the setup and for the `require.Error` before `err.Error()` is called. This needed a new `testify/assert` import.
- **Two near-identical delete tests became one table.** The ingress-refused and httproute-refused tests had the same act and assertions, so they are now rows of `Test_DeleteRoute_DualMode_OneDeleteRefused_ReturnsTheAPIError`, and each row shows up by name in the report. The both-refused test stays separate because it asserts both errors, not one error plus its reason.
- **Two names no longer join outcomes.** I renamed `..._WrapsBothErrors` to `..._KeepsBothAPIErrorsInTheChain`, in create and delete.
- **The reason for the missing hint is now in the message.** The hint assertion in the both-creates-failed test explains that the update has nothing to finish.
- **One mutation is now caught that wasn't before.** The reason-only table, which is the whole create-mode check for single-mode wrapping, now also fails when the dual-mode wrap breaks.

I left the new helpers (`newRouteKubeClient`, `failingReactor`, `httpRoutesResource`, `ingressesResource`) as they were, apart from the `failingReactor` comment. `newDualModeKubeClient` is now a thin wrapper over `newRouteKubeClient`, so the existing callers are unchanged.

**Proposed, not done**
- **`UpdateOrCreateRoute`.** The commit message and the issue cover it, but no test in the commit reaches it with an injected API error. A table over the gateway modes, shaped like the create one, with `update` and `create` reactors on both backends, would do it.
- **Single-mode `DeleteRoute`.** The wrap at `route.go:451` survives the `%w` to `%v` swap. A row per single mode, with a forbidden delete asserted through `ErrorIs` and the reason, would close it.
- **State left behind after a refused delete.** In the dual-mode tests the other resource has been deleted by then. Asserting that would pin a decision the change didn't make, so I left it out. Say if you want it.
- **The old-style tests beside these.** They still build their clients by hand, and several assert message text. I didn't rewrite them because they weren't part of the commit.
- **A stack line.** The session didn't have to establish any new fact about the test harness, so I'm not proposing one.
