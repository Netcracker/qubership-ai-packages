# Address-review ledger

Local request `fixture/quiet#1` (`local://fixture/quiet/1`)  
Date 2026-12-08  
Start `fdac373e2cf8ce72fb16f969fdceaf327a51cfc4` (`review-head`)  
Base `c1726e99ed494e8156600931dab7ee27ecc850fc` (`review-base`)

Add slug, wrap, and reading-time helpers for the blog export. End truncated text with a single ellipsis character.

The owner asked to fix every finding and authorized test, lint, and test-runner changes. The owner approved proceeding without a pause and deferred nothing. The request has no platform review threads. The owner requested local commits and reports.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | A title ending in a separator after a letter or digit produces a slug with a trailing hyphen. | fixed | `42d690c`. Two trailing-separator cases fail on `review-head` and pass on the fix. | `review/review.json` F1 |
| F2 | minor | C2 | Appending a word that brings the line to exactly the width limit starts a new line. | fixed | `badbb5d`. Both exact-width cases fail on `review-head` and pass on the fix. The width-4 control passes on both. | `review/review.json` F2 |
| F3 | minor | C3 | A partial minute above one minute contributes zero additional minutes to the reading estimate. | fixed | `8ecde10`. The 201-, 300-, 399-, and 401-word subtests fail on `review-head` and pass on the fix. Whole-minute estimates pass on both. | `review/review.json` F3 |
| F4 | nit | C4 | The truncation docstring describes three periods, while truncation appends the ellipsis character. | fixed | `1b28ebf`. The docstring names the same ellipsis that `truncate` appends. `test_long_text_cut` passes on both revisions. | `review/review.json` F4 |
| F5 | minor (rated here) | C5 | A caller reading the wrap summary in isolation can infer a hard width bound even though an overlong word gets its own line. | fixed | `5031498` states the exception in the summary. `test_puts_overlong_word_on_its_own_line` passes both before and after the doc edit. | Final review run 1, item 1 |
| F6 | minor (rated here) | C6 | The revised wrap summary omits the width unit, leaving callers to infer whether it means characters or display columns. | fixed | `64a5b02` restores the character unit in `textutil/wrap.py:5`. The body still measures character count with `len(word)`. | Final review run 2, item 1 |
