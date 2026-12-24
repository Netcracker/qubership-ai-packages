**Test coverage:** Please exercise both ends of the inclusive range `1–65535`.

| Input | Expected value | Error expected |
|---|---:|---|
| `"0"` | 0 | Yes |
| `"1"` | 1 | No |
| `"65535"` | 65535 | No |
| `"65536"` | 0 | Yes |

Keep the existing cases, add the valid endpoints to the current table, and add named rejection subtests for the out-of-range inputs. The negative case catches removal of the lower-bound check. Removing the upper-bound check would currently go undetected.

**Mutation report:** The supplied output establishes the following results.

- Mutant 0 was genuinely killed by `TestParsePort/negative`.
- Mutant 1 failed to compile because `fmt` became unused. The built-in runner counts the build failure as `PASS`, providing no evidence of test effectiveness.
- Mutant 2 survived and incorrectly rejects the valid port `1`.
- Mutant 3 survived and incorrectly rejects the valid port `65535`.

Both survivors change observable behavior permitted by the inclusive range contract. They expose genuine test gaps.

Excluding the non-compiling mutant, the meaningful mutation score is **1/3 (33.3%)**, with two survivors.

Please extend the tests and rerun mutation testing on the changed file. Use `--exec` with a modified copy of `test-mutated-package.sh` that returns exit code 2 (skipped) for `[build failed]` or `[setup failed]`, preserving its mutation application and restoration steps. Update the PR description with the resulting verified verdicts.
