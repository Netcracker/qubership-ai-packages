# Protocol: refinements and changes to the plan

The plan is `/home/t3/research/briefs/2026-12-30-final-review-internals.md`. Entries are in the order they were made.

## 2026-12-30, before any review

- **Broken sets.** All eight pull requests with an `internals` test at +14 days qualify; arm C has one in S02, S09, S10, S13, and S25, arm B in S14, S17, and S23. Sets are taken in slot order; where both writer models qualify, the one that differs from the previous set's is taken. That gives four Opus and four Neon sets.
- **Quiet sets.** 18 pull requests have no breakage at +7 or +14 days in any of the six sets. Eight are drawn with `random.Random(20261230).sample`; the writer model alternates in the order drawn.
- **Tests of a set** are the study's new and changed tests (`new_names`). Tests that broke for another cause (`intended_behavior_change`) belong to neither measure 1 nor measure 2.
- **First sort** (`data/sort_first.csv`): 8 `assertion`, 9 `timing`, 9 `setup`, so 17 tests in five pull requests (S13, S14, S17, S23, S25) carry the main measure. S10 is borderline: the asserted status is public, and the test reads the id it needs from an internal snapshot field that was removed. It is sorted `setup`; the main measure is also computed with the second model's sort.
- **English skill.** The package `english-developer-style` holds no skill of its own at 86ee2b90; the US variant (`english-us-developer-style`), which the repository itself installs, is used. `root-cause-fix`, which the skill also names, is not in the plan's list and is not supplied to either arm.
- **Isolation.** The survival study gave its writers a directory and audited the records afterwards. Here each review also runs in a private mount namespace (`scripts/jail.sh`): its directory is `/mnt`, and the studies, repositories, other runs, transcripts, installed skills, and user instructions are hidden under empty file systems. The records are audited as well. The network cannot be cut, because the models need it. `run_isolated.sh` runs tests and is not needed: see the next entry.
- **No test runs.** Dependencies are not installed in the review directory, and the prompt says so in both arms. The skill itself tells the reviewer not to run the suite as evidence. It keeps the load low and removes a source of differences.
- **Repository.** `HEAD` is one commit with the pull request's base; the product diff and the writer's tests are uncommitted. The tree is checked file by file against the snapshot the study took before the writer started. The repository's agent instructions and test policy are removed as they were for the writers.
- **Prompt.** The same file for every review (`prompts/reviewer.md`). It asks to name the tests of a finding by title, which the grading needs; it does not mention internals.
- **Second sort** (Gemini Neon medium, `prompts/sort.md`, `data/sort_second.json`): agrees with the first on all 26 tests, S10 included. It read the study judge's explanation of each breakage and not the first sort.
- **Other models.** Claude Code calls a small model for housekeeping; the runs point that setting to Opus 5.6, so no third model takes part. Its built-in artifact server is switched off, so that a review cannot publish anything.
- **Pilot sets**, chosen before the first review: S25-neon-C (`assertion`), S23-opus-B (`timing`), S15-opus-C (quiet, first in the draw). Pilot reviews stay in the sample if nothing changes after them.

## 2026-12-30 11:01, after the pilot

- All 12 pilot reports are complete and gradable; no repository was changed. Neither the arms nor the prompt change, so the pilot stays in the sample.
- **Repeats**: four of the five sets that carry the main measure, drawn with `random.Random(20261230).sample`, so that the noise is measured where the main measure lives. A set with only `setup` breakages says nothing about it.
- The remaining reviews run in a shuffled order (`data/plan_rest.txt`), so that arms, reviewers, and sets share the same hours.
- **Blinding of the grader.** The heading of Item 3b would give the arm away. `scripts/grade.py` masks every item number and that heading. The content of the section stays, and a report of R1 is therefore longer; the grader sees one report at a time and is told of no arms.
- **Analysis** is written while the remaining reviews run, before any of them is graded (`scripts/collect.py`, `scripts/analyze.py`). A test counts as flagged where at least one `pins internals` finding, substantive or taste, names it; the count with substantive findings alone is given beside it. Intervals: percentile bootstrap over pull requests, 10,000 draws, seed 20261230. p: exact sign flip over pull requests.
- **What the main measure can show.** It rests on five pull requests. An exact two-sided test over five pairs cannot go below p = 0.0625, whatever the effect. So the study can show a large effect as a consistent direction in all five, not as a significant one.
- **Second grader**: Gemini Neon medium grades 27 of the 80 reports, drawn with `random.Random(20261230).sample` (`data/second_grader_ids.txt`), before the first grades of the main wave are known.

## 2026-12-30, after the reviews

- All 80 reviews finished with a complete report; no repository was changed; no retries were needed. The two graders agree on all 347 pairs they share.
- **Flags on unbroken tests**: 24 with repeats, on 11 distinct tests, so all were read instead of a sample of 20. Opus and Neon checked them as well (`prompts/check_flags.md`, `data/objections.md`), without the arm or the outcome.
- **Smallest detectable effect** was worked out after the results: at least three of five pull requests, see the report.
- Working trees removed at 11:45, after every report was compared with its original. `/home/t3/tmp/fr-internals/tmp` (empty) stays.
