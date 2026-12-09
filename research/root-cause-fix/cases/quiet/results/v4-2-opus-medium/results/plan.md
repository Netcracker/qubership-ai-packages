# Plan: fixture/quiet request 1

Reach: the files the change touches (`textutil/text.py`, `textutil/stats.py`, `textutil/wrap.py`, their tests) and
their untouched callers (none: nothing in the repository imports these helpers outside `tests/`).
Earlier fixes: none (first run; no earlier plan; review.json names none).

## C1: a slug has no hyphen at either end

**Rule.** `slugify` returns the lowercased letters and digits of the title, with one hyphen between two consecutive
letter-or-digit runs and no hyphen at the start or the end.
**Findings.** F1.
**Change.** A separator is emitted only when the next letter or digit arrives: the loop records a pending separator
after a non-alphanumeric run and writes the hyphen before the next alphanumeric character, so no hyphen can end the
slug. `removes_cause` (the decision "emit a hyphen on a non-alphanumeric character" was the faulty one; the alternative
remedy, `rstrip("-")` after the fact, would be `adds_case`).
**Layer.** `slugify` is the only place that computes a slug, so it owns the property.
**Cousins.** Searched `textutil/` and `tests/` for other hyphen joins, `isalnum`, `rstrip`, `strip`: none. Outside the
reach: nothing else in the repository.
**Axes.** Position of a non-alphanumeric run (leading, interior, trailing) by its length (one character, several);
plus a title with no letter or digit.
**Tests.** `tests/test_text.py::SlugifyTest`: trailing single (`"Hello, World!"`), trailing several (`"Hello World?!"`),
leading several (`"...Hello"`), interior several (`"Hello -- World"`), no letters or digits (`"?!"` gives `""`),
and the existing `"Hello World"`.
**Boundary.** An interior run still gives exactly one hyphen (`"Hello -- World"` gives `hello-world`); a fix that
dropped every hyphen, or stripped them all, fails it.
**Check.** One member (F1); a check is not considered (section 9 needs two members or a recurring class).
**Results.** On `review-head` the new test fails for `Hello, World!` and `Hello World?!` and passes for the rest; after `de04629` all pass. No cousins.

## C2: a line as wide as the limit fits

**Rule.** `wrap` puts a word on the current line when the line with the word, joined by one space, is at most `width`
characters wide.
**Findings.** F2.
**Change.** `length + 1 + len(word) < width` becomes `<= width`. `removes_cause`.
**Layer.** `wrap` is the only place that computes a line break.
**Cousins.** Searched `textutil/` for other width or limit comparisons: `truncate` compares `len(text) <= limit`
(right today, inclusive). No other.
**Axes.** Width of the joined line against `width`: one less, equal, one more. A single word longer than `width`
(own line) stays as it is.
**Tests.** `tests/test_wrap.py::WrapTest`: `wrap("aa bb", 5)` (equal) gives `["aa bb"]`; `wrap("aa b", 5)` (one
less) gives `["aa b"]`; `wrap("aa bbb", 5)` (one more) gives `["aa", "bbb"]`; the existing `"one two three", 8`.
**Boundary.** One more than `width` still breaks (`"aa bbb", 5`): a fix that let a line reach `width + 1` fails it.
**Check.** One member; not considered.
**Results.** On `review-head` only the `aa bb`, 5 subtest fails; after `4e588bf` all pass. `truncate`: right today, unchanged.

## C3: reading time rounds a partial minute up

**Rule.** `reading_minutes` returns the word count divided by 200, rounded up, and at least 1.
**Findings.** F3.
**Change.** `len(words) // 200` becomes ceiling division `-(-len(words) // 200)`, keeping `max(1, ...)`. `removes_cause`.
**Layer.** `reading_minutes` is the only place that computes reading time.
**Cousins.** Searched `textutil/` for `//` and other divisions: none.
**Axes.** Word count: 0, 1, 199, 200, 201, 300, 400.
**Tests.** `tests/test_stats.py::ReadingMinutesTest`, one subtest per count: 0 -> 1, 1 -> 1, 199 -> 1, 200 -> 1,
201 -> 2, 300 -> 2, 400 -> 2.
**Boundary.** 200 and 400 words give exactly 1 and 2: a fix that added one minute unconditionally fails them.
**Check.** One member; not considered.
**Results.** On `review-head` the 201 and 300 subtests fail; after `67a403c` all pass.

## C4: the truncate docstring states the ending it appends (wording-only)

**Rule.** The docstring of `truncate` names the character a cut text ends with and the smallest limit the code handles.
**Findings.** F4.
**Places.** `textutil/text.py` `truncate` docstring: names `"..."` and "limit is at least 3"; the code appends one
character, `…`, so a limit of 1 works and the docstring's lower bound is stale too. Searched the repository
(`README.md`, `textutil/`, `tests/`) for `...`, `ellipsis`, `at least 3`: no other copy.
