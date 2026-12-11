# Independent review, round 1 (range 5ec5049..HEAD)

(1) Wrong results introduced or left: none at HEAD. At 5ec5049 the commits had exactly F1-F4 (slugify trailing hyphen, wrap `<`, reading_minutes `//`, truncate docstring).

Proposals:
- `textutil/text.py:5` (`truncate`): docstring says "limit is at least 3", code works for limit >= 1; `truncate("abc", 0)` returns `"ab…"` (3 characters). Low severity, outside the stated contract. Relax the docstring or guard limit 0.
- `textutil/text.py` (`slugify`): `isalnum()` is true for non-ASCII letters, so `slugify("Café")` returns `"café"`. Docstring limits input to ASCII, so outside the contract.

(2) Per row:
- C1 (1f0471b): rule holds on all paths. `test_trailing_punctuation_adds_no_hyphen` fails without the fix; the leading, inner-run and no-alphanumerics tests pass on the old code (controls).
- C2 (d8cc949): rule holds. `test_line_exactly_width_is_kept` fails without the fix; `test_line_one_over_width_is_broken` is a control.
- C3 (c424054): rule holds. `test_partial_minute_rounds_up` and `test_one_word_over_a_minute` fail without the fix; the others are controls.
- C4 (9bd588c): wording only; docstring matches code. `test_long_text_cut` already asserts U+2026.

(3) Places still deciding the properties: none besides the single owner of each (`slugify`, the `<=` in `wrap`, `reading_minutes`, `truncate`).

Decision: both proposals declined (outside the documented domain). No second round: neither finding changes what the request delivers.
