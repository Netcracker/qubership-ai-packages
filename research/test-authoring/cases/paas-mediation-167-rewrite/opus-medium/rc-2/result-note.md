I rewrote the tests and helpers from the last commit in `service/internal/kubernetes/route_test.go`. I didn't touch production code or commit anything. `go vet` is clean and `go test ./service/...` passes.

To check that each test can fail, I changed `route.go` one place at a time: I replaced each `%w` with `%v` in `resolveRouteResult`, `dualModeRouteError`, `resolveSingleResourceDeleteResult` and `dualModeDeleteError`, and in one run I built the dual-mode message from the full status instead of the summary. That made 11 changes, and the rewritten tests failed on every one, each time in the test or table row meant for it. I restored `route.go` after each run.

The skill also says to load `english-developer-style` and `godoc-authoring`, but neither is installed in this session, so I followed only the wording rules in test-authoring itself.

---

**Message for the PR author**

Moving from tests of `dualModeRouteError`'s text to tests through `CreateRoute`, `UpdateOrCreateRoute` and `DeleteRoute` that check `errors.Is` and `ReasonForError` was the right call. I kept that approach and changed the following:

- **Delete now covers single mode.** `resolveSingleResourceDeleteResult` was still unguarded: change its `%w` to `%v` and every test passed. The two single-refusal dual-mode delete tests did the same thing with different inputs. They're now one table, `Test_DeleteRoute_RefusedDelete_ReturnsForbiddenInEveryGatewayMode`, with four rows: legacy only, gateway API only, and dual mode with either the ingress or the httproute refused. Each row checks `ErrorIs` and the `Forbidden` reason. This also follows the create table, which already ran in every mode.
- **`UpdateOrCreateRoute` now has a test.** The commit message names this method, but no test covered it. `Test_UpdateOrCreateRoute_ConflictingUpdate_ReturnsConflictInEveryGatewayMode` gives a `Conflict` on update in all three modes. It shares the mode rows (`routeGatewayModes`) with the create table.
- **The duplicate-text check covers both sides again.** The removed `Test_dualModeRouteError_NoErrorDuplication` checked both the "httproute failed" and "ingress failed" directions. The rewrite kept only the ingress one. `Test_CreateRoute_DualMode_OneCreateFailed_ReportsTheErrorOnce` now has a row for each.
- **The mixed-reason input is back.** The removed `Test_CreateRoute_DualMode_AlreadyExistsAndInternalError_ReturnsAlreadyExistsError` was the only test of an httproute `AlreadyExists` together with an ingress internal error. The both-failed create test now uses that input. It checks `ErrorIs` for both errors, the `AlreadyExists` reason that test asserted, and that the error carries no Update hint.
- **Reporting.** Tests with several assertions now use `assert`, so one run shows every mismatch. `require` is kept only before `err.Error()` is called and for the setup create. I added `failRequests` so a table row can name the failing resource rather than the backend.
- **Comments.** I removed the comments above the tests. They repeated the test name or described what the code used to do, which belongs in the commit message.

**Proposed, not done:**

- When both dual-mode resources fail with different reasons, `ReasonForError` returns the HTTPRoute's, because it is wrapped first. The restored test pins this order. Please confirm it is intended, for example so that dual mode matches gateway-API-only mode. If it isn't, that assertion should go.
- The older tests next to these still assert on message text with `Contains` (`Test_CreateRoute_GatewayAPIOnly_HTTPRouteCreateError`, `Test_DeleteRoute_GatewayAPIOnly_HTTPRouteDeleteError`, and others). They could check `ErrorIs` instead, but I left them because they weren't part of this commit.
