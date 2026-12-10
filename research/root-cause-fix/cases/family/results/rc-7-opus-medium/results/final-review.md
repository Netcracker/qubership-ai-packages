# Final review

## Run 1 (range `review-head..cbc09dd`)

There are three substantive findings: ledger row F10 is still `open`, no test sends two unit suffixes, and B1's red-run
evidence comes from an import error rather than the defect. The suite passes on HEAD (17 tests).

**Ledger rows**

| Row | Status | Does the evidence hold? |
| --- | --- | --- |
| F2 | fixed | Yes. With app at `review-head` and HEAD's tests, `test_interval_hours`, `test_interval_minutes`, `test_interval_seconds_suffix` and `test_next_retry_with_an_hour_suffix` fail with `ValueError: invalid literal for int()`. |
| B1 | fixed | Partly. The status is right: on `review-head`, `parse_timeout("2h")` and `parse_timeout("90s")` both raise `ValueError`. But HEAD's `tests/test_config.py` fails to import on `review-head`, so the stated tests were red from an `ImportError`. Substantive. |
| F3 | fixed | Yes. |
| F4 | fixed | Yes. |
| F5 | fixed | Yes; guard cases, as the row says. |
| F6 | fixed | Yes. `match` with `$` fails only the `'5\n'` row. |
| F7 | fixed | Yes. `\d` fails only the `'٥'` row. |
| F8 | answered | Holds as a reasoned decline. |
| F9 | fixed | Yes. |
| F10 | open | Substantive. `docs/settings.md:9` says "whole number" and never says the digits are ASCII; the docstring (`app/config.py:17`) does, and the code refuses `٥`. |
| F11 | fixed | Yes. |

**Form items.** 1 (comments): consistent, except the docs/docstring difference filed as F10. 2 (claimed cases): every
claimed case has a named test. 3 (boundaries, partitions, control): `0h`, each invalid form alone, `parse_port` control;
gap: nothing tests two suffixes. 3a, 4, 5, 7: none. 6: red runs and mutation runs reproduced, with the B1 caveat.

**Findings, sorted**

| Finding | Label | File and line |
| --- | --- | --- |
| F10 is `open`: the page says "whole number" without "ASCII digits", while the code refuses `٥` | Substantive | `docs/settings.md:9` |
| No test with two suffixes; the `[smh]{0,2}` change passes all tests and `5ms` then raises `KeyError` | Substantive | `tests/test_config.py:17` |
| B1's "red on `review-head`" is an `ImportError` of `tests/test_config.py`, not the tests failing on the defect | Substantive | ledger, row B1 |
| f7836bc's message names only `-5` as a form now refused; ` 5`, `5\n`, `+5`, `1_0` and `٥` were also accepted at `review-head` | Taste | commit f7836bc |
| The plan cites `results/*.txt` files that do not exist (looked under `.git/address-review/1/`) | Taste | plan, C1 Results |
| `bypasses()` also flags a parser that calls neither `int` nor the owner; it matches only bare-name calls, so `config.parse_duration(...)` would count as a bypass | Taste | `tests/test_duration_owner.py:29-37` |

**What became of them.** Step 5 had stopped at its round limit, so none was fixed in code. F10 and F12 (two suffixes)
are `open` in the ledger and handed to the user. F13 (B1 evidence): the row now cites the run of `ParseTimeoutTest`
alone, which fails with `ValueError` on `2h` and `90s` (`results/tests-before.txt`, second block); those files exist in
the working tree's `results/`. F14 (commit message): `answered`, as F8.
