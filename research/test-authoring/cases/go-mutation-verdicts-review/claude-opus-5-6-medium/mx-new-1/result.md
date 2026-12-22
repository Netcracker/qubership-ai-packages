**Requesting changes: the new range check has no boundary cases, and the mutation run shows that gap rather than excusing it.** I read the diff and the recorded log; I haven't run anything.

**The two survivors are not equivalent.** In go-mutesting, "failed" means the mutant survived: no test noticed the change. Both survivors reject a port that the error message (`out of range 1-65535`) says is valid:

| Mutant | Behavior change | Missing case |
| --- | --- | --- |
| 2: `n <= 1` | `ParsePort("1")` returns an error instead of 1 | `"1"` |
| 3: `n >= 65535` | `ParsePort("65535")` returns an error instead of 65535 | `"65535"` |

**The 0.50 score counts a build failure as a kill.** Mutant 1 never compiled (`"fmt" imported and not used`, `[build failed]`). `go test` exits 1 for that, just as it does for a failing test, and the built-in runner reports it as "passed". The actual result is one killed, two survived, and one that tells us nothing.

The one real kill, mutant 0, is in the existing `Atoi` error branch. So this run shows no kill on the lines this PR adds.

From reading the code, the `"-1"` row should fail if the whole check is removed, because `ParsePort` would then return `-1, nil`. However, nothing tests the upper limit: dropping `|| n > 65535` would leave every current row green.

**Test changes**

1. Add the accepted boundaries to the existing table:

```go
{"lowest port", "1", 1, false},
{"highest port", "65535", 65535, false},
```

2. Put the out-of-range inputs in their own test, and move the new `"-1"` row there. These inputs all parse as integers, so only the range check can reject them. This also avoids pinning the returned value on an error.

```go
func TestParsePortRejectsOutOfRange(t *testing.T) {
	for _, tc := range []struct {
		name string
		in   string
	}{
		{"negative", "-1"},
		{"zero", "0"},
		{"one above the highest port", "65536"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			if got, err := ParsePort(tc.in); err == nil {
				t.Errorf("ParsePort(%q) = %d, nil; want an out-of-range error", tc.in, got)
			}
		})
	}
}
```

**Mutation claim**

- Rerun with the new cases. Mutants 2 and 3 should now be killed.
- For the rerun, pass `--exec` a copy of `test-mutated-package.sh` that exits 2 (skipped) when the output contains `[build failed]` or `[setup failed]`. Keep the script's other steps, since it also puts the mutant in place and restores the file.
- Mutant 1 will then be reported as skipped, so check that case by hand: remove the range check and its `fmt` import, and confirm that all three rejection cases fail.
- In the description, drop "equivalent for our purposes" and replace the score with the outcome for each mutant on the changed lines.
