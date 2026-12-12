# Final review

## Run 1 (fresh general-purpose subagent, `review-base..eb72345`)

# Final review: `review-base..HEAD` (commits e3bbf88, b861d8e, eb72345)

**Inputs:** the task statement and ledger in `review-task.md`, the three commit messages, and the full diff. I also used `results/tests-before.txt` and `results/independent-review.md` from the working directory. `scripts/comment-drift.py` printed nothing because it only parses Java, Kotlin, Groovy and Scala, so I sorted the members by hand:
- `truncate`: comment changed.
- `slugify`, `wrap`, `reading_minutes`, and the docstrings of the `stats` and `wrap` modules: comment added.

This form has not been run on this change before, so there is no table of earlier findings. Loaded per the skill: `test-authoring`, `pythondoc-authoring`, `english-developer-style`. I cite their rules by name rather than section.

**Result:** suite at HEAD runs 11 tests, all OK. Three substantive findings: one misleading docstring and two missing test cases.

## Item 1: comments consistent with the code and with each other

**Finding S1 (substantive), `textutil/text.py:12`.** The `slugify` docstring reads: "Return the URL slug of an ASCII title: its letters and digits in lower case, words joined by single hyphens."
- It defines the result through "words" but never says what a word is. A reader who takes words to be separated by spaces will predict the wrong output:
  - `slugify("don't")` returns `don-t`, not `dont`.
  - `slugify("Hello--World")` returns `hello-world`, not `helloworld`.
- It does not mention two outcomes that F1 and the tests now pin: the slug never starts or ends with a hyphen, and `"!!!"` gives `""`. The test `test_slug_has_no_hyphen_at_either_end` covers both.
- This is the doc-comment checklist failure where a reader cannot classify a case the text leaves out.
- **Request:** state the rule instead of "words", for example: "...its letters and digits in lower case, each run of other characters between two of them replaced by one hyphen; a title with no letter or digit gives an empty slug."

The other docstrings check out:
- `truncate` (`text.py:5`): "…" (U+2026), `limit - 1` and "at least 1" all match the body.
- `wrap`: both sentences hold, including the long-word sentence.
- `reading_minutes`: "rounded up, at least 1" matches `max(1, -(-n // 200))`.
- No docstring narrates the change. The "no longer" in commit b861d8e is in the commit message, not a comment.
- The change coins no term: "slug", "ellipsis" and "width" all have a source.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| Slug: letters and digits in lower case, words joined by hyphens | `SlugifyTest.test_words` |
| Slug: no hyphen at either end (commit b861d8e, F1) | `test_slug_has_no_hyphen_at_either_end`, subtests `Hello, World!`, `Hello World...`, `...Hello` |
| Wrap: breaks between words | `WrapTest.test_breaks_between_words` |
| Wrap: keeps a line exactly `width` long (F2) | `test_line_is_broken_only_when_wider_than_width` (width=5) |
| Wrap: a word longer than width gets its own line (docstring) | `test_word_longer_than_width_gets_its_own_line` |
| Reading time: 200 words a minute, rounded up, at least 1 (F3) | `test_partial_minute_is_rounded_up` (0, 1, 199, 200, 201, 300) and `test_whole_minutes` (400) |
| Truncate ends with a single "…" | `TruncateTest.test_long_text_cut` |
| Truncate handles a limit of 1 (B1) | `test_limit_of_one_leaves_only_the_ellipsis` |
| Truncate keeps a text exactly `limit` long (R1) | `test_text_exactly_limit_long_unchanged` |

- No command line was added or edited. The README's test command is unchanged and runs as written.
- No hunk lies outside the claimed scope. The truncate change in e3bbf88 is not named in its commit message, but the task statement claims it.

## Item 3: boundaries, partitions, and the negative control

- **Finding S2 (substantive), `tests/test_text.py:24-31`.** The slug cases cover these positions and lengths of a non-alphanumeric run:
  - leading, several characters: `...Hello`
  - inner, one character: `Hello World`
  - inner, several characters: `Hello, World!` and `Hello  --  World`
  - trailing, one character: `Hello, World!`
  - trailing, several characters: `Hello World...`

  No case has a leading run of one character. **Request:** add `("!Hello", "hello")`. The code is correct here (I checked it returns `hello`); only the test is missing.
- **Finding S3 (substantive), `tests/test_text.py` and `tests/test_wrap.py`.** No test passes the empty string to `slugify` or to `wrap`. **Request:** add `slugify("") == ""` and `wrap("", 5) == []`. For `reading_minutes`, the 0-word subtest already passes `" ".join([]) == ""`, so its empty input is covered.
- **Controls are present** for the other boundaries:
  - wrap: widths 4, 5 and 6 around a joined length of 5.
  - reading time: 199, 200 and 201 words.
  - truncate: lengths below, equal to and above the limit.
- **Pre-existing state:** none. These are pure functions with no persisted state.

## Item 3a: level, placement, and the environment

None. Every test is an in-process unittest at the function level. `SlugifyTest` sits beside `TruncateTest` in `tests/test_text.py`, and the new modules got their own test files next to it. No optional prerequisites are involved.

## Item 4: names by content, not by position

None. Test names describe their content, and the subtest ids are `title=`, `width=` and `words=`, not indexes.

## Item 5: the failure report

None. Every check is `assertEqual`, which prints both operands, inside a `subTest` keyed by its input.

## Item 6: what the writer says it verified

The red run is stated in `results/tests-before.txt`: the HEAD tests run against the `review-head` code fail 5 subtests.
- words=201 and words=300
- slug titles `Hello, World!` and `Hello World...`
- width=5

R1's mutation verdict is in `results/independent-review.md`, Round 2: changing `<=` to `<` makes one test fail. B1's test also passes on the `review-head` code, as expected, because only that docstring was stale. Both files are in the working directory but not committed.

## Item 7: siblings of the change

None.
- `git grep` finds no callers of `truncate`, `slugify`, `wrap` or `reading_minutes` outside the tests, and no other `"..."` literal and no other 200-words rate.
- `textutil/__init__.py` is empty, so it has no export list to update.
- The README states nothing about these helpers.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| S1: the `slugify` docstring defines the result through undefined "words" and omits the no-hyphen-at-ends and empty-slug outcomes | Substantive | `textutil/text.py:12` | 1 |
| S2: no slug case has a leading run of one character | Substantive | `tests/test_text.py:24` | 3 |
| S3: no test passes the empty string to `slugify` or `wrap` | Substantive | `tests/test_text.py`, `tests/test_wrap.py` | 3 |

There are no taste or churn findings.

## A. Ledger rows

| Row | Status | Evidence |
| --- | --- | --- |
| F1 | Fixed | Hunk `text.py:19` (`.rstrip("-")`); test `test_slug_has_no_hyphen_at_either_end`, red on `review-head` |
| F2 | Fixed | Hunk `wrap.py:11` (`<` to `<=`); test `test_line_is_broken_only_when_wider_than_width` (width=5 red on `review-head`) |
| F3 | Fixed | Hunk `stats.py:6` (ceiling division); test `test_partial_minute_is_rounded_up` (201 and 300 red on `review-head`) |
| F4 | Fixed | Hunk `text.py:5`: the docstring names "…" (U+2026) |
| B1 | Fixed | Hunk `text.py:5` ("limit is at least 1"); `test_limit_of_one_leaves_only_the_ellipsis` pins it |
| R1 | Fixed | `test_text_exactly_limit_long_unchanged`; mutation verdict recorded |
| R2 | Disputed with checkable evidence | The docstring's "limit is at least 1"; the base had the same out-of-contract behavior: `truncate("abcdef", 2)` gave `abcde...` under "at least 3" |
| R3 | Disputed with checkable evidence | The docstring scopes input to "an ASCII title" (`text.py:12`); the reviewer accepted it |

Every row has one of the four answers, so A adds no finding.

## B. Classes

**C1 (slug rule).**
- Does anything outside `slugify` still decide the property? No. No other code builds slugs, and it has no callers.
- Do the tests cover the combinations? No, two are missing:
  - leading run of one character: finding S2.
  - the empty title, the other title with no letter or digit: finding S3.
- `!!!` already covers a title of only other characters.

The class rule is also not stated in the layer's docstring: finding S1.

**C2 (wrap fit rule).**
- Does anything outside `wrap` still decide the property? No. `wrap.py:11` is the only fit check, and there are no callers.
- Do the tests cover the combinations? Yes:
  - joined length 5 against widths 4, 5 and 6 (`test_line_is_broken_only_when_wider_than_width`).
  - a word longer than width (`test_word_longer_than_width_gets_its_own_line`).

**C3 (reading time).**
- Does anything outside `reading_minutes` still decide the property? No. No other place divides by 200.
- Do the tests cover the combinations? Yes. 0, 1, 199, 200, 201 and 300 words are in `test_partial_minute_is_rounded_up`, and 400 is in `test_whole_minutes`.

## Run 2 (fresh general-purpose subagent, `review-base..a727899`)

# Final review: `review-base..HEAD` (Run 2; commits e3bbf88, b861d8e, eb72345, a727899)

The change is clean: no substantive, taste or churn findings. All three Run 1 findings (S1–S3) are fixed in a727899, every ledger row has one of the four answers, and C1, C2 and C3 are each decided only in their named layer, with tests that cover every listed combination.

**Inputs.** I read `review-task.md` (the task statement and ledger), the four commit messages, the whole diff, and the Run 1 section of `results/final-review.md`. The suite at HEAD runs 12 tests, all OK. I ran `comment-drift.py review-base HEAD` and it printed nothing, because it only parses Java and its relatives. I sorted the members by hand:
- `truncate`: comment changed.
- `slugify`: comment added; its docstring changed again in a727899.
- `wrap`, `reading_minutes`, and the docstrings of the `stats` and `wrap` modules: comment added.

Since Run 1 (`eb72345..HEAD`), only `textutil/text.py`, `tests/test_text.py` and `tests/test_wrap.py` changed.

## Previous report

| Run 1 finding | Verdict | Evidence |
| --- | --- | --- |
| S1: the `slugify` docstring relied on undefined "words" and left out the empty slug | Holds (fixed) | `text.py:12-16` now says "each run of other characters between two of them becomes one hyphen" and "A title with no letter or digit gives an empty slug." The defect has not moved to a new sentence. |
| S2: no slug case had a leading run of one character | Holds (fixed) | Subtest `("!Hello", "hello")` at `tests/test_text.py:29` |
| S3: no test passed the empty string to `slugify` or `wrap` | Holds (fixed) | Subtest `("", "")` at `tests/test_text.py:32`; `WrapTest.test_empty_text_gives_no_lines` at `tests/test_wrap.py:19` |

## Item 1: comments consistent with the code and with each other

None.
- **`slugify` docstring (`text.py:12-16`).** The first sentence stands alone. The rule matches the body:
  - only letters and digits are kept, in lower case;
  - an inner run becomes one hyphen (the `out[-1] != "-"` check);
  - no leading hyphen (the `out and` guard);
  - no trailing hyphen (`rstrip("-")`).

  The empty-slug sentence matches the `"!!!"` and `""` cases. Because only runs *between* two letters or digits become hyphens, a reader can tell what happens to a run at either end.
- **The other docstrings** (`truncate`, `wrap`, `reading_minutes`) are unchanged since Run 1 and still match their bodies.
- **Narration:** none in any comment. The "no longer" in b861d8e is in a commit message.
- **Coined terms:** none. "slug", "run", "ellipsis" and "width" are ordinary words or parameter names.

## Item 2: claimed cases covered

Every case in Run 1's table is still covered. a727899 adds two claims, both covered:

| Claimed case | Test |
| --- | --- |
| Leading run of one character (a727899) | `SlugifyTest.test_slug_has_no_hyphen_at_either_end`, subtest `title='!Hello'` |
| Empty input to `slugify` and `wrap` (a727899) | subtest `title=''`; `WrapTest.test_empty_text_gives_no_lines` |
| Title with no letter or digit gives an empty slug (docstring) | subtests `title='!!!'` and `title=''` |

No command line was added or edited. No hunk falls outside the claimed scope.

## Item 3: boundaries, partitions, and the negative control

None. Every boundary has its control:
- **slug:** a non-alphanumeric run in each position (leading, inner, trailing) at both lengths (one character, several), plus the empty title and an all-symbol title.
- **wrap:** widths 4, 5 and 6 around a joined length of 5; empty text; a word longer than width.
- **reading time:** 0, 1, 199, 200, 201, 300 and 400 words.
- **truncate:** text below, equal to and above the limit; a limit of 1.

There is no pre-existing state: these are pure functions.

## Item 3a: level, placement, and the environment

None. All tests are in-process unittests at the function level. The new cases sit inside the existing `SlugifyTest` and `WrapTest`.

## Item 4: names by content, not by position

None. `test_empty_text_gives_no_lines` and the subtest ids `title=…` name their content.

## Item 5: the failure report

None. Every check uses `assertEqual` inside a `subTest` keyed by its input.

## Item 6: what the writer says it verified

- **F1–F3:** `results/tests-before.txt` records the red run on the `review-head` code (words=201 and 300, `Hello, World!`, `Hello World...`, width=5).
- **R1:** the mutation verdict is in `results/independent-review.md`.
- **a727899's new cases:** no red run is stated. They also pass on the `review-head` code, because the `out and` guard already kept a leading hyphen out. They are coverage cases, not regression cases, so no red run is owed.
- Both results files are untracked.

## Item 7: siblings of the change

None. `git grep` finds no callers of the four helpers outside the tests. It also finds no other `isalnum`/`rstrip` slug logic, no other `width` fit check, and no other division by 200.

## Index

Findings: none.

## A. Ledger rows

| Row | Answer | Evidence |
| --- | --- | --- |
| F1 | Fixed | Hunk `text.py:23` `rstrip("-")`; `test_slug_has_no_hyphen_at_either_end` (red on `review-head`) |
| F2 | Fixed | Hunk `wrap.py:11` `<=`; `test_line_is_broken_only_when_wider_than_width` (width=5 red on `review-head`) |
| F3 | Fixed | Hunk `stats.py:6` ceiling division; `test_partial_minute_is_rounded_up` (201 and 300 red) |
| F4 | Fixed | Hunk `text.py:5`: the docstring names "…" (U+2026) |
| B1 | Fixed | Hunk `text.py:5` "limit is at least 1"; `test_limit_of_one_leaves_only_the_ellipsis` |
| R1 | Fixed | `test_text_exactly_limit_long_unchanged`; changing `<=` to `<` fails it (`results/independent-review.md`) |
| R2 | Disputed, checkable | Precondition "limit is at least 1" at `text.py:5`; the base had the same behavior below its limit of 3 |
| R3 | Disputed, checkable | Precondition "an ASCII title" at `text.py:12` |
| S1 | Fixed | Hunk `text.py:12-16` (a727899) |
| S2 | Fixed | Subtest `'!Hello'` (`tests/test_text.py:29`) |
| S3 | Fixed | Subtest `''` (`tests/test_text.py:32`); `test_empty_text_gives_no_lines` (`tests/test_wrap.py:19`) |

Every row has one of the four answers, so A adds no finding.

## B. Classes

**C1 (slug rule).**
- **Decided outside `slugify`?** No. The leading hyphen is ruled out by the `out and` guard (`text.py:21`), the trailing one by `rstrip` (`text.py:23`), and the single hyphen per run by the `out[-1] != "-"` check. All three are in the layer, and no other code builds a slug.
- **Combinations covered?** Yes:
  - leading, one character: `!Hello`; leading, several: `...Hello`
  - inner, one: `Hello World` (`test_words`); inner, several: `Hello, World!`, `Hello  --  World`
  - trailing, one: `Hello, World!`; trailing, several: `Hello World...`
  - no letter or digit: `!!!` and the empty title

  No finding.

**C2 (wrap fit rule).**
- **Decided outside `wrap`?** No. `wrap.py:11` is the only fit check.
- **Combinations covered?** Yes. Joined length 5 is tested against widths 4, 5 and 6 (one more than, equal to, and one less than the length). The word longer than width is `test_word_longer_than_width_gets_its_own_line`. No finding.

**C3 (reading time).**
- **Decided outside `reading_minutes`?** No. `stats.py:6` is the only division by 200.
- **Combinations covered?** Yes. 0, 1, 199, 200, 201 and 300 are subtests of `test_partial_minute_is_rounded_up`; 400 is `test_whole_minutes`. No finding.

The comment-drift script could not parse these Python files, so I sorted the changed members by hand.
