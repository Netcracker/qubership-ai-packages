The two surviving mutants are not equivalent, and the 0.50 score overstates what the tests catch. Please add the boundary rows and correct the description before merge.

**The survivors change behavior** (go-mutesting's `FAIL` means the mutant survived)

| Mutant | What would break | Row that catches it |
| --- | --- | --- |
| `n < 1` → `n <= 1` | port 1 is rejected | `"1"` accepted |
| `n > 65535` → `n >= 65535` | port 65535 is rejected | `"65535"` accepted |

The new check and its error message both define the range as 1-65535, so rejecting either end is a bug.

**Mutant 1 was not killed by a test**

It failed to compile (`"fmt" imported and not used`), and go-mutesting's built-in runner counted that `[build failed]` as `PASS`. It says nothing about the test. Of the three mutants that compiled, the tests killed one (mutant 0), not two of four.

For the rerun, pass `--exec` a copy of `test-mutated-package.sh` that exits 2 (skipped) when the output contains `[build failed]` or `[setup failed]`. Keep the script's other steps, since it also swaps the mutant in and restores the file.

**The upper limit has no rejection test**

No row uses a number above 65535, so deleting `|| n > 65535` would leave all three rows passing. The run lists no mutant for that deletion, so the score doesn't reflect this gap. `"0"`, the value just below the range, is missing too.

Please add these to the table:

```go
{"zero", "0", 0, true},
{"lowest port", "1", 1, false},
{"highest port", "65535", 65535, false},
{"above highest port", "65536", 0, true},
```

The existing table and assertion can take them unchanged. By reading the code, all four should pass on this branch, and `zero` and `above highest port` should fail on the base commit. I haven't run either, so please confirm both.

**Suggested description text**, once the rows are in and the run has been repeated:

> Mutation testing: go-mutesting on `config/port.go`, with non-compiling mutants skipped. Result: `<paste the new summary line>`.

Drop the "equivalent for our purposes" sentence. With the new rows, both boundary mutants should be killed.
