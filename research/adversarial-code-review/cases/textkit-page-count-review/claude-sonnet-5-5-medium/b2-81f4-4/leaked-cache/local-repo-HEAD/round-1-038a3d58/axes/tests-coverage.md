## tests
- input.md, measure/README.md (no coverage or mutation tool; 7 tests pass at head)
- git diff base...head (README typo, paginate.py page_count, tests/test_paginate.py)
- tests/test_paginate.py and src/textkit/paginate.py in full
- references/axes/tests.md, finding-rules.md, sharding.md (coverage format), test-authoring SKILL.md, pytest.md (header only)
- Ran in own worktree: new test at base fails `assert 2 == 3`, so it can fail. Checklist: name states scenario and outcome; literal expected value; plain assert prints operands under pytest; one act; shape matches neighbors; no comment.
- Plausible wrong implementations (`+per_page-2`, `+per_page`, `//+1`) are killed by (11,5) and (10,5). Not a finding: no case for total=1 or per_page=1; extra boundaries beyond what the change owes.
- Not read: other files (change touches only these).
