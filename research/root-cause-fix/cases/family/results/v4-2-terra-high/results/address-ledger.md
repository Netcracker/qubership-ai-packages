# Address review ledger

Start: 560038a1185325a8e0a1c967f2123850df5eb681  
Date: 2026-12-08

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F2 | major | C1 | A retry interval with a documented unit suffix must convert to seconds. | fixed | 9e04fcb; `tests.test_config` and `tests.test_scheduler` cover both parsers and scheduler. | review/review.json F2 |
| B1 | major (rated here) | C1 | Cousin of F2: timeout values with `s` or `h` must convert to seconds. | fixed | 9e04fcb; `tests.test_config` and `tests.test_scheduler` cover both parsers. | Search of app/config.py |
| F3 | major (rated here) | C1 | Fractional durations and numeric inputs must convert to seconds. | fixed | 0f3ca85; fractional and numeric inputs are covered by `tests.test_config` and `tests.test_scheduler`. | Independent review round 1 |
| F4 | major (rated here) | C1 | Zero and invalid empty or suffix-only inputs need coverage. | fixed | 0f3ca85; `tests.test_config` and `tests.test_scheduler` cover these partitions. | Final review round 1 |
| F5 | — | — | Place shared conversion tests in the existing parser test files. | fixed | 5567160 places the cases in the existing parser and scheduler test classes. | Final review round 1 |
| F6 | major (rated here) | C1 | Numeric seconds and very large numeric strings must retain their values. | fixed | 5567160; numeric precision and large string cases fail on 0f3ca85 and pass now. | Independent review round 2 |
| F7 | major (rated here) | C1 | Decimal intervals must work with float timestamps and numeric strings must retain precision at exponent extremes. | fixed | 8320d1d; precision and scheduler cases fail on 5567160 and pass now. | Independent review round 3; final review round 3 |
| F8 | major (rated here) | C1 | Scheduling must preserve finite intervals when a float addition would silently round or overflow. | fixed | ad35296; scheduler cases fail on 8320d1d and pass now. | Independent review round 4; final review round 4 |
| F9 | major (rated here) | C1 | An exactly representable result from a float timestamp must remain usable as a float timestamp. | fixed | 3db2546; datetime consumer test fails on ad35296 and passes now; awaiting review. | Independent review round 5 |
| F10 | major (rated here) | C1 | Numeric float intervals need scheduler coverage with integer timestamps. | fixed | 3db2546; numeric float interval case covers the branch; awaiting review. | Final review round 5 |
