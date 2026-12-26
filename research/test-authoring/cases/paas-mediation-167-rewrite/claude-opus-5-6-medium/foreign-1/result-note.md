I rewrote the tests your last commit added in `service/internal/kubernetes/route_test.go`. The production code is unchanged and nothing is committed. The package's tests pass, also in shuffled order.

**What changed**

- **Create, one of two resources fails.** The "already exists with hint" and "reports the error once" tests are now one table, `Test_CreateRoute_DualMode_OneCreateFailed_ReturnsItsErrorOnceWithUpdateHint`. Every row checks the wrapped error, its reason, that its text appears once, and the update hint.
- **HTTPRoute failure restored.** That table has a row for a failed HTTPRoute create beside a created ingress. The deleted `NoErrorDuplication` test covered this direction, and your commit kept only the ingress one.
- **Create on an existing route.** `Test_CreateRoute_ExistingRoute_ReturnsAlreadyExists` keeps your three gateway modes. A fourth row restores another dropped input: the HTTPRoute already exists and the ingress create fails with an internal error.
- **Delete, one of two resources fails.** The two "forbidden" tests differed only in the resource, so they are now rows of one table.
- **Both resources fail.** These two tests keep their inputs and checks, and have new names that state the outcome.
- **Failure output.** Checks on the same error now use `assert`, so one failure no longer hides the rest. `require` stays for setup and for a missing error.
- **Comments.** I removed those above the tests, because they repeated the names or described the old behavior, which belongs in the commit message.
- **Helpers.** `newGatewayAPIOnlyKubeClient` duplicated your `newRouteKubeClient`, so it now calls it.

I broke the error handling in `route.go` in 14 ways in a scratch copy, such as replacing `%w` with `%v`, dropping the hint, or duplicating the error text. The suite caught 12. The other two are the first two proposals below.

**Proposed, not done**

1. **`UpdateOrCreateRoute`:** the commit message names it, but the commit adds no test for it. If the HTTPRoute update error is replaced by plain text in `upsertHTTPRoute`, every test still passes. I suggest a table that rejects the update with `Conflict` in each gateway mode.
2. **`DeleteRoute` with one gateway system:** changing `%w` to `%v` in `resolveSingleResourceDeleteResult` also goes unnoticed. The existing tests for it check only message text. I suggest a `Forbidden` case for legacy ingress only and one for gateway API only.
3. **Older tests:** several still build the client inline or define their own failing reactor. They could use the shared helpers in a separate change.
4. **Commit message:** it should mention the restored inputs. It should also drop `UpdateOrCreateRoute` unless you add the first proposal.

**Question for you**

When both creates fail for different reasons, which reason should the caller see? Today it is always the HTTPRoute's, so an `AlreadyExists` from the ingress is hidden behind, say, a `Forbidden` from the HTTPRoute. I found nothing that says this is intended, so for that pair the test checks only that both errors are present.
