# Plan: fixture/quiet !1

Reach: the files the change touches (`textutil/text.py`, `textutil/wrap.py`, `textutil/stats.py`, their tests) and
the untouched callers of what it touches (none in the repository). No earlier fixes: no earlier run, and none of the
three functions holds a branch for particular inputs.

Repository tests: `python3 -m unittest discover -s tests -t .`; at the start, 5 tests run and all pass.

## C1: where `slugify` puts hyphens

**Rule.** The slug holds a hyphen only between two runs of letters and digits, one hyphen per run of other characters
between them; it never starts or ends with a hyphen.
**Findings.** F1.
**Change.** `slugify` records a pending separator when it meets a character that is not a letter or digit after at
least one letter or digit, and writes the hyphen only when the next letter or digit arrives. A trailing run therefore
writes nothing. `removes_cause`: the hyphen is decided where the next word starts, not where the separator run starts.
**Layer.** `slugify` is the only place that computes a slug, so it owns the property.
**Cousins.** Searched `textutil/`, `tests/`, and `README.md` for other code that emits `-` or builds a slug: none.
**Axes.** Position of the run of other characters (leading, between words, trailing) by its length (one, several);
plus a title made only of other characters.
**Tests.** `tests/test_text.py`, `SlugifyTest.test_hyphen_only_between_words`: one subtest per combination
(`"Hello, World!"`, `"Hello World..."`, `"--Hello World"`, `"Hello ,; World"`, `"!!!"`); the existing `test_words`
covers a single space between words.
**Boundary.** `"Hello ,; World"` still gets exactly one hyphen: a fix that stripped every hyphen, or dropped separators
altogether, would join the words into `helloworld`.
**Check.** None: the class has one member, a single decision in one function.
**Results.** On `review-head` the subtests for "Hello, World!" and "Hello World..." fail (`hello-world-`), the other
three pass; all pass after `7363e4e`.

## C2: when `wrap` adds a word to the current line

**Rule.** `wrap` adds a word to the current line whenever the line with one space and the word is at most `width`
characters long, and starts a new line otherwise.
**Findings.** F2, F8.
**Change.** The comparison in `wrap` becomes `length + 1 + len(word) <= width`. `removes_cause`.
**Layer.** `wrap` is the only place that decides line breaks.
**Cousins.** Searched for other width comparisons (`< width`, `width`) in `textutil/`: none.
**Axes.** Length of the joined line against `width`: one less, equal, one more; with two words and with three.
**Tests.** `tests/test_wrap.py`, `WrapTest.test_line_as_wide_as_width_is_kept`: subtests `wrap("aa bb", 6)`,
`wrap("aa bb", 5)`, `wrap("a b c", 5)` stay on one line, `wrap("aa bb", 4)` breaks. Added after final-review (F8):
`WrapTest.test_word_longer_than_width_gets_a_line_of_its_own` (`"a bbbbbb c"` and `"bbbbbb a c"` at width 5) and
`WrapTest.test_empty_text_gives_no_lines`, which cover the other paths through the same comparison.
**Boundary.** `wrap("aa bb", 4)` still breaks: a fix that allowed `width + 1` would keep it on one line.
**Check.** None: one member, one comparison.
**Results.** On `review-head` the subtests for `("aa bb", 5)` and `("a b c", 5)` fail; all pass after `ba0ede7`.

## C3: how `reading_minutes` rounds

**Rule.** `reading_minutes` returns the word count divided by 200, rounded up, and at least 1.
**Findings.** F3.
**Change.** Replace the floor division with ceiling division in integers: `-(-words // 200)`, kept inside `max(1, ...)`.
`removes_cause`.
**Layer.** `reading_minutes` is the only place that computes reading time.
**Cousins.** Searched `textutil/` for other `//` divisions: none.
**Axes.** Word count: 0, 1, 200, 201, 300, 400, 401.
**Tests.** `tests/test_stats.py`, `ReadingMinutesTest.test_partial_minute_rounds_up`: one subtest per count; the
existing `test_whole_minutes` covers 400.
**Boundary.** 200 and 400 words stay at 1 and 2: a fix that always added one minute would make them 2 and 3.
**Check.** None: one member, one expression.
**Results.** On `review-head` the subtests for 201, 300, and 401 words fail (1, 1, 2); all pass after `e26c78e`.

## C4: what the `truncate` docstring tells a caller

Moved from wording-only after independent review round 1 (F5): the docstring's precondition tells callers which limits
they may pass, so the class changes what a person is told.

**Rule.** The `truncate` docstring states the ending the function appends and the smallest limit for which the result
has at most `limit` characters.
**Findings.** F4, F5.
**Change.** `textutil/text.py:5`: `"..."` becomes `"…"` (U+2026), and "limit is at least 3", written for the
three-character ending, becomes "limit is at least 1". The code is unchanged. `removes_cause` (the stale text was the
cause).
**Layer.** The docstring of `truncate`, the only place that states the contract.
**Cousins.** Searched `textutil/`, `tests/`, and `README.md` for `...` and for the limit: no other copy.
**Axes.** `limit`: 0 (outside the stated domain: `truncate("hello", 0)` returns `hell…`), 1 (the new lower bound), 4
(covered by `test_long_text_cut`), at least the length (covered by `test_short_text_unchanged`).
**Tests.** `tests/test_text.py`, `TruncateTest.test_smallest_limit_keeps_only_the_ellipsis`: `truncate("abcdef", 1)`
returns `"…"`. It passes on `review-head` as well, because the code did not change; it backs the documented bound, and
fails on the three-character ending the old docstring described (`text[:limit - 3] + "..."` gives `abcd...`).
**Boundary.** `limit` 0 stays outside the stated domain.
