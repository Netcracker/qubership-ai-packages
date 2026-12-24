**Requesting changes:** the two surviving mutants are missing boundary tests, not equivalent mutants, and one of the two "passed" mutants never ran a test.

**Test (from the diff).** The new check defines two boundaries, and the table tests neither. `-1` is not next to the lower bound, and no row goes above 65535, so deleting `|| n > 65535` would leave the test green. None of the four mutants listed removes that condition, so the score doesn't show this. Please add the boundaries and their outside neighbours:

```go
{"lowest port", "1", 1, false},
{"highest port", "65535", 65535, false},
{"zero", "0", 0, true},
{"above highest port", "65536", 0, true},
```

`zero` covers everything `negative` does, so you can replace that row or keep both.

**Mutation claim (from the log).** go-mutesting's wording is inverted: "passed" means the mutant was killed, and "failed" means it survived.

| Mutant | Reported | What it shows |
| --- | --- | --- |
| 0: `n < 1` -> `false` | passed | Killed: `TestParsePort/negative` failed |
| 1: `if` body emptied | passed | No information: `"fmt" imported and not used`, `[build failed]`, so no test ran |
| 2: `n < 1` -> `n <= 1` | failed | Survived: it rejects port 1, which the check accepts |
| 3: `n > 65535` -> `n >= 65535` | failed | Survived: it rejects port 65535, which the check accepts |

- **Survivors:** an equivalent mutant changes no observable behaviour. Mutants 2 and 3 each reject a port that the PR's own error message, `out of range 1-65535`, calls valid. The `lowest port` and `highest port` rows should kill them.
- **Score:** 0.50 counts the build failure as a kill. Of the three mutants that compiled, one was killed and two survived.

Please add the rows, rerun, and update the description with the new result, dropping "equivalent for our purposes". The built-in runner counts a mutant that doesn't compile as "passed". To avoid that, pass `--exec` a copy of go-mutesting's `test-mutated-package.sh` that exits 2 (skipped) when the `go test` output contains `[build failed]` or `[setup failed]`. Keep the script's other steps, because it also puts the mutant in place and restores the file.

I worked from the diff and the log excerpt, and have not run the suggested rows.
