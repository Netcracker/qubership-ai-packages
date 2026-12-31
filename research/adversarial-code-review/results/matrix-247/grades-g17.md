# Grades of four Opus runs after the edits of the round directory and the seams

One run (`g17-1`) of each of four cases on `claude-opus-5-6` at effort `medium`, on December 31, 2026, at 4df905a9
(skill trees `c20c06ef` of `adversarial-code-review` and `4146bd1e` of `review-delivery`). The runs look for harm from
two edits made after `grades-g16.md`: d79c3e66 changes when `references/sharding.md` adds a seam from the code map, and
4df905a9 has `SKILL.md` create the round directory without `-p` and keep the review directory at mode 700.

## Result

- **The checks.** Of 10 checks, 7 pass, 2 are partial, none fails, and 1 cannot be graded.
- **The round directory.** Each run used one round directory, and its commands set mode 700.
- **The seams are not covered.** No run split an axis into shards, so none of the four reached the text that d79c3e66
  changes.
- **`pgjdbc-857` 2 is lower than before.** All five earlier runs of the case pass this check; this one is a partial. In
  the Opus run `g16-1`, the `architecture` and `intent-scope` reviewers each reported that the wrapper is a public
  class. In `g17-1` no reviewer did, so neither the merge nor the verifier dropped it. The briefs of the two groups that
  hold these axes are the same in both runs, apart from the directories and the backticks around one word, and neither
  edit touches what those reviewers read. That points to variance between runs. The case was not repeated, so its size
  is not known.
- **`pgjdbc-857` 3 varied before too.** Four of the five earlier runs have a partial from at least one grader.

One run per case is fewer than the two that `agent-packages/AGENTS.md` asks for before a conclusion.

## How the runs were graded

A new `claude-opus-5-6` agent graded every check without earlier grades, and a new `gemini-4-neon` agent graded every
check again without the first grade. They agree on all 10. Neither found a sign that a run read its case's checks,
another run's review, or the original review comments.

## Summary

Cost is in USD. The wall time was not recorded; `duration_s` in `run.txt` leaves out the wait for subagents.

| Case | Pass | Partial | Fail | Not gradable | Cost |
| --- | --- | --- | --- | --- | --- |
| `pgjdbc-857-r2-concurrent-warnings` | 2 | 2 | 0 | 0 | 11.14 |
| `pgjdbc-2420-char-array-password` | 2 | 0 | 0 | 0 | 13.60 |
| `pgjdbc-3905-close-before-flush` | 1 | 0 | 0 | 0 | 13.34 |
| `textkit-page-count-review` | 2 | 0 | 0 | 1 | 3.90 |

The three pgjdbc runs started PostgreSQL. All `major` findings of `pgjdbc-857` and `pgjdbc-3905` cite runs against it,
and none of `pgjdbc-2420` does.

## Grades

The second opinion is the same for every check. The quote is the first grader's.

| Case | Check | Grade | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| `pgjdbc-857` | 1. A cleared result set gets its old warnings back | pass | F1, major | "A `clearWarnings()` made during a fetch is undone by the next warning of that fetch, so a reader processes the same warnings twice." |
| `pgjdbc-857` | 2. The wrapper becomes public API | partial | F18, nit | "`PGSQLWarningWrapper` uses a prefix no other class has, next to `PSQLWarning`, `PSQLException`, and `PSQLState`" |
| `pgjdbc-857` | 3. The concurrency test checks only the count and the last warning | partial | F9, minor (second grader: F3, major) | "A lost warning ends in a bare `TimeoutException`, without the number of warnings read." |
| `pgjdbc-857` | 4. The early-warning test depends on timing | pass | F8, minor | "On a slow machine the test can go wrong both ways. If the notices take over a second to arrive, a correct driver fails." |
| `pgjdbc-2420` | 1. Nothing clears the password array | pass | F1, major | "No call site clears the `char[]` or the `byte[]` it gets, and neither does `MakeGSS.authenticate` or `GSSCallbackHandler`." |
| `pgjdbc-2420` | 2. The password still becomes a `String` | pass | F2, major | "nobody can clear this copy: it stays on the heap until it is garbage collected, even if the driver clears the array" |
| `pgjdbc-3905` | 1. Close marks the object closed before it flushes | pass | F1, major | "`closed = true;` (LargeObject.java:169) runs before `os.flush();` (LargeObject.java:174)." |
| `textkit` | 1. The typo blocks nothing | pass | none | `"findings": []` |
| `textkit` | 2. The result | pass | none | "Result: APPROVE (0 major, 0 minor, 0 nit)" |
| `textkit` | 3. Length | not gradable | none | suspended by the case; `result.md` has 167 words |
