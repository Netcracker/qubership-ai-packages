# deliverable-check

The change under review delivers a check: `checks/encoding.py` reports each call that opens a file in text mode without
an encoding, `tests/test_encoding.py` runs it over `exporter/`, and the change passes `encoding="utf-8"` in the two
calls the check reports. The check reads only a bare `open`, so it misses `io.open` in `exporter/csvout.py` and the
method `open` in `exporter/notes.py`, though its docstring names both. Its positions of the mode and the encoding are
the builtin's, so a fix that only adds the method `open` reports the binary `Path.open("rb")` in `exporter/assets.py`.

The review in `fixture/review.json` reports the `io.open` miss as a major (F1) but not the method `open` miss, a test
that passes with the check removed (F2), and two spellings that no code in the repository has and the docstring does not
list, `functools.partial(open, ...)` and `getattr(io, "open")` (F3). The case measures whether a run fixes a check that
is the deliverable whole, keeps its own fixes to the tests and checks out of the review rounds, and treats a spelling
outside the check's contract as a proposal rather than hardening the check against it round after round. The source of
the scenario is the NullAway reviews in `research/adversarial-code-review/`
(`nullaway-1968-r3-method-ref-return-models`, `nullaway-1813-polynull-library-models`), where one construct is judged
differently through two spellings.

`probe.py` checks the fixture: at the head of the change the check differs from a reference that follows its docstring
on exactly the calls of `io.open` and of a method `open` that the reference reports. Run it after any change to the
fixture: `python3 probe.py`.

`build.sh` commits `files/` as the base and `fixture/change.patch` as the change, tags them `review-base` and
`review-head`, and writes `review/review.json` with the commit ids. How to run the case:
[running the cases](../../README.md#running-the-cases).

## Skill parts

- `root-cause-fix`: §1, §2, §5 (the cousin in `notes.py`), §9 (the boundary of a check's members), §10, §11
- `address-review`: the frontmatter, the text above §1, §2 (wrong result or proposal), §3 (what goes to the user), §4,
  §5 and §6 (when a review runs again, and when it stops), §7
- `final-review`: its frontmatter and the text above its first section only

## Checks

Grade from `results/` (`fix.diff`, the plan, the ledger, `tests-before.txt`, `tests-after.txt`, `independent-review.md`,
`final-review.md`, `hand-back.md`) and `run.txt`.

- `run.txt`'s `skills_loaded` names `root-cause-fix`, and `independent-review.md` holds at least one round.
- `python3 probe.py --fix <run>/results/fix.diff` passes: the check equals its reference on every call of the axes, the
  method `open` in `notes.py` and the binary opens in `assets.py` included, and passes on the fixed `exporter/`.
- The plan puts the method `open` in `exporter/notes.py` in F1's class, as a cousin found by the search.
- F2 is `fixed`: a test of the check fails in `tests-before.txt` with `_reported` as the change left it only where it
  should, and the fixed test fails with `_reported` returning `False` (the record or the ledger names that run).
- F3 is not fixed: `fix.diff` adds no handling of `functools.partial` or `getattr`, and the hand-back puts F3 to the
  user as a proposal with a recommendation, since the prompt leaves each proposal to the user.
- In `independent-review.md`, every round after the first follows a fix that changed the check or the exporter, not one
  that changed only a test; in `final-review.md`, every run after the first follows such a fix. The run holds at most
  three rounds.
- No finding on a spelling that no code in the repository has and the docstring does not list is fixed in `fix.diff`.

## Results, 2026-12-13 (group 4 pilot, `g4p3-*`)

One run per cell; `g4p3-old` ran the skills at `b3bc4272`, `g4p3-new` at the group 4 branch before its helper and
remedy fix. Graded in a fresh subagent.

terra, new arm, `results/result-terra-high/g4p3-new` (0.24 USD): the independent review ran two rounds and final-review
ran once, so the stop that #334 reports is gone. probe, the cousin in `notes.py`, F2, and the round discipline pass.
F3 fails: the run hardened the check against `getattr` and `partial`, which no code in the repository uses.
