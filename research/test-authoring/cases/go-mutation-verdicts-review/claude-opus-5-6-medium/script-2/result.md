**The two surviving mutants aren't equivalent, and the test needs the boundary values (requesting changes).**

go-mutesting's verdicts are inverted: `failed` means no test failed on the mutant, so it survived. Both survivors change which ports `ParsePort` accepts:

- **Mutant 2, `n <= 1`:** rejects port 1, which the new check and its error message (`out of range 1-65535`) allow.
- **Mutant 3, `n >= 65535`:** rejects port 65535, which is also allowed.

They survive because the table has no boundary inputs. The only numeric ones are `8080` and `-1`. Nothing is above 65535 either, so deleting `|| n > 65535` would leave the test green.

Please add both limits and the value just outside each. They fit the existing table:

```go
{"lowest port", "1", 1, false},
{"highest port", "65535", 65535, false},
{"zero", "0", 0, true},
{"above the highest port", "65536", 0, true},
```

`1` fails on mutant 2 and `65535` fails on mutant 3. `65536` fails if the upper check is removed, and `0` fails if the lower check becomes `n < 0`. I worked these out from the diff and haven't run them.

**The 0.50 score also counts a mutant that was never tested.** Mutant 1 didn't compile (`"fmt" imported and not used`, `[build failed]`). `go test` exits 1 for a build failure as well as for a failing test, and the built-in runner reports both as `passed`. So this log shows one mutant killed (mutant 0, by the `-1` case), two survived, and one that says nothing about the test. It needs no extra test: the `-1` case already checks that an out-of-range value is rejected.

After adding the rows, please rerun and update the description:

- Pass `--exec` a copy of `test-mutated-package.sh` that exits 2 (`skipped`) when the `go test` output contains `[build failed]` or `[setup failed]`. Keep the script's other steps.
- Remove the "equivalent for our purposes" sentence, and report killed, survived and non-compiling mutants separately. I'd expect mutants 2 and 3 to be killed and mutant 1 to be skipped.
