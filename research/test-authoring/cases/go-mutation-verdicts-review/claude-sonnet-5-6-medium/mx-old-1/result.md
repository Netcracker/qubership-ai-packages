**Request changes: the range check's boundaries are untested, and the mutation summary overstates what the run showed.**

**1. The two survivors are not equivalent** (mutation report)

go-mutesting's "failed" means the mutant survived, and both survivors change which ports are accepted:

| Mutant | Change in behavior |
|---|---|
| `n < 1` → `n <= 1` | port 1 is rejected |
| `n > 65535` → `n >= 65535` | port 65535 is rejected |

The new error message itself says the valid range is 1-65535, so rejecting either end is a bug. These are missing tests.

**2. The score of 0.50 counts a build failure as a kill** (mutation report)

Mutant 1, which empties the body of the new range check, ended in `"fmt" imported and not used` and `[build failed]`, yet was reported as `PASS`. A mutant that doesn't compile tells us nothing about the tests.

That leaves one real kill out of three compiling mutants (0.33). That kill is on the `err != nil` branch, which this PR didn't change. **On the changed lines, the run killed nothing: two mutants survived and one gave no information.**

**3. The test never gets near either boundary** (from the diff)

`-1` is the only input that reaches the new rejection. By reading the code (I haven't run these), the table would also stay green if:

- `|| n > 65535` were deleted altogether, since no input is above the range;
- `n < 1` became `n < 0`, which would accept port 0.

Please add these rows, keeping `negative`:

```go
{"zero", "0", 0, true},
{"lowest port", "1", 1, false},
{"highest port", "65535", 65535, false},
{"one above highest port", "65536", 0, true},
```

`1` and `65535` should kill the two survivors. `0` and `65536` cover the rejecting side of each boundary, and should fail on the base commit because it has no range check.

**Before merge**

- Rerun the tests and go-mutesting with the new rows.
- Check that the tests fail on the base commit for `-1`, `0` and `65536`.
- Replace the "equivalent" claim in the description with the new results. Report mutant 1 as not compiling, not as killed.
