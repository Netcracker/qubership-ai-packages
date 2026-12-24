**Requesting changes: both ends of the new range are untested, and the mutation claim doesn't hold.**

**Test**

The only new rejection case is `-1`. Nothing covers either edge of `1-65535`, and nothing exceeds the upper limit, so deleting `|| n > 65535` would leave all three cases passing. None of the four mutants in the run tried that; it follows from the inputs in the table.

Please add these rows:

```go
{"zero", "0", 0, true},
{"lowest port", "1", 1, false},
{"highest port", "65535", 65535, false},
{"above highest port", "65536", 0, true},
```

**Mutation claim**

The two surviving boundary mutants are not equivalent. Each rejects a port that the function should accept:

| Surviving mutant | Behavior change | Row that should kill it |
| --- | --- | --- |
| `n < 1` → `n <= 1` | `ParsePort("1")` returns an error | `lowest port` |
| `n > 65535` → `n >= 65535` | `ParsePort("65535")` returns an error | `highest port` |

The 0.50 score is also too high. Mutant 1 never compiled (`"fmt" imported and not used`), but go-mutesting's built-in runner counts a build failure as *passed* (killed). It tells us nothing about the test. Of the three mutants that compiled, the tests killed one (`n < 1` → `false`, caught by `negative`) and two survived.

After adding the rows, please rerun with `--exec` pointing to a copy of `test-mutated-package.sh` that exits 2 (*skipped*) when the output contains `[build failed]` or `[setup failed]`. Then replace the mutation paragraph in the description with the new result. I expect the two boundary mutants to be killed, but I haven't run the added rows.
