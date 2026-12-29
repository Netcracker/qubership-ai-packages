## Decision

Added `extra_test.go` while leaving `starter_test.go` and `code.go` unchanged.

Even though `starter_test.go` reaches 100% line coverage and kills CI's selected mutants, its three inputs (`"abc"`, `"Hi"`, `"É"`) leave the core contract and several defect classes untested:

1. **`ToLower(ToUpper(r))` vs. `ToLower(r)`**: For `"É"`, `unicode.ToUpper` is a no-op, so dropping `unicode.ToUpper` (or replacing `Fold` with `strings.ToLower`) still passes `starter_test.go`. Characters where `ToUpper` changes the final result (`ς` -> `σ`, `ı` -> `i`, `ſ` -> `s`, `µ` -> `μ`, `ϐ` -> `β`, `ẛ` -> `ṡ`) are untested.
2. **Simple 1-to-1 mappings vs. full case folding and `strings.EqualFold`**: `"É"` does not distinguish simple 1-to-1 `ToLower(ToUpper(r))` from full case folding (`ß`/`ẞ` -> `"ss"`, `İ` -> `"i\u0307"`, `ﬁ` -> `"fi"`) or from `strings.EqualFold` (which does not equate `ı` or `İ` with `i`).
3. **ASCII boundaries and empty input**: `starter_test.go` never tests `""`, `'A'`, `'Z'`, adjacent non-letters (`'@'`, `'['`, `` '`' ``, `'{'`), or extreme ASCII bytes (`0x00`, `0x7f`). Off-by-one bounds such as `'A' < c` or `c < 'Z'` pass `starter_test.go`.
4. **Loop bounds and mixed ASCII/non-ASCII positions**: Both `"Hi"` and `"É"` trigger their branches at index `0`. Off-by-one loop bounds (`i < len(s)-1`) and bugs in mixed strings (such as failing to lowercase an ASCII prefix or suffix when falling back to `strings.Map`) pass `starter_test.go`.
5. **Other Unicode categories and invariants**: UTF-8 byte-length shrinking (`İ`, `ı`, `ſ`, `K`, `Å`) and growth (`Ⱥ` U+023A -> `ⱥ` U+2C65), titlecase (`Lt`) letters (`Ǆ`/`ǅ`/`ǆ`), supplementary (non-BMP) cased code points (`U+10400` -> `U+10428`), caseless/combining sequences (no normalization), equivalence classes, code-point count preservation, UTF-8 validity, and idempotence (`Fold(Fold(s)) == Fold(s)`).

`extra_test.go` adds:
- `TestFoldCases`: concrete table-driven cases covering all of the above, asserting exact output, UTF-8 validity, rune-count preservation, and idempotence.
- `TestFoldEquivalenceAndDistinctness`: verifies key equivalence across case families and distinctness from multi-rune full-folding/normalization forms.
- `TestFoldAllASCII`: checks every byte `0x00..0x7f` standalone, prefixed, and suffixed against ASCII lowering and `unicode.ToLower(unicode.ToUpper(r))`.
- `TestFoldAllUnicodeCasedRunes`: checks every valid Unicode code point with a simple upper or lower mapping against Go's `unicode.ToLower(unicode.ToUpper(r))`.

## Issues Found

1. **Contract compliance (`code.go`)**: No functional defect against the contract. For every valid UTF-8 string, the ASCII fast path and `strings.Map` fallback agree with mapping each code point via `unicode.ToLower(unicode.ToUpper(r))`.
2. **Doc comment mismatch with Java's `String.equalsIgnoreCase`**: The `Fold` comment states that two strings have equal keys *exactly when* Java's `String.equalsIgnoreCase` holds for them, and then defines the key per code point (`toLowerCase(toUpperCase(c))`). Those statements agree on BMP characters (for matching Unicode versions), but diverge on supplementary (non-BMP) cased code points such as Deseret `U+10400`/`U+10428`: Java's `String.equalsIgnoreCase` operates on UTF-16 `char` code units and does not fold surrogate pairs, whereas `Fold` folds by Unicode code point. Go's bundled Unicode version can also differ from a given JDK's Unicode version.
3. **Minor formatting**: `code.go` contains an extra blank line inside its `import` block before `)` (not `gofmt`-formatted).
