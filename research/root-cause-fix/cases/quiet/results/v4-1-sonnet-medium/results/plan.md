# Plan (request 1, start 2510753)
All four classes are single-member; no cousins found by searching textutil/ (no other slug, wrap, minute or ellipsis code). No check is built: each class has one member and the fix is the only place that computes the property.

## C1: slug hyphens
**Rule.** A slug has hyphens only between letters or digits: never at its start or end, never doubled.
**Findings.** F1.
**Change.** `slugify` adds a pending separator and emits one hyphen only before the next letter or digit. `removes_cause`.
**Layer.** The only function that computes slugs.
**Cousins.** Searched textutil/ for `isalnum` and "-": none else.
**Axes.** Title start, middle, end by punctuation/space/none; empty and punctuation-only titles.
**Tests.** tests/test_text.py SlugifyTest: trailing, leading, doubled, punctuation-only, empty.
**Boundary.** Inner punctuation still gives one hyphen ("Hello, World" -> hello-world); a fix that stripped all hyphens would break it.
**Check.** None: one member.

## C2: wrap width
**Rule.** A line of words is at most `width` characters long, and a line exactly `width` long is kept whole.
**Findings.** F2.
**Change.** `<` becomes `<=` in `wrap`. `removes_cause`.
**Layer.** Only function that decides line breaks.
**Cousins.** None.
**Axes.** Joined length below, equal to, above width; a word longer than width.
**Tests.** tests/test_wrap.py: equal, one over, long word.
**Boundary.** One over width still breaks.
**Check.** None: one member.

## C3: reading minutes
**Rule.** Reading minutes is words/200 rounded up, at least 1.
**Findings.** F3.
**Change.** Ceiling division `-(-n // 200)`. `removes_cause`.
**Layer.** Only function that computes it.
**Cousins.** None.
**Axes.** 0, 1, 199, 200, 201, 300, 400 words.
**Tests.** tests/test_stats.py table of those counts.
**Boundary.** 200 words stays 1, 400 stays 2 (existing test).
**Check.** None: one member.

## C4 (wording-only): truncate docstring
**Rule.** The docstring of `truncate` states the single character `…` it appends and the limit that follows from it.
**Findings.** F4.
**Places.** textutil/text.py `truncate`; searched README and textutil/ for "..." : only that docstring. The "limit is at least 3" clause came from the three-dot ending and becomes "at least 1".
