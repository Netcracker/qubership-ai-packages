# Plan: local fixture/quiet #1

Limit: none ("Fix every finding"). Nothing deferred. No intent questions open.
No class has two members or a triggered family, so no check is considered (section 9); four classes, each
single-file and without a check or cousin fix, so no waves.

## C1: the slug of a title

**Rule.** `slugify` returns the title's runs of letters and digits, lower-cased, joined by single hyphens, with no
hyphen at either end, whatever characters lie between, before, or after them.
**Findings.** F1.
**Change.** In `textutil/text.py` `slugify`, join the alphanumeric runs instead of emitting a hyphen per separator run,
so no separator can end the slug. `removes_cause`.
**Layer.** `slugify` is the only place that computes a slug.
**Cousins.** Searched `textutil/` and `tests/` for slug building and hyphen joining: none.
**Axes.** Separators at the start / between / at the end / none; single or repeated separators; title with no letters
or digits.
**Tests.** `tests/test_text.py` `SlugifyTest`: subTest table over those positions, including `"Hello, World!"`.
**Boundary.** A hyphen between two words stays: `"Hello, World!"` keeps `hello-world`, not `helloworld` (a fix that
dropped every hyphen would pass the trailing case).

## C2: when wrap breaks a line

**Rule.** `wrap` puts a word on the current line exactly when the line with a space and the word is at most `width`
characters long.
**Findings.** F2.
**Change.** `textutil/wrap.py`: compare with `<=`. `removes_cause`.
**Layer.** `wrap` is the only place that decides a line break.
**Cousins.** Searched `textutil/` for width/limit comparisons: `truncate` uses `len(text) <= limit`, already inclusive.
**Axes.** Joined line length width-1 / width / width+1; a single word longer than width.
**Tests.** `tests/test_wrap.py`: subTest table over those lengths.
**Boundary.** A line of width+1 still breaks (`wrap("aa bbb", 5)` gives two lines).

## C3: rounding of reading minutes

**Rule.** `reading_minutes` returns the word count divided by 200 rounded up, and at least 1.
**Findings.** F3.
**Change.** `textutil/stats.py`: ceiling division `-(-n // 200)`. `removes_cause`.
**Layer.** `reading_minutes` is the only place that computes reading time.
**Cousins.** Searched `textutil/` for `// ` and reading-time math: none.
**Axes.** Word count 0, 1, 199, 200, 201, 300, 400.
**Tests.** `tests/test_stats.py`: subTest table over those counts.
**Boundary.** Exactly 200 and 400 words stay 1 and 2 (a fix that always added 1 would break them).

## C4: the truncate docstring

**Rule.** Every comment that describes `truncate` states its behavior after the change: a cut text ends with the single
character `…`, and limit is at least 1.
**Findings.** F4.
**Places.** Reported: the docstring of `truncate`. Searched `textutil/`, `tests/`, and `README.md` for `"..."`,
"ellipsis", and "at least 3": only that docstring, which also states the old precondition "limit is at least 3" (now
`limit - 1` needs limit of at least 1).

## Results

C1 to C4 fixed as planned; no cousins found, no check built. Independent review (one round, fresh subagent): no
findings. Final-review: one substantive finding (B1, a test gap for C4's stated limit of 1 and the length-equals-limit
edge), fixed with `TruncateTest.test_length_against_limit`; a test-only fix, so final-review was not rerun.
