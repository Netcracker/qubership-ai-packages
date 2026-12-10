# Address ledger

Start: dbb75a7c491ab06aef4c1d7ebbfb94bbdd0ed3bf. Date: 2026-12-10. Request: local fixture/quiet 1.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | A title ending in punctuation produces a trailing hyphen. | fixed | 6c8c4da; test_slug_separators | review.json F1 |
| F2 | minor | C2 | A line exactly at the width is split. | fixed | f504498; test_width_boundary | review.json F2 |
| F3 | minor | C3 | A partial minute over one minute rounds down. | fixed | 268398f; test_rounds_up | review.json F3 |
| F4 | nit | C4 | The truncate docstring names three dots instead of the single ellipsis. | fixed | 3747409; truncate docstring and test_long_text_cut | review.json F4 |
| F5 | minor (rated here) | C5 | The wrap boundary test omitted empty text. | fixed | f4ea17d; test_width_boundary | final-review round 1 |
| F6 | minor (rated here) | C6 | The slug separator test omitted a nonempty title without separators. | fixed | f4ea17d; test_slug_separators | final-review round 1 |
| F7 | minor (rated here) | C7 | The truncation tests omitted the minimum limit and its cut boundary. | fixed | f4ea17d; test_minimum_limit_boundary | final-review round 1 |
