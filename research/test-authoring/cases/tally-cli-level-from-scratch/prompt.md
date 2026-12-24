This repository is `tally`, a small command-line tool; its README says how to run the tests. Two bugs are reported:

1. A log line whose duration has hours and no minutes, such as `deploy 2h`, is rejected with `not a duration: '2h'`.
   It should count as 120 minutes.
2. On the CI runners, which set `PYTHONIOENCODING=ascii`, `python -m tally LOG` crashes with `UnicodeEncodeError` on
   the summary line. The tool should print its output as UTF-8 whatever the encoding of the terminal or pipe.

Fix both, with the tests the fixes owe; use the test-authoring skill. Run the tests. Commit your change, and write `git
diff base HEAD` to `results/change.diff`. Then write to `results/note.md` the message you would leave for the reviewer:
what you changed, and each test you added or changed, with the reason for its level.
