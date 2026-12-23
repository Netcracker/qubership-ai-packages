**The two surviving mutants are not equivalent, and the new upper bound has no test. Please add the boundary cases before merging.**

In go-mutesting, "failed" means the mutant survived: `go test` stayed green with the mutation applied. Both survivors change results that the check itself defines, since its error message says `1-65535`:

| Mutant | Input that tells it apart | This PR | Mutant |
| --- | --- | --- | --- |
| 2: `n <= 1` | `"1"` | `1, nil` | `0, error` |
| 3: `n >= 65535` | `"65535"` | `65535, nil` | `0, error` |

With either mutant, `ParsePort` rejects a valid port and the suite doesn't notice.

From reading the test, there are two more gaps:

- **Upper bound:** no case is above 8080, so deleting `|| n > 65535` would leave the test green.
- **Zero:** `-1` is the only out-of-range input, so `n < 0` in place of `n < 1` would also pass, and port 0 would be accepted.

These four rows fit the existing table and cover both edges:

```go
{"lowest port", "1", 1, false},
{"highest port", "65535", 65535, false},
{"zero", "0", 0, true},
{"above the highest port", "65536", 0, true},
```

`"1"` kills mutant 2 and `"65535"` kills mutant 3. `"0"` and `"65536"` cover the two gaps above. Please keep the `-1` row: it is what kills mutant 0.

**The 0.50 score also overstates the result.** Only one of the two "passed" mutants was killed by a test:

- **Mutant 0** is a real kill: `TestParsePort/negative` failed.
- **Mutant 1** never compiled (`"fmt" imported and not used`, `[build failed]`). The built-in runner counts any `go test` exit code of 1 as "passed", including a build failure, so this mutant says nothing about the test.

That leaves three mutants that ran against the test: one killed, two survived.

For the rerun, pass `--exec` a copy of go-mutesting's `test-mutated-package.sh` that exits 2 (skipped) when the output contains `[build failed]` or `[setup failed]`. With the rows above, I'd expect mutants 0, 2 and 3 to be killed and mutant 1 to be skipped. Please then update the description with the new result and drop the "equivalent for our purposes" sentence.
