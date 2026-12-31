## correctness
- Read in full: ws/src/textkit/paginate.py, ws/tests/test_paginate.py, the diff (3 files), input.md, measure/README.md.
- Traced page_count for total>=0, per_page>=1 (ceiling division correct; (0,5)=0, (10,5)=2, (11,5)=3); error paths unchanged; page() agrees with the new count (page past last is empty).
- README change is a typo fix only. No other callers of page_count in the repo. Nothing run (tests pass per measure).
