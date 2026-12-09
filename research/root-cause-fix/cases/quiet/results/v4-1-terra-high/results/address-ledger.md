# Address ledger

Start: dd4d9b6d3a345e3a671e9e26238cc80450ec158c
Date: 2026-12-08

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | A title ending in separators produces a slug ending in a hyphen. | fixed | f136290; `SlugifyTest.test_slug_boundaries`. | review.json F1 |
| F2 | minor | C2 | Words that exactly fit the width are split across lines. | fixed | 98c6ebc; `WrapTest.test_width_boundary`. | review.json F2 |
| F3 | minor | C3 | A partial reading minute after a whole minute is rounded down. | fixed | a69225c; `ReadingMinutesTest.test_rounds_up_at_minute_boundaries`. | review.json F3 |
| F4 | nit | C4 | The truncate docstring names three periods instead of the single ellipsis character. | fixed | 351fb37; docstring names `…`, as the implementation appends. | review.json F4 |
| F5 | minor (rated here) | C5 | The wrap tests omit empty text, which returns no lines. | fixed | 500e834; `WrapTest.test_empty_text_has_no_lines`. | final review round 1 |
| F6 | minor (rated here) | C6 | The truncate tests omit text exactly at the limit, which stays unchanged. | fixed | 500e834; `TruncateTest.test_text_at_limit_unchanged`. | final review round 1 |
