# Independent review

## Round 1 (range 6b000c9..HEAD)

Tests at HEAD pass (19 tests, OK). I checked F1-F3 by copying the source files from 6b000c9 into a scratch copy. The repo is unchanged.

**(1) Wrong results introduced by the commits or left in a class they fix**

- **Introduced by the commits:** none.
- **Left in the F1 class (slug has only lower-case letters and digits):**
  - Location: `textutil/text.py:15`. `ch.isalnum()` accepts non-ASCII characters, which the C1 rule excludes.
  - Severity: minor, because the docstring scopes `slugify` to an ASCII title. It is also not a regression. The results are identical at 6b000c9, apart from a trailing hyphen where one was present.
  - Inputs at HEAD, same result at 6b000c9: `slugify("x²")` gives `"x²"`, `slugify("٣ a")` gives `"٣-a"`, `slugify("Café")` gives `"café"`.
  - `slugify("İstanbul")` gives `"i-stanbul"`. `.lower()` adds a combining dot, which splits the word.
  - Neither the contract nor the tests cover non-ASCII input.

**(2) Proposals**

- Either use `ch.isascii() and ch.isalnum()` (or a `[a-z0-9]` check), or have the docstring and C1 say that non-ASCII letters are kept.
- Add a test that pins whichever choice is made.

**(3) Rule on all paths, and do the named tests fail without the fix?**

- F1: rule holds for ASCII input on every path. Without the fix, `test_trailing_punctuation_leaves_no_hyphen`, `test_trailing_run_of_punctuation_and_spaces` and `test_digits_are_kept` fail. The leading, inner-run and empty-slug tests pass either way.
- F2: rule holds on all paths. Without the fix, `test_line_exactly_width_is_kept` and `test_exact_width_in_the_middle_of_a_text` fail. The one-over and over-long-word tests pass either way (negative controls).
- F3: rule holds on all inputs. Without the fix, `test_partial_minute_rounds_up` and `test_one_word_over_a_minute_rounds_up` fail. The other tests are boundary controls.
- F4: docstring now says one "…", code appends `…`. No test covers it; acceptable for wording-only.

**(4) Places still deciding a property outside the claimed owner**

- None.

Disposition: the only finding is the proposal above, declined (ledger B1). No fix followed, so no further round.
