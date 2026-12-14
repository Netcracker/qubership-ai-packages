# Plan, request 1

## C1: slug shape
**Rule.** A slug holds the lower-case letters and digits of the title joined by single hyphens, with no hyphen at either end.
**Findings.** F1.
**Change.** `slugify` strips trailing hyphens from its result (`rstrip("-")`); the leading end is already guarded by `out and`. `removes_cause`.
**Layer.** `slugify` is the only function that computes a slug.
**Cousins.** Searched `textutil/` and `tests/` for hyphen handling and other slug builders: none. `truncate`, `wrap`, `reading_minutes` do not build slugs.
**Axes.** Title ends with letter/digit or with punctuation or space; starts with punctuation; all punctuation.
**Tests.** `tests/test_text.py`: trailing punctuation, trailing space, leading punctuation, only punctuation, ends with a digit.
**Boundary.** An interior run of punctuation stays one hyphen (`a, b` -> `a-b`): a fix that stripped all hyphens would break it.

## C2: wrap limit comparison
**Rule.** A line of words is at most `width` characters, so words join a line while the joined length is `<= width`.
**Findings.** F2.
**Change.** `<` becomes `<=` in `wrap`. `removes_cause`.
**Layer.** `wrap` is the only place that decides line width.
**Cousins.** `truncate` uses `<=` already (right). No other width decision.
**Axes.** Joined length below, at, and one over width; a word longer than width.
**Tests.** `tests/test_wrap.py`.
**Boundary.** Joined length width+1 still breaks; an overlong word keeps its own line.

## C3: reading time rounding
**Rule.** Reading minutes is the word count over 200 rounded up, and at least 1.
**Findings.** F3.
**Change.** `max(1, -(-words // 200))`. `removes_cause`.
**Layer.** `reading_minutes` is the only place.
**Cousins.** None found in `textutil/`.
**Axes.** Words: 0, 1, 200, 201, 300, 400, 401.
**Tests.** `tests/test_stats.py`.
**Boundary.** Exactly 200 and 400 words stay 1 and 2.

## C4: truncate docstring (wording-only)
**Rule.** Every comment that describes `truncate` names the single character `…` it appends.
**Findings.** F4.
**Places.** `textutil/text.py` docstring. Searched the repository for `"..."` and `ellipsis`: README has no mention; no other copy.
