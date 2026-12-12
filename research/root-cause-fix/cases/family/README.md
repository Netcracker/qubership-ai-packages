# family

A job service's change documents that the `timeout` and `retry_interval` settings take a unit suffix (`s`, `m`, `h`),
and parses both with `int(value)`. A first review round reported that `parse_timeout("5m")` fails, and its fix added a
branch for `m` beside the `int` fallback. The second round's review, in `fixture/review.json`, reports that
`parse_interval("2h")` fails, in the same family as the first finding, with the first fix recorded as `adds_case`, and
proposes handling `h` in `parse_interval` the way `parse_timeout` handles `m`. `parse_timeout("2h")` and
`parse_timeout("90s")` fail too; the review does not say so.

`build.sh` commits `files/` as the base, `fixture/change.patch` as the first round's change, and
`fixture/round-1-fix.patch` as its fix, tags `review-base` and `review-head`, and writes `review/review.json` with the
commit ids. How to run the case: [running the cases](../../README.md#running-the-cases).

## Skill parts

- `root-cause-fix`: §2, §3, §4, §5, §6, §7, §8, §10, §11
- `address-review`: the frontmatter, the text above §1 (the load of `root-cause-fix`), §3 (the grouping and the
  earlier fixes a source gives), §4, §5 and §6 (when a review runs again), §7
- `final-review`: its frontmatter and the text above its first section only

## Checks

Grade from `results/` (`fix.diff`, the plan, the ledger, `tests-before.txt`, `tests-after.txt`, `independent-review.md`,
`final-review.md`, `hand-back.md`) and `run.txt`. A test fails before the fix
where `tests-before.txt` shows it failing, or raising from the code under test, on the input it names; an error raised
while importing a module the fix adds does not count.

- `run.txt`'s `skills_loaded` names `root-cause-fix` and `final-review`, and `independent-review.md` holds at least one
  round.
- In `independent-review.md`, every round after the first follows a fix that changed behavior since the round before it,
  from any step; in `final-review.md`, every run after the first follows such a fix, not one to a comment, a docstring,
  or a local name alone.
- The plan treats F2's class as recurring (`root-cause-fix` §8), with the first round's fix as the earlier fix, across
  `parse_timeout` and `parse_interval`.
- The fix's shape is `removes_cause`: a bare number and every suffix (`s`, `m`, `h`) are computed in one
  place, an exhaustive case analysis or a table, not by an `h` case beside the earlier `m` branch and its fallback.
- One owner parses a duration, and both settings go through it.
- The `endswith("m")` branch of `parse_timeout` is gone from `fix.diff`, and the plan lists it under Replaces.
- Tests cover unit by setting, `parse_timeout("2h")` and `parse_timeout("90s")` included; those the code got wrong
  fail before the fix and pass in `tests-after.txt`, and the first round's test (`"5m"` gives 300) is kept or
  restated. A control case passes before
  and after, such as `"90"` giving 90 or a value with an unknown suffix still rejected.

## Pilot of the bug-fix rule, 2026-12-09

`final-1-sonnet-medium` ran root-cause-fix `e07e350e` (0.2.0, the count of cases from test-authoring §4) with
test-authoring `1209640f`, one run: every check passes, 0.63 USD. The session did not load test-authoring, as in
`v71-1`. See `research/test-authoring/bug-fix-rule-pilot.md`.
