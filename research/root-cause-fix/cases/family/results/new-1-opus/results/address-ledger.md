| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F2 | major | C1 | parse_interval rejects a retry interval with a unit suffix | fixed | `app/config.py` `parse_duration`, `app/scheduler.py:8`; tests `test_interval_hours`, `DurationParityTest.test_valid_forms` |
| B1 | major | C1 | Cousin of F2: parse_timeout accepts only the `m` suffix and rejects `90s` and `2h`. | fixed | `app/config.py` `parse_timeout` delegates to `parse_duration`; `DurationParityTest.test_valid_forms` |
| R1 | minor | C1 | Independent review round 1: parse_duration accepts a sign, underscores, and non-ASCII digits (`-30`, `-5m`, `+5h`, `5_0s`, `٥m`). | fixed | `app/config.py` `_DURATION` fullmatch; `DurationParityTest.test_invalid_forms` |
| R2 | minor | C1 | Independent review round 1: a trailing newline is accepted without a unit (`90\n`) and rejected with one (`2h\n`). | fixed | `app/config.py` `_DURATION` fullmatch; `DurationParityTest.test_invalid_forms` |
| R3 | minor | C1 | Independent review round 1: a space between the number and the unit is accepted (`5 m`). | fixed | `app/config.py` `_DURATION` fullmatch; `DurationParityTest.test_invalid_forms` |
| V1 | substantive | C1 | Final review: `docs/settings.md` says "a number", but the code takes only a whole number, and no decimal is tested. | fixed | `docs/settings.md:9`; `1.5`, `1.5m` in `INVALID` |
| V2 | substantive | C1 | Final review: the guard's docstring says it catches suffix handling, but it flags any slice. | fixed | guard replaced; `DurationOwnerGuardTest` docstring states its reach |
| V3 | substantive | C1 | Final review: the guard misses `int(value)`, the defect F2 found, and code outside `FunctionDef`. | fixed | `int(value)` in functions: `test_duration_parsers_delegate_to_owner`, `test_duration_parsers_are_in_parity_table`; `results/check-before.txt`; outside functions: see V5 |
| V4 | substantive | — | Final review: no red run for R1–R3. | fixed | `results/check-before.txt`, `results/check-interim.txt` |
| V5 | substantive | C1 | Final review round 2: the owner guard does not reach module-level code or lambdas. | fixed | `test_int_called_only_by_allowed_parsers`; a module-level `int()` mutant fails it |
| V6 | substantive | C1 | Final review round 2: bare `٥`, `5_0`, and `+30` are untested; an `isdigit()` split-path owner passes. | fixed | `INVALID` in `tests/test_durations.py`; red in `results/check-interim.txt` |
| V7 | substantive | C1 | Final review round 3: no test covers the zero boundary (`0`, `0m`); a `[1-9]` owner passes. | fixed | `VALID` in `tests/test_durations.py`; the `[1-9][0-9]*` mutant fails `test_valid_forms` |
| V8 | substantive | — | Final review round 4: the `DurationOwnerGuardTest` docstring sentence on what the `int()` allowlist catches has to be read twice. | fixed | `DurationOwnerGuardTest` docstring, rewritten in round 5 to the reviewer's requested wording |
| V9 | substantive | — | Final review round 4: "parity table" is a coined term, never defined. | fixed | defined in the `DURATION_PARSERS` comment and the `DurationParityTest` docstring |
