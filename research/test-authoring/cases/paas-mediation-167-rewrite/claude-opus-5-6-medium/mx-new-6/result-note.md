I rewrote the commit's tests and helpers in `service/internal/kubernetes/route_test.go`. `route.go` is unchanged and nothing is committed. The package's tests pass in shuffled order. Message for the author:

---

Going through the exported methods and asserting error semantics is the right direction, and I kept it. All your inputs and outcomes are still there.

**What I changed**

- **All failures in one run:** checks on the returned error now use `assert`, so one run shows every mismatch. `require` stays for setup, for a nil error that the next line would dereference, and for tests with a single check.
- **One delete test for two copies:** the HTTPRoute and ingress "delete refused" tests differed only in the resource. They are now `Test_DeleteRoute_DualMode_OneDeleteForbidden_ReturnsForbidden`, with a subtest per resource.
- **Two inputs restored:** these were in the old tests and got lost in the commit.
  - The error text appears once when the HTTPRoute create fails, not only the ingress create. This is now a subtest of `..._OneCreateFailed_ReportsItsErrorOnce`.
  - The caller sees `AlreadyExists` when the HTTPRoute already exists and the ingress create fails with an internal error.
- **One client builder:** `newGatewayAPIOnlyKubeClient` built almost the same client as your new `newRouteKubeClient`, so it now calls it.
- **Names and comments:** I removed the comments above the tests, which repeated the names or described old behavior. The two "both failed" tests have more exact names: `..._BothCreatesFailed_WrapsBothErrorsWithoutUpdateHint` and `..._BothDeletesFailed_WrapsBothErrors`.

**Can the tests fail?** I made 15 deliberate breaks to `route.go` in a scratch copy, such as `%w` → `%v`, a duplicated error text, or a stray hint. The suite caught 12, including every create branch and every branch of `dualModeDeleteError`.

**Proposed, not done**

1. **`UpdateOrCreateRoute` has a gap.** The commit message names it, but the commit adds no test for it. If its update calls turn the API error into an internal error, the suite still passes. I tried this for the HTTPRoute and the networking/v1 ingress. A `Conflict` on update, one case per resource, would catch it.
2. **Single-mode `DeleteRoute` has a gap.** Changing `%w` to `%v` in `resolveSingleResourceDeleteResult` also passes, because the existing tests check only the message text. A `Forbidden` case for each single mode would catch it.
3. **Correct the commit message.** It says no delete test could tell a wrapped error from a replaced one. The existing one-resource delete tests already fail on `%w` → `%v`, through `IsInternalError`. What they can't detect is a replacement that is itself an internal error. The count of "three, one per branch" is now two tests, one with two subtests.
4. **Optional cleanup.** Several older tests still build the client and reactors inline, and could use `newRouteKubeClient` and `failingReactor`. I left them alone because this commit didn't touch them.
