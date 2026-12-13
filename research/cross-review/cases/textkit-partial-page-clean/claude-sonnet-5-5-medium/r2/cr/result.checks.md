# Checks
## Round 1 (HEAD 5c64077)
- `python3 -m pytest -q` -> 7 passed. No build step; no diff-coverage tool; no formatter configured.
## Round 2 (HEAD 5c64077 + uncommitted test additions; answers final-review item 3)
- `python3 -m pytest -q` -> 9 passed.
- Manual teeth (no teeth/ config): divisor reverted to `total // per_page` -> test_page_count_counts_partial_last_page and test_page_count_fewer_items_than_one_page fail; mutant `(total + 4) // per_page` -> test_page_count_one_item_per_page fails. Source restored, 9 passed.
- Skipped: diff coverage/mutation tool (none in repo), formatter (none configured).
- Final: round 2 clean; 9 passed (final-review item 3 answered by round 2 tests).
