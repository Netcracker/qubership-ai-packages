I added `extra_test.go` with one table test of eight cases. `starter_test.go` meets both thresholds, but it leaves
parts of the contract unchecked. I have not run the tests, coverage, or mutation testing.

| Input | Key | Defect it catches |
| --- | --- | --- |
| `"Hς"` | `"hσ"` | Dropping `unicode.ToUpper`. The starter's `É` gives `é` with or without it, but `ς` reaches `σ` only through `Σ`. The leading `H` also catches a fast path that stops at the first ASCII capital. |
| `"İ"` (U+0130) | `"i"` | Using full lowercasing, which yields two code points, or `unicode.SimpleFold`, which does not relate `İ` to `i`. |
| `"ß"` | `"ß"` | Using full case mapping or folding, which expands it to two letters. |
| U+10400 | U+10428 | Mishandling code points outside the Basic Multilingual Plane. |
| `"A"`, `"Z"` | `"a"`, `"z"` | An off-by-one at either end of the ASCII capital range. They are separate inputs because one detected capital lowers the whole string. |
| ``"@[`{"`` | unchanged | Changing the characters next to the ASCII letter ranges. |
| `""` | `""` | Mishandling empty input. |

From reading the code, I found no contract violation in `Fold`, and I expect all eight cases to pass. The new cases
only add assertions, so they cannot lower the coverage or the mutation score.

- Invalid UTF-8 is outside the contract, so it is not tested. `strings.Map` would replace each invalid byte with
  U+FFFD, so different invalid strings could share a key.
- The import block in `code.go` has a stray blank line before the closing parenthesis, which `gofmt` would remove. I
  left it unchanged.
