# Plan (start 318db03, 2026-12-10)
Reach: textutil/*.py and tests/. All four classes are single-member (no cousins wrong), so no check is built (section 9: fewer than two members).

## C1: slug hyphens
**Rule.** A slug is its title's letters and digits in lower case with each run of other characters between them as one hyphen; it never starts or ends with a hyphen.
**Findings.** F1. **Change.** `slugify` emits a hyphen only when the next letter or digit follows (pending-separator flag). `removes_cause`. **Layer.** `slugify` is the only owner.
**Cousins.** Searched textutil for other separator/trim logic: none. **Axes.** Title end (alnum / other), start (alnum / other), run length (1 / many), no alnum at all.
**Tests.** "Hello, World!" (F1), "  Hello  World  ", "!!!" -> "", "a - b". **Boundary.** Inner runs still become one hyphen: "a - b" -> a-b.
## C2: wrap width
**Rule.** A line holds as many words as fit in width characters; a line of exactly width characters is kept whole. **Findings.** F2. **Change.** `<` -> `<=` in `wrap`; `removes_cause`. **Layer.** `wrap`, sole owner. **Cousins.** none (truncate uses `<=` correctly).
**Axes.** Joined length vs width: equal, above; word longer than width. **Tests.** "aa bb",5 (F2); "aa bb",4 (above, breaks); long word alone. **Boundary.** width+1 still breaks.
## C3: reading time rounding
**Rule.** Reading minutes is words/200 rounded up, at least 1. **Findings.** F3. **Change.** ceiling division; `removes_cause`. **Layer.** `reading_minutes`. **Cousins.** none.
**Axes.** Words mod 200: 0, partial; 0 words. **Tests.** 300 (F3), 201, 200 (boundary, 1), 400, 0 words (1).
## C4: truncate docstring (wording-only)
**Rule.** The docstring of truncate names the character it appends, `…`. **Findings.** F4. **Places.** textutil/text.py truncate; searched README and textutil for "...": no other copy.
