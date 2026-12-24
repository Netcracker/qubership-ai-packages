I rewrote the tests your commit added, all in `service/internal/kubernetes/route_test.go`. `route.go` is unchanged, nothing is committed, and the full test suite passes.

**Message for the author of the pull request**

Going through the exported methods and asserting error semantics is the right approach, and I kept it. What I changed:

- **Two dropped inputs are back.**
  - A create where the HTTPRoute already exists and the ingress fails with an internal error must still report `AlreadyExists`.
  - The "error text appears once" check now covers a failed HTTPRoute as well as a failed ingress.
- **The existing-route test now creates the route twice.** The fake API server produces `AlreadyExists` itself, so the test no longer injects the error its name describes.
- **Cases that differ only in the injected error are now tables.** This covers the "reported once" test, the test where both creates fail, and the two forbidden deletes. The delete test where both fail stays separate because it asserts something different.
- **Independent checks use `assert`, and `require` is left for preconditions.** One run now shows every mismatch instead of stopping at the first.
- **There is one client builder.** `newGatewayAPIOnlyKubeClient` now calls your `newRouteKubeClient` instead of repeating its body. `failingReactor(nil)` lets the call through, so a table row can fail just one resource.
- **The comments above the tests are gone.** They repeated the names or described the old behaviour. One said a caller "can match either one" of two delete errors, which holds for `errors.Is` but not for `paasErrors.IsForbidden` or `IsConflict` (see the question below).

To check that the tests can fail, I broke `route.go` in 13 places, one at a time. The suite caught 10, including `%w` replaced by `%v` in both single-mode branches of `resolveRouteResult`.

**Proposed, not done**

1. **Cover the three breaks that nothing caught.** Your commit message names all three methods, but these gaps were there before my rewrite:
   - `DeleteRoute` with a single gateway type: `%w` can become `%v` in `resolveSingleResourceDeleteResult`. A forbidden delete for ingress only and for Gateway API only would cover it.
   - `UpdateOrCreateRoute`: the update error can be replaced for either the HTTPRoute or the ingress. A `Conflict` on update, checked in each gateway mode, would cover both.

   I left these out because they are new coverage rather than a rewrite. If you don't add them here, narrow the commit message to match.
2. **Is it intended that the HTTPRoute's reason wins when both resources fail?** `ReasonForError` reads the first wrapped error. If the HTTPRoute is forbidden and the ingress already exists, `IsAlreadyExists` returns false. The tests check that both errors are in the chain, but not which reason wins in that case.
3. **Move the older tests onto `newRouteKubeClient`.** `Test_CreateRoute_DualMode_BothFailed_ReturnsFullStatusError` and several others still build the same client inline. I left them alone because your commit didn't touch them.
