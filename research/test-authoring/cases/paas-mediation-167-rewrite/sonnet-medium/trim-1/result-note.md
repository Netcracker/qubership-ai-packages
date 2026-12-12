**Pull request message**

The tests now go through `CreateRoute`, `UpdateOrCreateRoute` and `DeleteRoute` and assert error semantics, as the commit intended. I changed their shape, added the missing update path, and removed comments that described the old behavior. Only `route_test.go` changed. Production code is untouched and nothing is committed. `go test ./service/internal/kubernetes -shuffle=on` passes.

**What I changed**

- **Comments:** I removed the "used to report…" comments. They described the old behavior, which belongs in the commit message. The reasons for expected values now sit in the assertion messages. The no-duplication test says the wrapped error already carries the text. The both-failed test says there is nothing for an update to finish, so no hint is expected.
- **Assertions:** The new tests used `require.New(t)`, which stops at the first failure, so I switched them to `assert`. One run now reports every mismatch, and `require.Error` guards `err.Error()`.
- **Delete:** The two tests `…IngressDeleteRefused…` and `…HTTPRouteDeleteRefused…` had the same act and the same assertions, with a copied setup. I merged them into one table, `Test_DeleteRoute_Refused_ReturnsForbiddenInEveryGatewayMode`. Its rows also cover the two single-mode branches of `resolveSingleResourceDeleteResult`, which no test reached.
- **Update:** The commit message names `UpdateOrCreateRoute`, but no new test went through it. I added `Test_UpdateOrCreateRoute_UpdateRefused_ReturnsConflictInEveryGatewayMode`, a table over the three gateway modes.
- **Helpers:** `newGatewayAPIOnlyKubeClient` was a copy of the new `newRouteKubeClient` with one setting different. It now calls `newRouteKubeClient`, so there is one body. Its callers are unchanged.
- **Mutation check:** I temporarily changed production code and reverted it afterwards. Replacing `%w` with `%v` made these tests fail:
  - the single-mode HTTPRoute create wrap, in the create and update tables
  - the single-mode delete wrap, in the delete table
  - the dual-mode one-failure wrap, in four dual-mode tests
  - building the summary from the full status, in the report-the-error-once test

**Proposed, not done**

- The dual-mode case where the HTTPRoute create reports AlreadyExists and the ingress create reports an internal error is no longer tested. The old test asserted `IsAlreadyExists` for it. The new both-failed test checks `ErrorIs` for both errors but not which reason wins. The specification doesn't say which reason a caller should see when the two differ, so I need the author to decide before pinning it.
- Older neighbor tests still build their clients inline and assert message text, for example `Test_CreateRoute_DualMode_BothFailed_ReturnsFullStatusError`. I left them alone because the task covered only what this commit changed.
- There is no test-stack line in the repository instructions, and I found no fact about the harness that needed one.
