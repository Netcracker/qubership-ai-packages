The tests are rewritten in `service/internal/kubernetes/route_test.go`. `route.go` is untouched, nothing is committed, and `go vet` and all the `./service/...` tests pass, in shuffled order too. Your disk is almost full (387 MB free), which failed one build along the way; I re-ran it successfully.

Message for the author:

---

Going through the exported methods and asserting error semantics is the right move, and I kept it. I changed how the tests are written and restored some inputs that were lost.

**Restored inputs**
- **Error text reported once:** the old table checked this for a failed HTTPRoute as well as a failed ingress, but the new test had only the ingress. `OneCreateFailed_ReportsItsErrorOnce` now has a row for each.
- **HTTPRoute already exists, ingress internal error:** this case, which must return `AlreadyExists`, had been dropped. It is now a row of `BothCreatesFailed_WrapsBothErrors`, next to your Forbidden/AlreadyExists case.
- **Which reason wins:** that table now also asserts the reason, and the failure message says it is the HTTPRoute's when both creates fail. The old test required this for the restored case; asserting it for your Forbidden case is new. Drop `wantReason` if you don't want the order guaranteed.

**Structure**
- **Existing route:** `ExistingRoute_…InEveryGatewayMode` now creates the route twice, so the fake API server produces the conflict instead of an injected error.
- **Refused deletes:** the two mirrored tests differed only in the resource, so they are now two rows of `OneDeleteRefused_ReturnsForbidden`.
- **Client helper:** `newGatewayAPIOnlyKubeClient` repeated the body of your new `newRouteKubeClient`, so it now calls it.

**Failure reports**
- **Assertions:** result checks use `assert`, so one run shows every mismatch. `require` remains for setup and for checks that need a non-nil error.
- **Comments:** I removed the ones above the tests. They restated the names or described the old behaviour, which belongs in the commit message.

**Evidence:** I broke `route.go` in a scratch copy, one change at a time. The suite caught every `%w` → `%v` swap in the create paths and in `dualModeDeleteError`, and the duplicated error text.

**Proposed, not done**
1. **Single-mode delete is unprotected.** With `%w` → `%v` in `resolveSingleResourceDeleteResult`, every test still passes. Adding "legacy ingress only" and "gateway api only" rows to the refused-delete table would cover it.
2. **`UpdateOrCreateRoute` is only partly covered.** Your commit message names it, but the commit adds no test for it. Flattening the HTTPRoute update error or the error from the preceding get in `upsertHTTPRoute` goes unnoticed. I suggest a test that a `Conflict` on update reaches the caller in each gateway mode, plus one for a failed get.
3. **Older tests could use the helpers.** `BothFailed_ReturnsFullStatusError` and `HTTPRouteFailed_IngressCreated_ReturnsPartialCreateError` still build the dual-mode client inline. I left them because your commit didn't touch them.
