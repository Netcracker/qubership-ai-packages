# Plan (limit: none; every finding fixed; no checks: four one-member classes, each decided by one function)

## C1: slug form
**Rule.** A slug is its letters and digits in lower case joined by single hyphens, with no hyphen at either end.
**Findings.** F1.
**Change.** `slugify` strips trailing hyphens from its result. `removes_cause` (the one place that builds slugs).
**Layer.** The only function computing it.
**Cousins.** Searched textutil/ for other slug or separator code: none.
**Axes.** Title ends/starts with separators, runs of separators, no alphanumerics.
**Tests.** tests/test_text.py SlugifyTest.
**Boundary.** Inner hyphens stay single (a fix stripping all hyphens would break them).
**Check.** None: one member, one function.

## C2: wrap width
**Rule.** A line of at most width characters is not broken; one over is.
**Findings.** F2. **Change.** `<=` in `wrap`. `removes_cause`. **Layer.** The only function. **Cousins.** none in textutil/.
**Axes.** length = width-1, width, width+1, overlong word. **Tests.** tests/test_wrap.py. **Boundary.** width+1 still breaks. **Check.** None.

## C3: reading minutes
**Rule.** Reading time is the word count over 200, rounded up, at least 1.
**Findings.** F3. **Change.** ceiling division in `reading_minutes`. `removes_cause`. **Layer.** The only function. **Cousins.** none.
**Axes.** 0, 1, 200, 201, 300 words. **Tests.** tests/test_stats.py. **Boundary.** 200 words stays 1 minute. **Check.** None.

## C4: truncate docstring (no behavior change)
**Rule.** Every comment that describes truncate names the ellipsis character it appends.
**Findings.** F4. **Places.** truncate docstring; searched README and textutil/: no other mention.
