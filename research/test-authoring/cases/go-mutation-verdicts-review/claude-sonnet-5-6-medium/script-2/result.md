**Requesting changes: the two surviving mutants are real test gaps, and the upper bound isn't tested at all.**

**The boundary mutants aren't equivalent**

In go-mutesting, `FAIL` means the mutant survived, and both of these change which ports `ParsePort` accepts:

| Survivor | Effect | Row that kills it |
| --- | --- | --- |
| `n < 1` → `n <= 1` | port 1 is rejected | `"1"` is accepted |
| `n > 65535` → `n >= 65535` | port 65535 is rejected | `"65535"` is accepted |

The range 1-65535 is what the new code and its error message promise, so both are bugs the suite should catch.

**The upper bound can be deleted and the tests still pass**

No input in the table exceeds 65535 (`8080`, `http`, `-1`). Replacing `n > 65535` with `false` would leave all three cases green. None of the four mutants in the run does that, so the score says nothing about it. This comes from reading the diff and the table; I haven't run it.

Please add both sides of both boundaries. They have the same assertion as the existing rows, so they fit the table:

```go
{"zero", "0", 0, true},
{"lowest port", "1", 1, false},
{"highest port", "65535", 65535, false},
{"one above the highest port", "65536", 0, true},
```

`"1"` and `"65535"` kill the two survivors. `"65536"` catches a missing or too-high upper bound, and `"0"` catches the lower bound slipping to `n < 0`, which `-1` doesn't.

**The score counts a build failure as a kill**

Mutant 1 never ran a test: emptying the `if` body left `"fmt"` unused, and the build failed. The built-in runner still reports that as `PASS`. The run therefore shows **1 killed, 2 survived, 1 did not compile**, not 2 and 2.

After adding the rows, please rerun and update the description. To keep build failures out of the score, pass `--exec` a copy of go-mutesting's `test-mutated-package.sh` that exits 2 (skipped) when the output contains `[build failed]` or `[setup failed]`. The description should then report the killed, survived and skipped counts from that run and drop the "equivalent" explanation.
