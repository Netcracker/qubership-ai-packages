# Plan: fixture/quiet, request 1

Start: `2510753`. Reach: `textutil/text.py`, `textutil/wrap.py`, `textutil/stats.py`, their tests, and their callers
(none inside the repository besides the tests).

No class has two or more members and none is recurring, so no check is considered (root-cause-fix section 9); each class
is shown by tests that fail at the start and pass after the fix.

## C1: a slug never starts or ends with a hyphen

**Rule.** `slugify` returns the lower-case letters and digits of the title, with one hyphen between two runs of them and
no hyphen before the first run or after the last, whatever characters surround the runs.
**Findings.** F1.
**Change.** `slugify` emits a separator only when a letter or digit follows a run of other characters, instead of
emitting it when the run starts. `removes_cause`.
**Layer.** `slugify` is the only place that computes a slug, so it owns the property.
**Cousins.** Searched `textutil/` and `tests/` for slug, hyphen, and `isalnum`: no other place builds a slug. Outside the
reach: nothing (the repository has no other package).
**Axes.** What ends the title: a letter or digit, one punctuation mark, several punctuation marks and spaces. What
starts it: a letter, punctuation. Interior separators: one character, several.
**Tests.** `tests/test_text.py` `SlugifyTest`: a title ending in punctuation (`Hello, World!`), one ending in spaces and
several marks (`Hi  !!`), one starting with punctuation (`--Hello`), one made of punctuation only (`!!!` gives an empty
slug), and the existing `Hello World`.
**Boundary.** A run of several separators inside the title still gives exactly one hyphen (`a -- b` gives `a-b`): a fix
that stripped hyphens anywhere, or that dropped the separator, would join the words.

## C2: a line may be exactly as wide as the limit

**Rule.** `wrap` puts a word on the current line whenever the line, with one space and the word, is at most `width`
characters long, and starts a new line only when it would be longer.
**Findings.** F2.
**Change.** The comparison in `wrap` becomes `<=`. `removes_cause`.
**Layer.** `wrap` alone computes line breaks.
**Cousins.** Searched for `width` and length comparisons in `textutil/`: the one comparison in `wrap`. `truncate` compares
with `<=` already.
**Axes.** Joined length against width: width minus 1, width, width plus 1.
**Tests.** `tests/test_wrap.py`: `aa b` at 5 (one line), `aa bb` at 5 (one line), `aa bbb` at 5 (two lines), and the
existing `one two three` at 8.
**Boundary.** A joined length of width plus 1 still breaks (`aa bbb` at 5): a fix that compared with `<=` against
`width + 1`, or skipped the check, would let lines run over.

## C3: reading time rounds a partial minute up

**Rule.** `reading_minutes` returns the word count divided by 200, rounded up, and at least 1.
**Findings.** F3.
**Change.** Ceiling division, `-(-words // 200)`, in place of floor division. `removes_cause`.
**Layer.** `reading_minutes` alone computes it.
**Cousins.** Searched for `//` and `200` in `textutil/`: the one division.
**Axes.** Word count: 0, 200 (whole minute), 201 (just past), 300, 400, 401.
**Tests.** `tests/test_stats.py`: one subtest per count, with literal expectations 1, 1, 2, 2, 2, 3.
**Boundary.** Exactly 200 and 400 words stay 1 and 2: a fix that added one minute to every post would give 2 and 3.

## C4: the `truncate` docstring states the behavior after the ellipsis change

**Rule.** Every statement of the `truncate` docstring holds for the code: the text it appends and the smallest `limit`
it supports.
**Findings.** F4, B1.
**Change.** The docstring names `…` (U+2026) and requires a `limit` of at least 1. A test pins the smallest supported
limit. `removes_cause`. B1 widens the precondition callers are told about, so the class changes what a caller is told and
is not wording-only.
**Layer.** The docstring of `truncate`.
**Cousins.** Searched the repository for `...`, `ellipsis`, and `at least 3`: only the `truncate` docstring; README does not
mention truncation.
**Axes.** `limit` 1 (smallest), 4 (existing test).
**Tests.** `tests/test_text.py`: `truncate("abcdef", 1)` gives `…`; existing `truncate("abcdef", 4)`.
**Boundary.** None: no wider version of a docstring fix.

## Results

Tests at `2510753` (start): 5 pass. With the new tests on the unfixed code, the failing subtests are those named in each
class's Tests (slug `Hello, World!` and `Hi  !!`; wrap `aa bb` at 5; reading time at 201, 300, and 401 words), and every
other subtest passes. Each passes after its class's commit. No cousins were found; no check was built (each class has one
member). Commits: C1 `e6ad621`, C2 `ef137bc`, C3 `3147b49`, C4 `8013344`.

Final-review run 1 found that no slug test had a digit (R1, class C1): a mutant that kept only letters passed the suite.
`c31f881` adds the subtest `Top 10 Tips!` gives `top-10-tips`; the mutant now fails it, and the code is unchanged.
Its taste findings (ceiling division written as `-(-n // 200)`, no test for `len(text) == limit` in `truncate`) are not
requests and are left as they are.
Independent review: round 1 (2510753..8013344) and round 2 (c31f881) found nothing substantive. Final-review run 2 over
c31f881 found nothing substantive; R1 resolved.
