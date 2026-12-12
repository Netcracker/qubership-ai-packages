# Final review, run 1 (fresh subagent)

Substantive:
- `tests/test_text.py:8`: no test of truncate at `len(text) == limit`; `<=` to `<` would pass. (Fixed, R1.)
- `tests/test_text.py:19`: slugify claims digits and no test uses one. (Fixed, R2.)
- `textutil/text.py:15`: slugify docstring says "letters and digits" but `isalnum` keeps non-ASCII letters. (Disputed, R3: the docstring scopes it to ASCII titles.)

Every ledger row F1-F4 and B1 was answered "fixed in the diff", with a hunk or test named.
The fixes since run 1 are tests only, so it was not rerun.
