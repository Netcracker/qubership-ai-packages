# Plan

Start: 8f76e5f1de01ced95322f4677255ecb6df0f6cfe (2026-12-10). Reach: files changed by the request and their untouched callers. No earlier fix records.

## C1: slug separators
**Rule:** An ASCII title's slug contains lowercase letter and digit words joined by single hyphens, with no leading or trailing hyphen.
**Findings:** F1.
**Change:** Remove a final separator from the computed slug; removes_cause.
**Layer:** `slugify` is the sole owner.
**Cousins:** Searched slugify and separator computation in the request files and callers; no other owner or caller found.
**Axes:** Leading, internal, trailing, and only separators; letters and digits; repeated separators.
**Tests:** Trailing punctuation, leading and repeated separators, only separators, and unchanged ordinary words.
**Boundary:** An internal separator must remain.
**Results:** The sole owner is fixed in e89462b; no cousins found.

## C2: wrapping at the width
**Rule:** Adjacent words fit on a line when their joined length is at most the width; longer words remain whole.
**Findings:** F2.
**Change:** Include equality in the fit comparison; removes_cause.
**Layer:** `wrap` is the sole owner.
**Cousins:** Searched wrap and width comparisons in request files and callers; no other owner or caller found.
**Axes:** Joined length below, equal to, and above width; single word longer than width.
**Tests:** Each boundary and the long word, with the existing multi-line case.
**Boundary:** A joined line above the width still breaks.
**Results:** The sole owner is fixed in e386d48; no cousins found.

## C3: reading time
**Rule:** Reading time is the word count divided by 200, rounded up, with a minimum of one minute.
**Findings:** F3.
**Change:** Use integer ceiling division; removes_cause.
**Layer:** `reading_minutes` is the sole owner.
**Cousins:** Searched reading time and word count calculations in request files and callers; no other owner or caller found.
**Axes:** Empty, below, at, and above multiples of 200 words.
**Tests:** Zero, 199, 200, 201, 300, 400, and 401 words.
**Boundary:** Exact multiples do not gain an extra minute.
**Results:** The sole owner is fixed in 6b51990; no cousins found.

## C4: truncation documentation
**Rule:** The truncate docstring names the single ellipsis character used for cut text.
**Findings:** F4.
**Places:** Searched truncation and ellipsis references in the request and callers; the docstring is the only stale description.

## C5: boundary coverage
**Rule:** Tests cover empty inputs and documented boundaries and their neighbors.
**Findings:** F5, F6, F7.
**Change:** Add the missing cases to the public helper tests; removes_cause.
**Layer:** Existing unit tests own these assertions.
**Cousins:** Reviewed the helper tests and their input boundaries; the named gaps were found.
**Axes:** Empty strings; 399, 400, 401 words; minimum truncation limit and lengths at and above it.
**Tests:** Empty slug and wrap, 399 words, truncate empty, exact-length and longer text at limit 3.
**Boundary:** Existing nonempty and adjacent cases stay tested.
**Check:** No separate check: the missing test cases are explicit examples, and mechanically inferring semantic boundaries would need a separate specification.
**Results:** The empty-input and truncation controls pass on review-head and HEAD; 399 words and the existing regression cases fail on review-head and pass on HEAD.
