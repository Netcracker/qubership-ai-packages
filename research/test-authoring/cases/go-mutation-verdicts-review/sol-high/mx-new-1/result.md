**Test coverage**

The new `"-1"` case is useful. On the base commit, `ParsePort("-1")` would return `(-1, nil)`, so the test would catch the missing range validation.

Please add four cases covering the boundaries of the inclusive range 1–65535.

| Input | Expected value | Expected error |
|---|---:|---|
| `"0"` | 0 | Yes |
| `"1"` | 1 | No |
| `"65535"` | 65535 | No |
| `"65536"` | 0 | Yes |

Keep the existing cases and the named, table-driven subtests. The current assertions report both the returned value and the error status.

Please also include the failing test output on the base commit and the passing result after the change to demonstrate that the regression test catches the missing validation.

**Mutation testing**

The reported score of 0.50 overstates the evidence for this change. In go-mutesting, `PASS` denotes a reported kill and `FAIL` denotes a survivor.

- **Mutant 0:** genuinely killed by the non-numeric input test, on an unchanged line.
- **Mutant 1:** nonviable because removing the branch body leaves `fmt` unused. The built-in runner counts the compilation failure as a kill because `go test` exits with status 1. This provides no evidence of test effectiveness.
- **Mutant 2:** survived and incorrectly rejects the valid port `1`.
- **Mutant 3:** survived and incorrectly rejects the valid port `65535`.

Both survivors change observable behavior under the stated range contract. The proposed endpoint cases should kill them.

Excluding the nonviable mutant, the effective whole-file score is **1/3 (33.3%)**, and the score for viable mutants on the changed lines is **0/2 (0%)**.

Please rerun mutation testing after adding the cases. Use `--exec` with a copy of `test-mutated-package.sh` that returns exit status 2 (skipped) for `[build failed]` and `[setup failed]`, preserving its mutation, test execution and restoration steps. Report the corrected counts for the changed lines and explain any remaining survivors individually.
