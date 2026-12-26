I rewrote the route error tests in `service/internal/kubernetes/route_test.go`. Only that file changed, and nothing is committed. `go vet` passes, and so does `go test -shuffle=on -count=3` on the package. In a scratch copy of the repository I broke `route.go` in 12 ways (`%w` to `%v`, the hint dropped, the failed error printed twice, an ingress `get` error replaced). At least one test failed each time.

**Inputs the commit had dropped, now restored**
- HTTPRoute already exists and the ingress create returns an internal error. The caller still reads `AlreadyExists`.
- Both resources already exist: no "try using Update endpoint" hint.
- HTTPRoute fails and the ingress is created: hint present, error text printed once.

**Coverage that was missing**
- **`UpdateOrCreateRoute`:** the commit message names it, but no new test called it. It now has a table covering failed updates and, in dual mode, failed gets.
- **Single-mode `DeleteRoute`:** the existing tests only matched message text, so replacing the error would have passed them. Both single modes are now rows in the delete table.

**Restructuring**
- **Tables:** related create, update and delete cases are now table rows, so each input has its own name in the report. A new `failRouteCalls` helper injects the errors.
- **Assertions:** the new checks use `assert`, so one run reports every mismatch. `require` stays for setup and before reading `err.Error()`.
- **Comments:** I removed the ones above the tests, which retold the test names or described old behavior.

**One thing to confirm:** when both creates fail, the table asserts that the caller reads the HTTPRoute's reason. The removed test relied on this for one combination, and it now applies to all three rows. If that precedence is accidental rather than intended, drop the `wantReason` column.

If you amend the commit message, "it has three now, one per branch of `dualModeDeleteError`" no longer describes the delete tests.

**Proposed, not done**
- Older tests in this file that the commit didn't touch still match message substrings, for example `"httproute: error:"` and `"ingress delete failed"`. Some of them are now largely covered by the new tables and could be merged into them or switched to `ErrorIs`.
- Several of those tests also build the client by hand and could use `newRouteKubeClient`.
