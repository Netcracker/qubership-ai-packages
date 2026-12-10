I rewrote the tests that commit added in `service/internal/kubernetes/route_test.go`. Only that file changed; production code is untouched and nothing is committed. The service packages pass, including a run in shuffled order.

To check the tests can fail, I broke `route.go` nine ways, one at a time, and restored it after each run (`git status` shows only the test file). The breaks were:
- `%w` replaced by `%v` in each single-mode branch;
- the same in each dual-mode create and delete branch;
- the partial-create error replaced by a new `InternalError`;
- the short status summary swapped for the full one.

Every break fails at least one of the rewritten tests, and the failure names the subtest.

Message for the PR author:

---

I reworked the tests this commit added. Going through the exported methods and asserting error semantics was the right call, and I kept it. What changed:

- **`UpdateOrCreateRoute` had no test.** The commit message names it, but no added test calls it, and the older tests inject `InternalError`, so they can't tell a wrapped error from a replaced one. I added `Test_UpdateOrCreateRoute_UpdateConflict_ReturnsConflictInEveryGatewayMode`, a table over the three gateway modes that injects `Conflict` on update. It fails if the single-mode `%w` changes for this method too.
- **Single-mode delete had no test either.** The existing single-mode delete tests only check the message text. The three dual-mode delete tests are now one table, `Test_DeleteRoute_DeleteRefused_WrapsTheAPIErrorInEveryGatewayMode`, with legacy-only and gateway-only rows added. The two "refused" tests already ran the same call and the same assertions, so they belonged in one table. The test where both deletes are refused stays on its own, because it checks two errors.
- **Inputs the rewrite had dropped are back:**
  - The old "HTTPRoute AlreadyExists, ingress InternalError" case, and its outcome that the reason is `AlreadyExists`, is a row of `Test_CreateRoute_DualMode_BothCreatesFailed_WrapsBothAPIErrorsWithoutUpdateHint`. The new Forbidden/AlreadyExists input is the second row. The message explains that the HTTPRoute error comes first in the chain.
  - The old duplication table also covered the case where the HTTPRoute failed and the ingress was created. That's back as a row of `Test_CreateRoute_DualMode_OneCreateFailed_ReportsTheAPIErrorOnceBehindAnUpdateHint`. That table also absorbs the "IngressAlreadyExists with hint" and "ReportsTheIngressErrorOnce" tests, which ran the same call. Each row checks `ErrorIs`, the hint, and that the error text appears exactly once.
  - The old test where both creates already exist also checked that the hint is absent. Every row of the gateway-mode create table now checks that.
- **Assertions keep going after a failure.** `require` now guards only the `err != nil` check that the next line depends on. The other checks use `assert`, so one run reports every mismatch.
- **Redundant reason checks are gone.** Where exactly one API error is injected, `ErrorIs` on that exact error is stronger than comparing the reason, so I dropped the reason assertion there. It stays where two errors are in the chain, or where the test injects the same reason on both resources.
- **Helpers:**
  - New `failOn(k8sClient, gwClient, verb, resource, err)` puts the failing reactor on both fakes. Each fake only sees the resources it serves, so a table row can just name the resource.
  - `newGatewayAPIOnlyKubeClient` now calls `newRouteKubeClient`, so the file doesn't have two builders that differ by a couple of lines.
- **Comments:** I removed the ones that restated the test name or described what the code did before.

Proposed, not done: about ten older tests in this file still build the client inline, and several only check that some substring appears in the message. Examples are `Test_CreateRoute_GatewayAPIOnly_HTTPRouteCreateError`, `Test_UpdateOrCreateRoute_GatewayAPIOnly_HTTPRouteUpdateError` and `Test_DeleteRoute_GatewayAPIOnly_HTTPRouteDeleteError`. They could use `newRouteKubeClient`, and assert `ErrorIs` where they inject an error. I left them alone because they're outside this commit.
