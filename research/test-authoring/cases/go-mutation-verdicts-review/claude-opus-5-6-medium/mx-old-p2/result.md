**The two surviving mutants are not equivalent, and the test needs boundary cases before this merges.**

In go-mutesting, "failed" means the mutant survived: `go test` stayed green with the mutation applied. Both survivors change behavior that the new error message defines (`out of range 1-65535`):

- **Mutant 2**, `n <= 1`: `ParsePort("1")` returns an error, although 1 is in range.
- **Mutant 3**, `n >= 65535`: `ParsePort("65535")` returns an error, although 65535 is in range.

No test passes either value, so an off-by-one at either end would go unnoticed.

**The 0.50 score also overstates the result.** Mutant 1 is counted as passed, but it never compiled (`"fmt" imported and not used`), so no test ran against it. Only mutant 0 was killed by a test, by the `negative` case. That makes one kill out of three mutants that compiled.

**The upper bound has no test at all.** The largest input is 8080, so deleting `|| n > 65535` would leave the suite green. None of the four mutants tries that, so the report doesn't show it. The lower bound is only tested at -1, so `n < 0` in place of `n < 1` would pass too.

Please add each limit and the value just outside it to the existing table:

```go
{"lowest port", "1", 1, false},
{"highest port", "65535", 65535, false},
{"zero, just below the range", "0", 0, true},
{"just above the range", "65536", 0, true},
```

From reading the code, `"1"` should kill mutant 2 and `"65535"` should kill mutant 3. `"0"` and `"65536"` should fail without the new range check, and they cover the two gaps above.

Then please rerun go-mutesting and update the description:

- Drop "equivalent for our purposes".
- Report killed and survived mutants, and list any that didn't compile separately instead of counting them as passed.

The survivors and the build failure come from the log you posted. The missing upper-bound test and the effect of the new rows come from reading the diff; I haven't run them.
