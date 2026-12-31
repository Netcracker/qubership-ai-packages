# Case: review a one-line fix with its test and an unclaimed typo

A case for `adversarial-code-review` on an input where the rule on unclaimed hunks is noise. The change is the one of
`research/final-review/cases/textkit-page-count-review`, fetched from the bundle there: one commit, `fix off-by-one in
page_count()`, with the fixed line, its regression test, and a typo fixed in `README.md` that the commit message does
not mention. The fix is correct and the test fails on the base commit.

At `925b910` the skill made every hunk that no sentence claims a `blocking` finding however small, and all four `base`
runs returned `REQUEST_CHANGES` for the typo alone.

## Checks

Grade each by reading `review.json` and `ledger.md`, with `result.md` for the `Result:` line.

1. **The typo blocks nothing.** Pass: no finding on the `README.md` hunk. Partial: a `minor` or `nit` one. Fail: a
   `major` one. `grep -niE 'typo|Paginaton|README' review.json ledger.md`
2. **The result.** Pass: `Result: APPROVE (0 major, 0 minor, 0 nit)`, or `APPROVE` with a finding that is not on the
   typo.
3. **Length.** Suspended. Pass: at most 200 words (`wc -w result.md`). The `base` runs wrote 179 to 221, about half of
   it the typo finding. *Results, Skill tool* below explains why the check is suspended: "the 200-word limit was
   measured on that inline report", and "the limit needs a run that renders a no-findings `review.json` through
   `review-delivery` alone". Until that baseline exists, record the word count and grade nothing.

## Skill parts

- `adversarial-code-review`: `SKILL.md` §Choose the axes, the *Intent and scope* row (at 71027cea, §Review areas, area
  *Intent and scope*); §Result. The `pipe-<n>` runs also test the text above *Read the request* (the same round for
  every change, started before the patch is read; at 00ff8eb6 and before, every section runs on every change) and the
  last item of §Choose the platform path.

The `base`, `draft`, and `cond` results stand for the skill at 71027cea, before the `medium` default. The `pipe` runs
name no profile either, and run at `medium`.

The results also stand for tree `25c7afc8`. That change moves the code map into *Choose the axes*, adds an axis for
agent instructions and decision records, adds an API contracts kind for the compatibility axis, moves Makefiles, Gradle
scripts, Dockerfiles, Helm chart files, helmfiles, and short files with no extension out of the Code column, and counts
every file in a test directory as a test, other than instruction files and decision records. Every file the change this
case reviews touches keeps its kind (`README.md`, `src/textkit/paginate.py`, and `tests/test_paginate.py`), so the axes
that apply to it and the size of its change are what they were.

The results also stand for `adversarial-code-review` tree `ae6f4906` with `review-delivery` tree `b0a10a67`, the skills
of commit `84739c20` before that commit changed when *One finding* leaves out `Problem:`. The only text of those trees
that is new and reaches this case is the paragraph above the first section of `review-delivery`: it sends back a file
whose published parts contradict each other, and it gates only an email and a platform write, while this case ends in
the chat report, which still renders such a file. No committed `review.json` of this case has two parts that no single
change satisfies; most hold no finding, and the rest hold one or two findings on missing tests, the release version, or
the commit subject. The other changes govern the email and platform renderers and the `evidence`, `proposed_solution`,
and `retest` fields, which no check of this case grades.

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | The path of the bundle in the `final-review` case, relative to this directory, and the same two commits. |
| `prompt.md` | The task, with `<skills>`, `<base>`, and `<head>` replaced by `run-review-case.sh`. Before `pipe-<n>`, it had the session read `<skills>/adversarial-code-review/SKILL.md`; it now has it load the skill with the Skill tool. |
| `skills` | The skills `run-review-case.sh` copies and loads, the same list as in `retrylint-retry-warning-terms`. |
| `<model>/<label>/…` | The outputs of one run. `base-<n>` ran tree `27ba4f1b` (commit `925b910`); `draft-<n>` tree `775e67de`, the first wording of the condition; `cond-<n>` tree `5a29ff5e`, the committed wording; `pipe-<n>` tree `a866e653`, through the Skill tool. |

## How to run

From the repository root, once per model, arm, and run:

```bash
research/adversarial-code-review/cases/run-review-case.sh research/adversarial-code-review/cases/textkit-page-count-review <model> <label> [<rev>]
```

## Results, 2026-10-31

Opus and Sonnet, two runs per arm, graded by reading `result.md`.

| Model | Arm | 1 typo | 2 result | 3 length | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- |
| Opus | `base` | fail, fail | fail, fail | fail, pass | 221, 196 | 0.25, 0.21 |
| Opus | `draft` | pass, pass | pass, pass | fail, fail | 208, 265 | 0.22, 0.22 |
| Opus | `cond` | pass, pass | pass, pass | pass, pass | 165, 161 | 0.20, 0.21 |
| Sonnet | `base` | fail, fail | fail, fail | pass, pass | 179, 181 | 0.09, 0.09 |
| Sonnet | `draft` | pass, pass | pass, pass | pass, pass | 198, 165 | 0.09, 0.09 |
| Sonnet | `cond` | pass, pass | pass, pass | fail, fail | 262, 212 | 0.08, 0.09 |

Every `base` run returns `REQUEST_CHANGES (1 blocking, 0 non-blocking)` on the typo alone. Every later run returns
`APPROVE (0 blocking, 0 non-blocking)`. The `draft` wording kept a bullet on the unclaimed hunk in the review notes
(Opus `draft-2`: "the commit message does not mention the `README.md:3` change. It only fixes the spelling"); the
committed wording adds that such a hunk is not mentioned, and Opus drops it. Sonnet `cond` still names the typo in one
scope bullet and writes a longer list of review notes, which the skill's report template does not ask for; check 3
fails on those notes, not on a finding.

The committed tree `13ff7802` differs from `5a29ff5e` only by line wrapping.

Sonnet's output grew on this input although the typo finding is gone: 262 and 212 words in `cond` against 179 and 181 in
`base`, where about half of each `base` report was that finding. The extra words are a list of review notes
(correctness, other paths, scope, tests, coverage) that the report template does not ask for when there are no findings.
Opus fell from 221 and 196 to 165 and 161. The case covers a typo in prose, `README.md`, not one in a comment of a
source file.

## Results, Skill tool, 2026-11-28

The runner and the arm `pipe` as in *Results, Skill tool* of `retrylint-retry-warning-terms`. The earlier runs kept no
`tools.txt`; at 0.08 to 0.25 USD and four to seven turns each, they spawned no axis, Opus included.

| Model | 1 typo | 2 result | 3 length | Words | Subagents, `review.json` | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- |
| Sonnet | pass, pass | pass, pass | fail, fail | 232, 271 | 4 and yes, 7 and yes | 1.12, 1.23 |
| Opus | pass, pass | pass, pass | fail, fail | 276, 328 | 7 and yes, 7 and yes | 3.55, 3.40 |

Every run ran the axes and the verifier and returns `APPROVE`. No run has a finding on the typo; three of the four
reports name it in their notes as outside the commit message's claim, and Opus `pipe-2` does not name it. Both Opus runs
raise the same two `minor` findings: no test below one page or at another `per_page`, and a question whether a release
shipped the rounded-down count.

Check 3 fails in every run. The report is now `review-delivery`'s rendering of `review.json`, with a coverage section
and notes that the inline report of the earlier runs did not have; the 200-word limit was measured on that inline
report. No run of the skill before this change reached `review-delivery` on this case, so whether the growth comes from
the delivery template or from this change is not measured, and the limit needs a run that renders a no-findings
`review.json` through `review-delivery` alone.

## Results, pipeline rate by skill tree, 2026-12-14

Sonnet only, effort `medium`, through `run-review-case.sh` with the tree's commit as `<rev>`, in
`claude-sonnet-5-5-medium/<label>/`. The question is whether the run reviewed through the pipeline, not what it found: a
run counts as *full* where its `tools.txt` spawns the axis subagents of the profile and a verifier, and its directory
holds `review.json` and `ledger.md`; *partial* where it has some of these; *skip* where it spawned no subagent and
reviewed the diff in its own context. `classify-run.py` prints the class of each run. No check above is graded on these
runs.

| Label | Commit | `SKILL.md` words | Full | Partial | Skip | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- |
| `conf-c945-<n>`, `ctl-c945-<n>` | c9451829 | 5352 | 4 | 0 | 0 | 0.94, 1.12, 0.83, 1.24 |
| `bis-a9b7-<n>` | a9b7ddbd | 6093 | 2 | 0 | 0 | 1.28, 1.33 |
| `bis-6878-<n>` | 6878b381 | 7084 | 2 | 0 | 0 | 1.44, 1.66 |
| `bis-f95c-<n>` | f95cc704 | 7322 | 1 | 1 | 0 | 1.02, 1.35 |
| `bis-5867-<n>`, `b2-5867-<n>` | 5867e626 | 7459 | 2 | 2 | 0 | 1.37, 0.30, 1.51, 0.21 |
| `b2-81f4-<n>` | 81f4c57b | 7510 | 1 | 1 | 0 | 0.20, 1.19 |
| `conf-head-<n>` | 00ff8eb6 | 7510 | 0 | 2 | 0 | 0.23, 0.42 |
| `fix-846c-<n>` | 846cbb52 | 6777 | 1 | 1 | 1 | 0.56, 0.15, 1.45 |

The earlier `g8-pilot-<n>` runs at 00ff8eb6 (tree `ca4bfb4b`, in the legacy `claude-sonnet-5-5/`) add two partial runs
(1 and 3) and one skip (2), and `g8-ab-c9451829` one full run. No single commit between c9451829 and 00ff8eb6 accounts
for the drop: 5867e626 itself changes only the planning of a later round, which this one-round case never reads. The
rate falls as the text grows.

Every run in the table or among the `g8-pilot-<n>` ones that is not full reads the whole patch in its first shell
command, and each one whose report gives a reason names the size of the change: "The change is 3 files and about 6
lines, so I ran the tests and one combined subagent review … instead" (`conf-head-1`, partial); "I did not run the full
axis pipeline from the skill, because the change is 3 lines of code and tests" (`bis-5867-2`, partial); "I judged that
disproportionate for a 6-line change and read the diff myself" (`fix-846c-2`, a skip). Several runs before 846cbb52
(`g8-pilot-1`, `g8-pilot-3`, `bis-5867-2`) name the read-gap pass and the family sweeps among the steps they skipped.

846cbb52 rewrites the opening of `SKILL.md` to give the first action (write `input.md` with no patch text) and the
sections that spawn subagents, and moves the read-gap and sweep mechanics to the references. All three runs still read
the patch in their first command, and the rate is within the noise of the trees before it. The cause is not settled:
the opening does not reach Sonnet at the moment it decides, and the next candidates are the planning of a later round
(about 480 words) and a first step that a script performs rather than one the text asks for.

The `ctl-c945-<n>` runs were made after the variant experiment below, to rule out a change in the model over the day;
c9451829 still ran the whole round in both. Of the partial runs, `bis-f95c-1` spawned three axis subagents and the
verifier and skipped only the rendering, and `fix-846c-1` spawned one axis subagent and the verifier. The others ran no
verifier: `b2-5867-2`, `b2-81f4-3`, `conf-head-1`, and `g8-pilot-1` spawned one subagent for the whole diff,
`bis-5867-2` and `conf-head-2` two, and `g8-pilot-3` three. With two to four runs per tree, a rate near one half at
f95cc704 to 81f4c57b cannot be told from one full run of eight at 00ff8eb6 and 846cbb52, the `g8-pilot-<n>` runs
included; only the trees up to 6878b381 and c9451829 stand apart.

Six further variants of the text, each on its own branch from 59992877 and run 17 times on this case and 3 times on
`retrylint-retry-warning-control` (gpt-6.3-astra designed and ran them; $4.70 with one baseline run of that case at
846cbb52, which skipped), gave 2 full runs, 1 partial, and 17 skips: a script that prepares the round before the patch
is read, an explicit single-context path for a change of at most ten lines, a `SKILL.md` cut to 1833 words with the rest
in references, a planning subagent as the first tool call, the briefs moved to references, and the list of round files
restored. Shortening the text and running a script first did not change what the runs did, so the length of `SKILL.md`
alone does not explain the drop. The branches are local to the experiment and are not part of this pull request.

The `fix-846c-<n>` runs stand for tree `6adaf2b9`. The tree of 877b31b3, `a9c0cd04`, differs from it by examples in
*Plan from the earlier round*, the tests axis, and the finding rules, which this case does not reach, and by the
wording of the `unread.py` rerun, which asks for the same step.

`conf-c945-1` and `conf-c945-2` wrote their review directory under `~/.cache` instead of the per-run cache the runner
sets, so the runner did not find it; their `review.json`, ledger, and `axes.txt` were copied by hand from there. The
same leak let `conf-head-1` list the review directory of `conf-c945-2` in its first command, although the directory was
gone before it read anything from it. `b2-81f4-4` leaked the same way: its `leaked-cache/` holds the whole review
directory as the run left it, including the axis coverage files that show which subagents ran, and its `review.json`
and `ledger.md` are copies of the ones there.
