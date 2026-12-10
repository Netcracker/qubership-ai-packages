# Independent review, round 1 (range c367951..HEAD at ae3e895)

Wrong results introduced or left in the classes: none.

Proposals:
- P1 `textutil/text.py:4-11`: `truncate` does not enforce its limit precondition; `truncate("abc", 0)` gives `'ab…'`. Same at c367951. Raise `ValueError` or leave undefined.
- P2 `textutil/text.py:14-23`: `slugify` says "ASCII title" but `isalnum` is Unicode-aware; `slugify("Café ²x")` gives `'café-²x'`. Same at c367951.
- P3 `tests/test_text.py`: no `truncate` test for a text exactly `limit` long or for `limit == 1`.
- P4 `textutil/wrap.py`: `wrap("aa bb", 0)` gives one word per line; consistent with the long-word rule, leave it.

Fixed rows: F1, F2, F3 hold on every path in reach, and the named tests fail with the fixed file reverted (F1: trailing tests; F2: exact-width and three-word tests; F3: partial-minute and 201-word tests). F4 is docstring-only, so no test applies.
Other places that decide these properties: none.
