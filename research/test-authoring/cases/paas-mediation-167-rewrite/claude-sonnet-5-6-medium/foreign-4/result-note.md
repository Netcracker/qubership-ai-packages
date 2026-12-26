I rewrote the route tests from the last commit in `route_test.go`. Production code is unchanged and nothing is committed. `go vet` and the package tests pass, and the route tests pass 20 shuffled runs with `-race`.

**What changed and why**

- **`UpdateOrCreateRoute` now has tests.** The commit message names it, but none of the added tests called it. A new table covers refused get, update and create-of-a-missing-route requests, and asserts both `errors.Is` and the reason.
- **Single-mode delete is now covered.** The three added delete tests were all dual mode, so replacing `%w` with `%v` in `resolveSingleResourceDeleteResult` was not what they checked. The two one-refusal tests are now rows of a table that also covers gateway-only and both ingress API versions.
- **`v1beta1` ingress rows** are in the create, update-or-create and delete tables, since it has its own code path.
- **The "error reported once" test covers both sides.** It only failed the ingress, so duplicating the HTTPRoute error in the message would have passed.
- **Assertions after the act use `assert`,** so one run reports every mismatch. `require` stays where continuing makes no sense.
- **Removed the test comments.** They repeated the test names or described how the code used to behave, which belongs in the commit message.
- **Helpers:** `newGatewayAPIOnlyKubeClient` now calls `newRouteKubeClient` instead of building the same client a second time. I trimmed the helper comments.

**Checking that the tests can fail**

I broke `route.go` by hand in a scratch copy, one change at a time (not with a mutation tool). Every change that dropped the wrapping of an API server error, or repeated it in the dual-mode message, made a test fail.

Two changes survived: dropping the wrapping of a **cache write** error after an ingress update (`networking/v1` and `v1beta1`). Those aren't API server errors, so I left them.

**Not done, for you to decide**

- **Commit message:** it says the delete path "has three now, one per branch of `dualModeDeleteError`", which no longer describes the tests. Please reword it.
- **Older tests:** several route tests the commit didn't touch still match message text and build the client inline. Moving them to `errors.Is` and `newRouteKubeClient` would be a worthwhile follow-up.
- **Reason when both resources fail:** `ReasonForError` returns the HTTPRoute's reason, because it comes first in the chain. No new test asserts that order for two different reasons. If callers depend on it, it should be documented and tested.
- **Existing race:** with `-race`, `TestOldClientsDoNotReceiveAlreadyProcessedEvents` fails with a data race, on a clean copy of `HEAD` too. It needs its own fix.
