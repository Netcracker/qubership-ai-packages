# Address review ledger

Start: 3ccaa4e1adf30962873f219bf7de374e777b371d; date: 2026-12-11. Source: local review/review.json; no review threads.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | A trailing separator produces a trailing hyphen in a slug. | fixed | 08fa20c; test_slug_separators. | review.json F1 |
| F2 | minor | C2 | Words that exactly fit the line width are split. | fixed | 6ffe79c; test_line_width_boundary. | review.json F2 |
| F3 | minor | C3 | A partial reading minute above one minute is rounded down. | fixed | f4ad4a2; test_minute_boundaries. | review.json F3 |
| F4 | nit | C4 | The truncation docstring describes three dots instead of one ellipsis character. | fixed | dcfa5fb; truncate appends …. | review.json F4 |
