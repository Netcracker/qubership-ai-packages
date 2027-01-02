## Decision

Added `extra_test.go` beside `code.go` and `starter_test.go`, leaving `starter_test.go` unchanged and preserving 100% coverage and 100% killed mutants.

Although `starter_test.go` already reaches 100% line coverage and kills CI's selected mutants, its three cases (`"abc"`, `"Hi"`, `"É"`) do not establish the contract. Coverage does not prove assertions can fail on defects, and the selected mutants miss major specification gaps—most notably, replacing `Fold` with `strings.ToLower(s)` passes every case in `starter_test.go`.

### Tests added in `extra_test.go`

- **`TestFold`** (subtests per partition and boundary from the specification):
  - **Empty input and ASCII boundaries**: `""`, `"A"`, `"Z"`, `"@"`, `"["`, `"\x00"`, `"\x7f"`, `"aZ"`, and ``"@A[a`z{09"``. These catch empty-input indexing errors, off-by-one bounds (`'A' < c`, `c < 'Z'`, or shifting neighbors `'@'`/`'['`), loop-bound bugs (`i < len(s)-1` or checking only `s[0]`), and corruption of non-letters on the uppercase ASCII path.
  - **Two-step `toLowerCase(toUpperCase(c))` mappings**: Greek final sigma `"\u03c2"` -> `"\u03c3"` (alongside `"\u03a3"` -> `"\u03c3"`), Latin long s `"\u017f"` -> `"s"`, micro sign `"\u00b5"` -> `"\u03bc"`, and dotless small i `"\u0131"` -> `"i"`. Each fails if `unicode.ToUpper` is omitted (`strings.ToLower` / `unicode.ToLower` alone), and `"\u0131"` also distinguishes `Fold` from `unicode.SimpleFold` / `strings.EqualFold`.
  - **Simple one-to-one mapping vs full case folding and titlecase**: `"\u00df"` (`ß`) stays `"\u00df"` (no 1-to-2 expansion to `"ss"`), `"\u1e9e"` (`ẞ`) -> `"\u00df"`, `"\u0130"` (`İ`) -> `"i"` (neither `"i\u0307"` nor unmapped `"\u0130"`), `"\u212a"` (`K`) -> `"k"`, and titlecase `"\u01c5"` (`ǅ`) -> `"\u01c6"` (`ǆ`).
  - **Non-ASCII boundary and non-cased multibyte UTF-8**: `"\u0080"` (`utf8.RuneSelf`), plus `"日\ufffd😀"` (3-byte CJK, valid UTF-8 replacement character `U+FFFD`, and 4-byte emoji).
  - **Mixed ASCII and non-ASCII interactions**: `"A\u00e9"`, `"a\u00c9"`, and `"\u00e9A"`. These catch checking only `s[0] >= utf8.RuneSelf`, slicing from the first non-ASCII byte without folding an uppercase ASCII prefix, or stopping after non-ASCII bytes.
- **`TestFoldSupplementaryCasedRuneFoldsToLowercase`**: tests a 4-byte supplementary cased code point (`"\U00010400"` -> `"\U00010428"`), catching BMP-only (`r <= 0xFFFF`) folding while explaining the expectation in the failure message.
- **`TestFoldASCIIFastPathMatchesGeneralPath`**: compares the ASCII fast path (`Fold(b)`) against the general `strings.Map` path (`Fold(b + "日")`) across all 128 ASCII bytes (`0x00..0x7f`), establishing that the fast path agrees with the general path for every ASCII byte.

## Issues found

1. **Comment discrepancy on supplementary code points (`> U+FFFF`)**: The doc comment on `Fold` states both that two strings produce equal keys "exactly when Java's `String.equalsIgnoreCase` holds for them" and that "each code point c becomes `toLowerCase(toUpperCase(c))`, with Unicode's simple, one-to-one case mappings". Those two claims diverge above `U+FFFF`: Java's `String.equalsIgnoreCase` compares UTF-16 `char` code units rather than Unicode code points, so surrogate pairs for supplementary cased characters (such as Deseret `U+10400` and `U+10428`) are not folded by Java, whereas `Fold` follows its per-code-point rule and folds `"\U00010400"` to `"\U00010428"`. Either the comment should be narrowed to note this difference, or `Fold` should restrict folding to BMP code points if exact Java UTF-16 behavior is required.
2. **Implementation correctness under the per-code-point contract**: No functional defect was found in `code.go` for valid UTF-8 inputs under Go's Unicode simple case mappings; the ASCII fast path matches `unicode.ToLower(unicode.ToUpper(r))` for all 128 ASCII bytes, and the non-ASCII branch maps the full input string `s`.
3. **Minor style notes**: `code.go` has a stray blank line at the end of its `import` block, and `starter_test.go` runs its three rows in a single unnamed loop without `t.Run` subtests.
