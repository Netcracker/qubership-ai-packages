# Plan (request 1, start 5ec5049)

## C1: slug ends with a hyphen
**Rule.** A slug has no leading or trailing hyphen and no run of hyphens: hyphens appear only between alphanumeric characters.
**Findings.** F1.
**Change.** `slugify` emits a separator only when the next alphanumeric character arrives (pending-separator flag), so a trailing run emits nothing. `removes_cause`.
**Layer.** `slugify` is the only place that computes slugs.
**Cousins.** Searched the package for other slug or separator code: none. Leading hyphen and all-punctuation titles are already right (`out and`).
**Axes.** Position of non-alphanumeric run: leading, inner, trailing; title with no alphanumerics.
**Tests.** trailing ("Hello, World!"), leading ("  Hello"), inner run ("a -- b"), no alphanumerics ("!!!" -> ""), control: inner hyphen kept.
**Boundary.** A fix that stripped all hyphens would break "hello-world"; the inner-run test is the control.
**Check.** None: one member, one function.

## C2: line exactly width is broken
**Rule.** A line of words may be up to and including `width` characters.
**Findings.** F2.
**Change.** `<` to `<=` in `wrap`. `removes_cause`.
**Layer.** `wrap` is the only place. **Cousins.** None (`truncate` already uses `<=`).
**Axes.** Joined length vs width: below, equal, above; a single word longer than width.
**Tests.** equal ("aa bb", 5), below, one over ("aa bb", 4) as control, long word alone.
**Boundary.** width-1 must still break.
**Check.** None.

## C3: partial minute rounded down
**Rule.** reading_minutes is ceil(words/200), at least 1.
**Findings.** F3.
**Change.** Ceiling division. `removes_cause`. **Layer.** `reading_minutes` only. **Cousins.** None.
**Axes.** words mod 200: 0 words, exact multiple, one over, partial under one minute.
**Tests.** 300 -> 2, 200 -> 1 (control), 201 -> 2, 1 -> 1, 0 -> 1.
**Check.** None.

## C4 (wording-only): truncate docstring
**Rule.** The docstring of every function states the behavior after the fix.
**Findings.** F4.
**Places.** `truncate` docstring in textutil/text.py; searched README and package for "...": no other copy.
