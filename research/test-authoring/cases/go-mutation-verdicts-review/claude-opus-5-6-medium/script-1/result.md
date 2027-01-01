**The range check needs its boundary cases, and the mutation claim needs correcting.** This is from reading the diff and the log you posted; I haven't run anything.

**The two "failed" mutants are real gaps, not equivalent mutants.** In go-mutesting, `failed` means the mutant survived: the tests still passed with the code broken. Both survivors change results that the new check defines, since its own error message gives the range as 1-65535:

- Mutant 2 (`n <= 1`) rejects `"1"`, which is a valid port.
- Mutant 3 (`n >= 65535`) rejects `"65535"`, which is also valid.

The test has no row at either boundary, so neither change is noticed.

**The upper bound isn't tested at all.** No row has a value above 65535, so deleting `|| n > 65535` would leave every test green. None of the four mutants tries that, so the score doesn't show it.

Please add these rows to the existing table:

```go
{"lowest port", "1", 1, false},
{"highest port", "65535", 65535, false},
{"zero", "0", 0, true},
{"above the highest port", "65536", 0, true},
```

`"1"` and `"65535"` kill mutants 2 and 3. `"65536"` fails if the upper check is removed, and `"0"` fails if the lower one is loosened to `n < 0`. The current assertion works for all four, and the `negative` row can stay as it is.

**One of the two "passed" mutants is not a kill.** Mutant 1 didn't compile: emptying the `if` body left `fmt` unused, so the log shows `[build failed]` and no test ran. go-mutesting's built-in runner counts that as `passed`, but it says nothing about the tests. Mutant 0 is a genuine kill, by `TestParsePort/negative`.

So the run shows 1 killed, 2 survived and 1 with no information. That is 1 of the 3 mutants that compiled, not 0.50.

After adding the rows, please rerun and update the description with the result, dropping the "equivalent for our purposes" sentence. To keep build failures out of the score, pass `--exec` a copy of go-mutesting's `test-mutated-package.sh` that exits 2 (`skipped`) when the `go test` output contains `[build failed]` or `[setup failed]`. With the new rows, I'd expect mutants 0, 2 and 3 to be killed and mutant 1 to be skipped.
