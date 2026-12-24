**The boundary mutants are real gaps, not equivalent, and the score is overstated. Please add the boundary rows before merging.**

**1. The two survivors change behavior** (mutation report)

go-mutesting's "failed" means the mutant survived, so the tests stayed green with each of these changes:

| Mutant | Effect | Row that should kill it |
|---|---|---|
| `n < 1` → `n <= 1` | rejects port 1 | `"1"` is accepted |
| `n > 65535` → `n >= 65535` | rejects port 65535 | `"65535"` is accepted |

The range this PR introduces, and prints in its own error message, is 1-65535. Both mutants break it, so "equivalent for our purposes" doesn't hold: an equivalent mutant has no observable difference in behavior.

**2. The upper rejection is untested** (from the diff)

No row has an input above 65535. Deleting `|| n > 65535` altogether would leave this test green. None of the four mutants listed makes that change, so the score says nothing about it.

On the lower side, `-1` catches removal of the check but not `n < 1` → `n < 0`, which would accept port 0. That needs a `"0"` row.

**3. Suggested rows**

```go
{"zero", "0", 0, true},
{"lowest port", "1", 1, false},
{"highest port", "65535", 65535, false},
{"one above the highest port", "65536", 0, true},
```

They fit the existing table and assertion as they are.

**4. The score is 1 of 3, not 0.50** (mutation report)

Mutant 1 didn't compile (`"fmt" imported and not used`), but go-mutesting printed `PASS` and counted it as killed, despite reporting `0 skipped`. A build failure says nothing about the tests. Of the three mutants that compiled, one was killed and two survived.

After adding the rows, please rerun and update the description. I expect all three compiling mutants to be killed, but I haven't run it. The tool will likely print 1.00 with the build failure still counted, so something like this would be accurate:

> Mutation testing: go-mutesting on `config/port.go`: N of 3 compiling mutants killed. A fourth did not compile and is excluded.
