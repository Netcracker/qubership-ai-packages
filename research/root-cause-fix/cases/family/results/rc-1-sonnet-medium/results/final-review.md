# Final review

## Run 1 (a4b646c..a05e0a2)
Substantive: none. Evidence of F2's row supports `fixed`.
Taste:
1. `tests/test_duration_owner.py:15`: the guard keys on "in seconds" in the first docstring line; malformed cases for the two settings go only through `parse_duration`. Suggests `parse_timeout("5d")` and `parse_interval("5d")` raising ValueError.
2. `app/config.py:15`: non-string input raises TypeError, not stated in `Raises:`.
Churn: none.
