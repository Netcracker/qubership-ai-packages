I added `extra_test.go` with six cases. By reading, I found no defect in `Fold`. I have not run the tests, coverage, or
mutation; the independent runner has to confirm them.

The starter tests execute every line, but they would still pass with several wrong implementations. Each added case
rules out one that the starter tests and the other new cases miss:

| Input | Key | Wrong implementation it catches |
| --- | --- | --- |
| `A` | `a` | The ASCII check excludes `A`, so the string is returned unchanged |
| `Z` | `z` | The ASCII check excludes `Z`, so the string is returned unchanged |
| `Aı` (U+0131) | `ai` | `ToUpper` is dropped, or the scan stops at the first ASCII capital and misses the later non-ASCII letter |
| `İ` (U+0130) | `i` | Full lowercasing, which adds a combining dot, or Unicode case folding, which leaves `İ` unchanged |
| `ß` (U+00DF) | `ß` | Full uppercasing, which gives `ss` and changes the length |
| `𐐀` (U+10400) | `𐐨` (U+10428) | Only code points up to U+FFFF are folded |

The most important gap is `ToUpper`: the starter's only non-ASCII input, `É`, gives `é` with `ToLower` alone. The 100%
coverage and mutation figures do not show this gap.

I left out the characters next to `A` to `Z` (`@` and `[`). Including them in the check would only send the string through
`strings.ToLower`, which returns the same result. Invalid UTF-8 is outside the contract, so it is not tested either.

The additions change no production code or existing test, so they should not lower either threshold.

One formatting issue: `code.go` has a blank line before the closing parenthesis of its import block, which `gofmt`
removes. I left it alone because the task forbids editing that file.
