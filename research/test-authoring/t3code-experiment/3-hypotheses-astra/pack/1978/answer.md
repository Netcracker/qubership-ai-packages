## Decision

Added `extra_test.go` alongside the unchanged `starter_test.go`.

Although `starter_test.go` (`"abc"`, `"Hi"`, `"É"`) already reaches 100% line coverage and kills 100% of CI's selected mutants, neither metric establishes that the contract is covered: several realistic bugs in `Fold` survive `starter_test.go`, and several required Unicode behaviors have no dedicated branch to mutate.

## Additional tests kept in `extra_test.go`

`TestFold` uses named `t.Run` subtests with literal inputs and expected values, reporting got before want (`Fold(%q) = %q, want %q`):

- **Empty string (`""` -> `""`)**: catches unguarded indexing of `s[0]`.
- **ASCII uppercase boundaries (`"A"` -> `"a"`, `"aZ"` -> `"az"`)**: `"A"` alone catches `'A' <= c` mutated to `'A' < c`; `"aZ"` with `'Z'` as the sole uppercase byte at the last position catches `c <= 'Z'` mutated to `c < 'Z'` as well as a loop that stops before `len(s)-1` or checks only `s[0]`.
- **ASCII non-letter neighbors on the uppercase path (`"@H[\x00\x7f"` -> `"@h[\x00\x7f"`)**: includes `'H'` so the lowercase step actually runs on `'@'` (`'A'-1`), `'['` (`'Z'+1`), `'\x00'`, and `'\x7f'` (`utf8.RuneSelf-1`), catching off-by-one ASCII lowercasing or bit-masking (`c | 0x20`).
- **Round-trip `toLower(toUpper(c))` (`"\u03c2"` -> `"\u03c3"`, `"\u0131"` -> `"i"`)**: `"É"` -> `"é"` passes even if `unicode.ToUpper` is removed (`return unicode.ToLower(r)`). Greek final sigma (`ς` -> `σ`) catches omitting `unicode.ToUpper` on a non-ASCII-to-non-ASCII fold; dotless `i` (`ı` -> `i`) catches both omitting `unicode.ToUpper` and substituting Unicode simple case folding (`unicode.SimpleFold`), and exercises a multi-byte rune shrinking to ASCII.
- **Simple one-to-one mapping vs. full case folding (`"\u00df"` -> `"\u00df"`, `"\u0130"` -> `"i"`)**: `"ß"` catches full uppercase expansion (`"SS"` -> `"ss"`) and verifies an unchanged non-ASCII lowercase rune; `"İ"` catches full lowercase expansion (`"i\u0307"`).
- **Titlecase `Lt` rune (`"\u01c5"` -> `"\u01c6"`)**: catches implementations that fold only `Lu` and `Ll` code points.
- **Supplementary-plane 4-byte UTF-8 rune (`"\U00010400"` -> `"\U00010428"`)**: catches UTF-16 `char`-unit or BMP-only (`uint16`) handling.
- **Mixed ASCII and non-ASCII (`"a\u0131"` -> `"ai"`, `"A\u0131Z"` -> `"aiz"`)**: `"a\u0131"` catches checking only `s[0] >= utf8.RuneSelf` or bypassing non-ASCII when `!upper`; `"A\u0131Z"` catches returning `strings.ToLower(s)` early on seeing `'A'`, slicing `s[i:]` on hitting non-ASCII, leaving the ASCII prefix unfolded, or failing to fold ASCII after a non-ASCII rune.

`TestFoldASCIIAgreesWithNonASCIIContext` checks the fast-path-vs-general-path relation across every ASCII byte `0x00..0x7f` (`Fold(s)+"\u00e9" == Fold(s+"\u00e9")`). It catches any single-byte discrepancy between the ASCII fast path and `strings.Map` while relying only on the contract's per-code-point concatenation property, so it remains green across refactorings.

## Issues found

1. **Doc comment overstates equivalence with Java's `String.equalsIgnoreCase` for supplementary code points**: `code.go` matches the contract's per-code-point rule (`unicode.ToLower(unicode.ToUpper(r))` with Go's Unicode simple case mappings) for all valid UTF-8 inputs. However, the comment's claim that two strings have equal keys *"exactly when Java's String.equalsIgnoreCase holds for them"* does not hold for supplementary-plane cased code points (`> U+FFFF`, such as `"\U00010400"` and `"\U00010428"`): Java's `String.equalsIgnoreCase` compares UTF-16 `char` code units and leaves surrogate pairs unfolded, whereas `Fold` folds by code point (matching the rest of the comment and the contract). Java and Go can also differ where their Unicode versions differ.
2. **Insufficient tests in `starter_test.go`**: Beyond leaving the contract cases above untested, `starter_test.go` leaves plausible code faults unkilled (removing `unicode.ToUpper`, `'A' < c`, `c < 'Z'`, or stopping the ASCII loop before the last byte) and uses an unnamed loop rather than named subtests. `starter_test.go` was left unchanged as requested.
