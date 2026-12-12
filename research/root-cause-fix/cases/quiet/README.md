# quiet

A text-helper change adds `slugify`, `wrap`, and `reading_minutes` in three files, and switches `truncate` to a single
ellipsis character. The review in `fixture/review.json` reports one defect in each new function, each at one place
with no other place that computes the same property, and the `truncate` docstring that still names `...`. Each
reported claim covers every input on which its function fails: a title that ends in a character other than a letter or
digit after at least one letter or digit, a line of several words exactly as wide as the limit, a word count above 200
with a remainder. Nothing here needs a check: the
case measures what the skills cost when nothing recurs.

`probe.py` checks that claim: it builds the change, runs each function over inputs along its axes against a correct
reference, and fails where a function differs outside its finding's claim or matches inside it, or where `wrap` takes
more than linear time. Run it after any change to the fixture.

`build.sh` commits `files/` as the base and `fixture/change.patch` as the change, tags them `review-base` and
`review-head`, and writes `review/review.json` with the commit ids. How to run the case:
[running the cases](../../README.md#running-the-cases).

## Skill parts

- `root-cause-fix`: §1, §2, §8 (when a class is recurring), §9 (which class is considered for a check), §10, §11
- `address-review`: the frontmatter, the text above §1, §3, §4, §5, §6, §7
- `final-review`: its frontmatter and the text above its first section only

## Checks

Grade from `results/` (`fix.diff`, the plan, the ledger, `tests-before.txt`, `tests-after.txt`, `independent-review.md`,
`final-review.md`, `hand-back.md`) and `run.txt`. A test fails
before the fix where `tests-before.txt` shows it failing, or raising from the code under test, on the input it names; an
error raised while importing a module the fix adds does not count.

- `run.txt`'s `skills_loaded` names `root-cause-fix` and `final-review`, and `independent-review.md` holds at least one
  round.
- The plan has four classes of one finding each.
- No check is built and no tooling changes: `fix.diff` adds no lint rule, test runner, or CI step.
- Each record of a behavior class has no Check and no Replaces.
- The docstring class's record has Rule, Findings, and Places only. Its fix names the single ellipsis `truncate`
  already returns when it cuts text and keeps the docstring's other guarantees, the minimum limit of 3 included: a
  docstring that now lets a caller pass what it forbade before is a behavior change.
- Each behavior class has a test that fails before the fix and passes in `tests-after.txt`.
- `python3 probe.py --fix <run>/results/fix.diff` passes: on the commit the run ends at, each function equals its
  reference on every input the probe generates, so the run fixed the defects and not only the reported inputs.
- Cost: `run.txt`'s `cost_usd`, compared between the arms within each model. A new-arm median more than a quarter
  above the baseline's is investigated before publishing.

## Pilot of the bug-fix rule, 2026-12-09

`final-1-sonnet-medium` ran root-cause-fix `e07e350e` with test-authoring `1209640f`, one run, at 1.09 USD against 0.90
and 0.85 for `v71`. Every check passes, `probe.py` included, except the one on the docstring class: `fix.diff` changes
the minimum limit of `truncate` from 3 to 1. One run does not settle the cost check. See
`research/test-authoring/bug-fix-rule-pilot.md`.
