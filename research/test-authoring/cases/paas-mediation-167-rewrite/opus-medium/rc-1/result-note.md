I rewrote the tests that commit added in `service/internal/kubernetes/route_test.go`; nothing is committed and `route.go` is untouched. The full `go test ./...` passes, with tests run in random order (`-shuffle=on`). To show the new tests can fail, I broke the wrapping one way at a time in a scratch copy of the module, for example changing `%w` to `%v` at each wrapping site. Every one of the 12 broken versions failed, and each was caught by the subtest for its own branch.

Here is the message for the author:

---

**What I changed in the tests, and why**

- **`UpdateOrCreateRoute` is now tested.** The commit message names it, but no test went through it. A shared table, `singleResourceFailures`, lists four rows: legacy ingress only, gateway API only, dual mode with the HTTPRoute failing, and dual mode with the ingress failing. `CreateRoute`, `UpdateOrCreateRoute` and `DeleteRoute` each run over those rows, and each subtest checks `assert.ErrorIs` against the exact error the fake API server returned. Each operation also has a test where both resources fail, which checks that both errors are in the chain.
- **Each dual-mode case fails one resource at a time.** The old AlreadyExists table made both resources fail in dual mode and checked only `ReasonForError`. That test would still pass if the error for one resource were wrapped and the other replaced. Now the dual-mode partial-failure branch is caught for each resource separately. `ErrorIs` on the exact error is a stronger check than the reason, because `ReasonForError` uses `errors.As`.
- **The separate delete tests became rows.** The two "delete refused" tests ran the same assertions as each other with different inputs, so they are now rows of the delete table.
- **Restored the HTTPRoute case of the "error text appears once" check.** The old `dualModeRouteError` table had an "HTTPRoute failed, Ingress succeeded" row, and the rewrite dropped it. The test is now a two-row table, one row per failing resource.
- **Removed `…IngressAlreadyExists_ReturnsAlreadyExistsWithUpdateHint`.** The "dual mode, ingress fails" row now covers its chain check. The hint is already asserted by `Test_CreateRoute_DualMode_HTTPRouteCreated_IngressFailed_ReturnsPartialCreateError`, and the reason does not change it. For the same reason I dropped the "no hint" check from the both-failed create test, since `…BothFailed_ReturnsFullStatusError` covers it.
- **Checks after the call no longer stop at the first failure.** They use `assert` instead of `require`, so a test with two `ErrorIs` checks reports both failures in one run. `require` is kept only for setup steps the rest of the test depends on.
- **Removed the comments above the tests.** They restated the test names or described what the code used to do; that history belongs in the commit message.
- **Added one helper, `failRouteResource`.** It adds the failing reactor to both fake clientsets, so a table row only names the resource that fails. Each clientset only serves its own resource type, so the extra reactor never fires.

**Proposed but not done**

- The commit message no longer matches the tests. It describes the `ReasonForError` check, the AlreadyExists table over three modes, and "three" delete tests, and it should be reworded.
- Neighboring tests that this commit did not touch still check message text and `IsInternalError`. Examples are `…DualMode_BothFailed_ReturnsFullStatusError`, the `…FullStatusError` delete and update tests, and the single-mode `…CreateError` and `…DeleteError` tests. They could move to `ErrorIs`, but I left them alone.
- For `UpdateOrCreateRoute`, only a failing update is tested. A failing `Get` and a failing create after `NotFound` go through the same code that resolves the result, but they have no case of their own.
