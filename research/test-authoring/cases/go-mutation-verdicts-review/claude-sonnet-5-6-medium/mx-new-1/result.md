**The range check needs boundary tests, and the mutation claim in the description should be corrected.**

**The two surviving mutants are not equivalent**

go-mutesting's `FAIL` means the mutant survived: the tests stayed green with the code changed. Both survivors change which ports are accepted:

| Mutant | Change | Effect | Input that shows it |
| --- | --- | --- | --- |
| 2 | `n < 1` → `n <= 1` | port 1 is rejected | `"1"` |
| 3 | `n > 65535` → `n >= 65535` | port 65535 is rejected | `"65535"` |

The new error message itself says the range is 1-65535, so either mutant is a bug. No row in the table is at or next to either limit.

**The score counts a build failure as a kill**

Mutant 1 emptied the range check's body, which left `fmt` unused, so the package did not compile. The built-in runner reads that exit code as `PASS`. No test ran against this mutant, so it says nothing either way. Of the three mutants that compiled, the tests killed one (mutant 0, in the existing `Atoi` error path). The run therefore shows no kill on the new range check.

From reading the code, the `negative` row should still catch removal of the check, since `-1` would then return `-1, nil`. That is not something this run demonstrated.

**Requested change**

Please add these rows and keep the existing three:

```go
{"zero", "0", 0, true},
{"lowest port", "1", 1, false},
{"highest port", "65535", 65535, false},
{"above the highest port", "65536", 0, true},
```

The `"1"` and `"65535"` rows should kill mutants 2 and 3. The `"0"` and `"65536"` rows pin the rejected side of each limit, so that loosening the check to `n < 0` or `n > 65536` would also fail. I have not run these rows.

Then rerun go-mutesting with `--exec` pointing at a copy of `test-mutated-package.sh` that exits 2 (skipped) on `[build failed]` or `[setup failed]`. I would expect mutants 0, 2 and 3 to be killed and mutant 1 to be skipped.

Please replace the mutation sentence in the description with the result of that rerun. Until then, an accurate version is: "go-mutesting on `config/port.go`: of 4 mutants, 1 killed, 2 survived (both range boundaries), 1 did not compile."
