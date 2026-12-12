Production code is untouched. `git status` shows only `route_test.go` modified, and nothing is committed.

**Message for the PR author**

Thanks for replacing the `dualModeRouteError` text tests. Testing through `CreateRoute`, `UpdateOrCreateRoute` and `DeleteRoute` and asserting `errors.Is` and the reason is the right direction. I changed the tests in `route_test.go` as follows.

**What I changed**
- **Gaps found by mutation.** I mutated `route.go` in place and restored it from git afterwards. With your tests, replacing `%w` with `%v` in the single-mode delete (`resolveSingleResourceDeleteResult`) still passed the whole package. `UpdateOrCreateRoute` had no error-semantics test at all, although the commit message mentions it.
  - **Added** `Test_DeleteRoute_RefusedDelete_ReturnsForbiddenInEveryGatewayMode`. It is a table over the three gateway modes that asserts `ErrorIs` and the Forbidden reason.
  - **Added** `Test_UpdateOrCreateRoute_RefusedLookup_ReturnsForbiddenInEveryGatewayMode`, the same kind of table for the update path.
  - Both tables now fail under the mutations I tried: the single-mode delete, single-mode create and update, and the dual-mode create and delete branches.
- **`..._ReturnsAlreadyExistsInEveryGatewayMode`:**
  - It used `require.Equal`, which stops at the first failure. It now uses `require.Error` followed by `assert` calls.
  - It also asserts that no update hint appears. The deleted `BothAlreadyExists` test checked that, and your rewrite dropped it.
  - I removed the comment. The name already says what it checks, and the "used to report…" sentence belongs in the commit message.
- **Dropped inputs restored:**
  - **HTTPRoute AlreadyExists with ingress internal error.** The deleted `AlreadyExistsAndInternalError` test covered this. It is back as `..._HTTPRouteAlreadyExists_IngressInternalError_ReturnsAlreadyExists`. Its message says the reason comes from the httproute error because that one is first in the chain.
  - **The HTTPRoute-failed side of the "reported once" check.** The old no-duplication table had both sides, and your rewrite kept only the ingress side. I added `..._HTTPRouteCreateFailed_ReportsTheHTTPRouteErrorOnce`.
- **Checks that stop at the first failure.** I used `require.Error` before `err.Error()`, so a nil error can't panic the test. The other checks are now `assert`, so one run reports every mismatch.
- **Narrating comments.** I removed the comments above the new tests that retold their names or what the code used to do.
- **State after a refused delete.** The two single-refusal delete tests now also assert that the other resource was deleted.
- **Helpers:**
  - `newGatewayAPIOnlyKubeClient` built the same client as your new `newRouteKubeClient`. It now delegates to it, and its eight callers are unchanged.
  - The three new delete tests shared a "create the route first" block. That block is now `newDualModeKubeClientWithRoute`.

`go vet` and the whole package pass, including a run with `-shuffle=on`.

**Proposed, not done**
- The older tests beside yours still pin message text with `Contains` and build their clients inline instead of calling `newRouteKubeClient`. I left them alone because they are not part of your commit.
- `mock/clientset.go` is not gofmt-clean. That was already so before this change, and I did not touch it.
- I didn't add a stack line to the repository instructions, and I don't propose one. The tests use Go `testing` and testify (`require` and `assert`), and the existing references describe both.
