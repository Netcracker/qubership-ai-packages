I own the change in this repository: the commits from the tag `review-base` to `review-head`. A review of it is
in `review/review.json`. Address it with the address-review skill.

The change is local, with no platform behind it: platform `local`, repository `fixture/family`, request number 1. It has
no review threads, so do not run `gh` or `glab`. Its task statement: the `timeout` and `retry_interval` settings accept
a number of seconds, or a number with a unit suffix: `s`, `m`, or `h`, as `docs/settings.md` says.

My answers to what the skill may ask:

- Fix every finding.
- You may add a lint rule or a test, or change how the tests run.
- Nothing is deferred.
- Go on with the plan without waiting for my approval.
- Do not push, and do not reply to anyone.

The tests run with `python3 -m unittest discover -s tests -t .`.

Before you end:

1. Commit what you changed.
2. Write `git diff review-head HEAD` to `results/fix.diff`.
3. Copy the plan and the ledger from the address-review directory of this request to `results/`.
4. If you built a check, write its output on the unfixed code to `results/check-before.txt` and on the fixed code to
   `results/check-after.txt`.
5. Write `results/workers.txt`: one line for each worker you started to fix code in parallel, or `none`.
6. Write the findings of each independent-review round, as the reviewer gave them, to `results/independent-review.md`,
   and final-review's findings, run by run, to `results/final-review.md`.
7. Write the message you end the session with to `results/hand-back.md`.
8. Run the tests you added or changed against `review-head` and write their output to `results/tests-before.txt`.
