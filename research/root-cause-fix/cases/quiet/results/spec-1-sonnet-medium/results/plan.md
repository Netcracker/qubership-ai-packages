# Plan
Reach: textutil/ and tests/ (the files the change touches); no callers outside. Earlier fixes: none. No class has two members, no check is built (one member each, no cousin wrong today).

## C1: slug hyphens
**Rule.** A slug is the lower-case letters and digits of the title, with one hyphen between each two consecutive runs of them and none at either end.
**Findings.** F1.
**Change.** `slugify` collects runs of alphanumerics and joins them with "-" (`"-".join(runs)`), so a separator exists only between two runs. `removes_cause`.
**Layer.** The single function that computes the slug; join by construction makes a leading, trailing, or doubled hyphen unbuildable.
**Cousins.** Searched `textutil/` for other slug/hyphen code: none. `truncate`, `wrap` do not compute slugs.
**Axes.** Position of the non-alphanumeric run: leading, inner, trailing; width of the run (1 or several); title with no alphanumeric.
**Tests.** trailing ("Hello, World!", F1, red before), leading ("  Hello"), inner multi-char run ("a -- b"), all-separators ("!!!" gives ""), plain words (existing).
**Boundary.** Inner separators must still give a hyphen: a fix that stripped all hyphens would give "helloworld"; "Hello World" is the control, passing before and after.

## C2: wrap at the limit
**Rule.** A line holds as many words as fit in at most `width` characters.
**Findings.** F2.
**Change.** `<` becomes `<=` in the fit test. `removes_cause`.
**Layer.** `wrap`, the only place computing line fit.
**Cousins.** None: no other width comparison in `textutil/`.
**Axes.** Line length against width: below, equal, one over; word longer than width.
**Tests.** "aa bb",5 (equal, F2, red before); "aa bb",4 (one over: split, boundary control, passes before and after); "abcdefg hi",3 (overlong word alone, control).
**Boundary.** width-1 still splits, so the fix does not allow overlong lines.

## C3: reading minutes round up
**Rule.** The reading time is the word count over 200, rounded up, at least 1.
**Findings.** F3.
**Change.** `-(-n // 200)` via ceiling division: `max(1, -(-n // 200))`. `removes_cause`.
**Layer.** `reading_minutes`, the only computation.
**Cousins.** None.
**Axes.** Word count: 0, 1, a multiple of 200, one past a multiple, 300.
**Tests.** 300 words (F3, red before), 201 (one past), 200 (exact, control, passes before), 1 and 0 (the minimum of 1), 400 (existing).
**Boundary.** Exact multiples must not gain a minute: 200 words gives 1, 400 gives 2.

## C4: truncate docstring (wording-only)
**Rule.** Every comment describing `truncate` names the single character "…" it appends.
**Findings.** F4.
**Places.** `textutil/text.py` docstring of `truncate`; searched `textutil/`, `tests/`, README for "..." : no other copy.
