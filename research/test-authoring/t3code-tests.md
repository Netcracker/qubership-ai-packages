# What the tests of T3 Code say about the skill

Run from 2026-12-28 to 2026-12-30 on [pingdotgg/t3code](https://github.com/pingdotgg/t3code), a TypeScript repository
where agents write most of the changes. On 2026-12-05 its pull request
[#49319](https://github.com/pingdotgg/t3code/pull/49319) removed 20851 of 38817 tests. Seven studies ask what those
tests were worth, whether test-authoring 1.7.1 (`86ee2b90`) would have asked for them, and which edits would improve
it, `final-review`, and `adversarial-code-review`.

**No study shows that the skill makes tests catch more, and none shows that a limit on the number of cases helps.**
The strong models here caught the same number of planted defects with and without it. Nor was a difference seen in how
often the tests break when only internals change: 15.0% of the test sets within 14 days, with the skill and without.

| Study | Question | Folder |
| --- | --- | --- |
| 1 | What did the removed tests catch later, and what does CI catch? | [`1-removed-tests`](t3code-experiment/1-removed-tests/report.md) |
| 2 | How do tests rewritten with the skill differ from the originals of 60 pull requests? | [`2-rewrite`](t3code-experiment/2-rewrite/report.md) |
| 3 | Which edits to the three skills follow from studies 1 and 2, and do they hold on Opus and Gemini Neon? Asked of three models separately | [`3-hypotheses-astra`](t3code-experiment/3-hypotheses-astra/report.md), [`3-hypotheses-fable`](t3code-experiment/3-hypotheses-fable/report.md), [`3-hypotheses-neon`](t3code-experiment/3-hypotheses-neon/report.md) |
| 4 | Do tests written with the skill, with an added rule on mocks, or without the skill survive the next 14 days? | [`4-survival`](t3code-experiment/4-survival/report.md) |
| 5 | Does `final-review` flag the tests that later break on internals, as it is and with an added item? | [`5-final-review`](t3code-experiment/5-final-review/report.md) |

The models wrote the reports of studies 1 to 4 in Russian. The files here are English translations by Gemini Neon,
checked by a script for the same numbers, links, and tables. Where a report and this page disagree, this page is right:
it carries the corrections.

## Findings

- **Most later failures of the removed tests came from internals.** Run on the code of the next 23 days, 2719 removed
  tests failed anew. In 2273 of them the models named a changed internal as the cause, and in 2 a regression of the
  product, both minor; one more was disputed. The share of tests that still loaded fell to 39% by the end, so
  regressions may be missing.
- **Two thirds of the edits to existing tests changed only the setup:** 53 of 80 sampled commits touched mocks,
  imports, or signatures.
- **Rewritten tests are more numerous and break as often.** For 60 pull requests the models wrote 16.3 tests on
  average against 4.6, and caught 95% of the planted defects against 75%. Tests broke
  within 14 days only because internals changed in 10 of 42 pull requests, in both sets. The 42 are those left after
  excluding 18 where a merge or the test environment broke a run.
- **By the models' reading, the skill demands most of the removed tests.** Of the 94 removed tests in the sample, they
  judged that it demands 61 and forbids 30 in their current form, and they proposed to drop none.
- **The gain does not come from the skill.** Study 2 had no group without it. Fable's trial did, on four of the same
  pull requests: 104 of 108 defects caught with the skill and 104 of 108 without. The other two trials
  agree on smaller samples: 16 of 16 in both groups, and 26 with the skill against 25 without, of 26.
- **Tests with mocks of the project's own modules broke more often.** On the same 42 pull requests, tests broke on
  internals in 7 of 15 rewritten pull requests with such a mock and in 3 of 27 without; for the originals, in 5 of 7
  and 5 of 35. This is an association. The code that needs a mock may also change more, and the counter also counted
  some wrappers of external tools.
- **A limit on the number of cases had no clear effect.** Lines changed by -14% (Opus) and +6% (Neon) in Fable's
  trial and by -13% in Neon's, while two runs of one text differ by up to 21%. Astra's trial cut more, mostly in one
  table of cases, and one run lost the check of an empty string.
- **A rule that a stub of an internal service is a mock is not worth adding on this evidence.** In study 3 it cut such
  stubs from 8 to 3 on one pull request and raised them from 2 to 6 on another, whose service has deep dependencies.
  Study 4 wrote tests for 30 other pull requests with Opus and Neon. Within 14 days a test broke only because internals
  changed in 21.7% of the sets with the rule and in 15.0% without it (+6.7 points, 95% interval 0 to +15). The rise
  rests on three pull requests whose sets hold no new stub of an own service, so it cannot be credited to the rule.
- **The rule had almost nothing to act on.** A new stub of an own service appeared in 5.0% of the sets with the present
  skill, 1.7% with the rule, and 5.0% without the skill.
- **With the skill, models write or change nearly twice as many tests in about as many lines.** In study 4 a set had
  13.1 new or modified tests with it and 7.2 without, in 260 and 231 added lines, and the sets broke equally often.
- **Tests broke more often through what they observe than through a new stub.** In study 4, internals broke tests on 8
  of 30 pull requests, and on 4 of them in all six sets, with the skill and without. Most of the broken tests followed
  an internal path: the moment a message is sent, the number of `git ls-files` runs, or a field of an internal snapshot.
- **`final-review` hardly foresees which tests break on internals.** Study 5 gave Opus and Neon 16 test sets written in
  study 4, each applied to the code of its pull request. The counts are from the first run of each review. For none of
  the 17 tests that later broke because of what they assert or wait for did the present skill object that the test is
  tied to internals, though it raised other findings on most of them. With an item that asks who outside the unit
  depends on the asserted value, Opus made that objection to 2, both in one pull request, and Neon to none.
- **The item is not worth adding in this form.** Nine of the 17 broke because of a wait, which it does not ask about,
  and three check a count that the task promises. With it, Opus also made the objection to 11 of the 165 tests that did
  not break, and 9 of the 11 hold. Its other findings, length, and cost showed no clear change.
- **The mutation criterion bounds a test set from below, not from above.** On one Go and one Java change all 12 runs
  reached 100% diff coverage and killed every mutant. The tests took 710 lines with the criterion alone and 523 with
  the skill as well. A clean run still misses a case the code does not handle, since the tool has nothing to mutate
  there, and a test that bypasses the real wiring. See
  [#406](https://github.com/Netcracker/qubership-ai-packages/issues/406).
- **An edit made `final-review` name a repeated test.** Fable's H3 did so in 6 of 6 reviews against 1 of 6, but each
  named one test out of 22 to 31, and on a set of average size it changed nothing.
- **An edit that asks `final-review` to list changed expectations changed the form of the review.** The list was there
  in 6 of 6 runs against 0 of 6 by one judge, and the reviews found every weakened expectation either way.

## Corrections to the reports

- **Study 2, "15 of 60 pull requests doubled their tests with no gain".** The script also required 6 more tests.
  Without that condition the number is 21, and in 16 of the 21 the originals already caught every planted defect, so a
  gain could not show.
- **Study 2, mocks of own modules (75 before, 67 after).** The counter included wrappers of external command-line
  tools and the ready-made stub `Workflows.disabled`. Do not cite the counts.
- **Neon, H09, "confirmed by severity".** The edit to `adversarial-code-review` names the severity of each finding,
  and the grade compares the review with the same severities. The agreement is built in. Every run found the defects
  with and without the edit.

## Limits

- Planted defects hit a ceiling: almost any set a strong model writes catches them all. Differences between two texts
  of the skill cannot show on them.
- Study 3 ran each cell once, with few repeats, on two to four tasks per edit.
- Study 4 could notice only a drop from 15% to 2 or 3%. Read it as "no difference seen", not as "no difference". Its
  repeated runs cover no pull request where internals broke a test, so the noise of its main measure is not known.
- Models judged the causes of failures, the reviews, and part of the grades.
- The main measure of study 5 rests on five pull requests, and seven of the nine waits are in one of them. It could
  notice only an item that works on about two thirds of such pull requests.
- Studies 1, 2, 4, and 5 cover one TypeScript repository.

## What is left out

The files keep the paths of the machine that ran them, so the scripts are a record of the method and do not run from
this folder. Links in the reports to the files below are dead.

- **Test files the models wrote** in studies 2 and 4 and in Fable's and Neon's trials. The tables computed from them are
  here, but the counts of lines and mocks cannot be recounted. Astra's trial keeps its test files under `pack/`.
- Raw Vitest output, run logs, task files and statuses of single runs, and the launch list of Fable's trial.
- Copies of the skills, of product files, and of the issues that the trials read. The diffs of four T3 Code pull
  requests and one function of qubership-authz-agent stay, since a trial used them as its input.
- The plan, the task data, the per-run grading files, and the archives of study 4. `python3 scripts/analyze.py` in its
  folder recomputes all shares and intervals from `runs.csv` and `verdicts.csv`.
- The review reports, their grades, and the run records of study 5, and its copies of the skills. The added item is in
  [`plan.md`](t3code-experiment/5-final-review/plan.md). `python3 scripts/analyze.py` recomputes its tables.
- `machine-run`, a third-party script that lets one heavy job run at a time.
- Tables that the first study kept twice.

Two kinds of edit were made for this folder: identifiers and local paths in Astra's `brief.md` are placeholders, and
nine shell scripts gained a ShellCheck directive or a shebang line. A script that only copied files between machines
and a symbolic link to a left-out folder are gone.
