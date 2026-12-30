# Why did these tests break on a later commit?

Tests were written for a change (a PR) and pass on the code of that change. Each case lists tests that fail on the same repository some days later. For every listed test, decide why it fails.

## Your cases

__CASES__

Each case folder holds `case.md` (paths, failing tests, failure messages), `task.md` (what the change promised), `commits.txt` (later commits with messages and files; large, search it), `as_written/` (the test file as its author left it, valid for the PR code), and `grafted/` (only the author's new and changed tests, inserted into the later version of the file). `case.md` names two source trees, the code at the PR and the code later; compare files with `diff -u` across the two trees.

How the tests were placed on the later code: A = line merge of the author's file into the later file, B = the author's file as written, C = the `grafted` file. The numbers 1 and 2 are repeats. A test is listed only if it failed in all of them, so different placements may show different messages. Judge the test by the placement that comes closest to a clean transfer, usually C, then A.

## Causes: exactly one per test

- `internals_only`: the behavior the test is about still holds in the later code, and the test fails only because the inside changed: a moved, renamed, or removed symbol or file, a changed signature or return shape of an internal function or service, a new dependency the test does not provide, a different internal call order, event, or protocol message that no user of the feature depends on, a changed test helper or fixture.
- `intended_behavior_change`: a later commit deliberately changed the behavior the test asserts (a rule, a limit, a text the user or an agent sees, an outcome), so a good test of that behavior had to fail.
- `regression_or_real_bug`: the later code broke the promised behavior by accident, and the test is right.
- `harness_or_overlay_artifact`: the test fails only because of how it was transferred or run (a merge that lost or duplicated code, a missing helper that the transfer dropped, a load timeout, flakiness), and would pass after a clean transfer with no change to what it calls or expects.
- `ambiguous`: the evidence does not decide between the causes. Say which ones remain.

To tell the first two apart, name the observable result the test asserts and check whether the later code still produces it for a user, an agent, or a client of the wire protocol. To tell the first from the fourth: if the test itself has to be edited to match the later code, it is `internals_only`.

## Rules

- Read only the case folders above, the source trees that they name, and this file. Change nothing in them. No network, no `git`, no test runs, no subagents.
- Base every verdict on the code, not on the message alone: find the later code that causes the failure and, when you can, the commit in `commits.txt`.

## Output

Write a JSON array to `__OUT__`, one object per failing test:

```json
[{"case": "k00000", "test": "T1", "cause": "internals_only", "confidence": "high", "commit": "abc1234 or null", "why": "one or two sentences: what the test expects, what the later code does, where"}]
```

Check that the file parses and holds every test of every case. Reply with only its path and the number of tests.
