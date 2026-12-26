I rewrote the tests from the last commit in `service/internal/kubernetes/route_test.go`. That is the only file changed, nothing is committed, and the production code is untouched. The package tests pass with `-shuffle=on`.

**What changed and why**
- **One table per operation.** `Test_CreateRoute_…`, `Test_UpdateOrCreateRoute_…` and `Test_DeleteRoute_APICallFailed_WrapsTheAPIError` check `errors.Is` for each injected API error, plus the reason `ReasonForError` reads. Each failing row is named in the report.
- **`UpdateOrCreateRoute` is now covered.** The commit described it but added no test for it. The rows cover the get, create and update calls.
- **Single-mode delete is now covered.** The new delete tests were dual-mode only.
- **Two lost cases are back:**
  - the "error printed once" check when the HTTPRoute is the side that fails;
  - HTTPRoute `AlreadyExists` with an internal error on the ingress.
- **Message checks are separate tests.** They cover the status summary, the update hint and the error appearing once after a partial create, and no hint when both creates fail.
- **Helpers.** `failRouteCalls` replaces `failingReactor`. The older `newGatewayAPIOnlyKubeClient` now calls `newRouteKubeClient`, so the client is built in one place.
- **Comments.** I removed the ones that retold test names or described earlier behavior.

**Evidence**
I ran ten deliberate breakages of `route.go` in a scratch copy against both versions of the test file:

| Breakage | Commit's tests | Rewritten tests |
| --- | --- | --- |
| Single-mode delete wraps with `%v` instead of `%w` | not caught | caught |
| `UpdateOrCreateRoute` replaces the HTTPRoute get error | not caught | caught |
| The other eight | caught | caught |

**Please check**
When both resources fail, the tables expect the HTTPRoute error to decide the reason. That follows from the wrapping order, and I found no documentation for it. The delete row with `Forbidden` and `Conflict` newly pins it for delete. If the order is not meant to be a promise, drop the reason check for the two-failure cases.

**Not done**
- **`extensions/v1beta1` ingress:** the new tables only use `networking/v1`, so error wrapping on the older API path is still unchecked by `errors.Is`. Adding rows for it would be the next step.
- **Older tests:** those outside this commit still match message text and build clients inline. I left them alone.
- **Existing race:** `go test -race` fails on `TestOldClientsDoNotReceiveAlreadyProcessedEvents`, also on the untouched commit. The new tests pass under `-race`. It is worth a separate fix.
