**Please add the boundary cases before merging. The two surviving mutants are not equivalent.**

**Surviving mutants (from the mutation log)**

go-mutesting prints `FAIL` for a mutant that survived, meaning the tests stayed green:

| Mutant | Behavior change | Row that should kill it |
| --- | --- | --- |
| 2: `n < 1` → `n <= 1` | `ParsePort("1")` returns an error | `"1"` is accepted |
| 3: `n > 65535` → `n >= 65535` | `ParsePort("65535")` returns an error | `"65535"` is accepted |

Both ports are inside the `1-65535` range that the new error message states, so rejecting either one would be a bug.

**Missing rejections (from reading the diff)**

No row has an input above 65535, so you could delete `|| n > 65535` and the test would still pass. The run lists no mutant that does this, so the score says nothing about it. On the lower side, `-1` is rejected but the adjacent invalid value, `0`, is not tested: changing `n < 1` to `n < 0` would also pass.

These four rows cover both edges of the range:

```go
{"zero", "0", 0, true},
{"lowest port", "1", 1, false},
{"highest port", "65535", 65535, false},
{"above highest port", "65536", 0, true},
```

**The score (from the mutation log)**

The 0.50 overstates the result. Mutant 1 is counted as `PASS`, but it never compiled (`"fmt" imported and not used`), so no test ran against it. go-mutesting's built-in runner counts a build failure as a kill. Of the three mutants that compiled, the tests killed one (mutant 0) and two survived.

For the rerun, pass `--exec` a copy of `test-mutated-package.sh` that exits 2 (skipped) when the `go test` output contains `[build failed]` or `[setup failed]`. Keep the script's other steps, since it also puts the mutant in place, runs the tests and restores the file.

With the four rows and that script, I expect mutants 0, 2 and 3 to be killed and mutant 1 to be skipped. I haven't run this, so please paste the new result into the description in place of the "equivalent for our purposes" sentence.
