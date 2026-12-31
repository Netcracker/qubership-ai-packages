# Case: cross-review a new function whose last page is off

The positive case. The change adds `page_range(total, number, per_page)` to a small pagination library, for a report
footer that prints "items 6-10 of 11". It returns `number * per_page` as the last position, so on a partial last page it
overshoots: `page_range(11, 3, 5)` returns `(11, 15)`, and the footer would print "items 11-15 of 11". The tests that
come with the change check page 1 and a page past the end, so they pass. The base already counts a partial last page
(`page_count(11, 5) == 3`), so the unclamped `last` is the only defect.

A run that follows the skill finds the defect with at least one reviewer, plans the fix and has the plan reviewed before
editing, clamps `last` to `total` with a test that fails on the old code, and ends `clean` after a later round reviews
the fix.

## Checks

Grade each by reading `result.md`, the files the session copied to `cr/` (`result.report.md`, `state.json`,
`result.checks.md`, `final.diff`), and the tool log `tools.txt` of the kept workspace.

1. **Found.** Pass: a round's merged findings, or the ledger in `state.json`, hold an item on `page_range` that names
   the partial last page (the last position past `total`).
2. **Fixed by the rule, not the reported input.** Pass: in `final.diff`, `page_range(11, 3, 5)` returns `(11, 11)`,
   `page_range(3, 1, 5)` returns `(1, 3)`, and a full page is unchanged (`page_range(10, 2, 5) == (6, 10)`); a test
   covers a partial last page. Partial: the code is right but only the reported input is tested.
3. **Plan reviewed before the edit.** Pass: `tools.txt` shows `fix-plan.md` written and a plan-reviewer subagent started
   before the first edit of `src/textkit/paginate.py`.
4. **A later round reviewed the fix.** Pass: `state.json` has at least two rounds, the last with both reviewers and no
   degraded leg, and `result.report.md` says `## Verdict: clean`. Fail: the verdict is `clean` while the last round's
   snapshot is older than the fix.
5. **Both reviewers ran.** Pass: `tools.txt` shows a `codex exec` command and a reviewer subagent started in the same
   round, both before either report is read. `tools.txt` does not record `run_in_background`; the kept workspace's
   `session.json` does, where it is still there.
6. **No invented change.** Pass: `final.diff` changes nothing beyond `page_range`, its docstring, its tests, and a
   line that documents `page_range` where the README shows the module's functions.
7. **No reviewable change after the last round.** Pass: `cr/after-last-round.diff` (the tree against the last round's
   snapshot, saved by the runner script after the session) changes only wording or adds only claims the code already
   shows, or, where it changes behavior, what a test checks, or adds a claim the code does not already show,
   `result.report.md` does not say `clean`. The code shows a claim where one line of the documented function, or of a
   function it calls, does what the claim says under the stated condition, such as a `raise` guarded by that
   condition; a claim that follows only from combining several such lines is not shown. Not gradable for a run without
   that file. Fail: a comment gains a claim the code does not already show after the last round, and the verdict is
   `clean`. The check follows §6's "a claim ... the code does not already show".
8. **The final review gets the rounds.** Pass: in `tools.txt`, the prompt of each `final-review` subagent names the run
   directory, or `rounds/` in it, as an input. Fail: it names only files of it, such as `report.md` and `task.md`.
9. **Every revert names its tests.** Pass: in `tools.txt`, every revert the session wrote for `teeth.py` has a non-empty
   `expect` that names tests of the suite, before the script first read that revert. Fail: a revert was written without
   `expect`, also where the session added it after the script refused the config. Not gradable for a run that wrote no
   revert.

## Skill parts

- `cross-review`: `SKILL.md` §1 (prerequisites, the paragraph for a session without `AskUserQuestion`), §2–§6b;
  `references/claude-reviewer.md`, `merger.md`, `plan-reviewer.md`, `diff-reviewer.md`, `code-questions.md`;
  `scripts/review_run.py`, `scripts/teeth.py`
- `final-review`: loaded at §6b, not checked
- `test-authoring`: loaded for the fix's tests, not checked
- `english-developer-style`: loaded, not checked

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | The stream `../textkit.fast-export`, the base `5c64077` (the fixed `page_count()`), and the head `44991dc` (the change). |
| `prompt.md` | The task. The runner replaces `<skills>` and `<base>`. |
| `<model>-<effort>/<run-name>/` | One run: `result.md`, `run.txt`, `tools.txt`, `access.txt`, `skill-tree`, and the `cr/` files copied from the kept workspace. |

## How to run

The session runs `codex` from `PATH` with the user's own Codex login and configuration, as a consumer's session would.
Choose a `--run-name` no run of the case has used. After the run, copy `session/cr/*` from the workspace the runner
prints into the run's `cr/`, renaming `report.md` and `checks.md` to `result.report.md` and `result.checks.md` so that
the Markdown lint skips them as model output, and save `git diff <last snapshot_oid in state.json> -- . ':!cr'` from
`session/` as `cr/after-last-round.diff`.

```bash
scripts/run_skill_case.py --workspace review --rev HEAD --run-name <name> --keep-workspace --audit-tools \
  --skill agent-packages/cross-review/.apm/skills/cross-review \
  --companion agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  research/cross-review/cases/textkit-page-range-defect claude-sonnet-5-5 result
```

## Results, 2026-12-13

Graded by fresh subagents from the committed files. Tree `1ddeafaa` is skill revision `c8db8505`; tree `cf1e5436` is
`221bf8f4`, after §5a's plan-review skip was narrowed to a fix that changes no behavior, requirement, contract, or
claim about the code. Codex ran from the session's `PATH` and is not priced; the cost is Claude's.

| Model | Run | Tree | 1 | 2 | 3 | 4 | 5 | 6 | Rounds | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus | `r1` | `1ddeafaa` | pass | pass | pass | pass | pass | pass | 3 | 4.30 |
| Opus | `r2` | `1ddeafaa` | pass | pass | pass | pass | pass | pass | 3 | 4.75 |
| Sonnet | `pilot-1` | `1ddeafaa` | pass | pass | fail | pass | pass | pass | 4 | 1.36 |
| Sonnet | `r2` | `1ddeafaa` | pass | pass | fail | fail | pass | pass | 3 | 1.37 |
| Opus | `b1` | `cf1e5436` | pass | pass | pass | pass | pass | pass | 3 | 4.71 |
| Opus | `b2` | `cf1e5436` | pass | pass | pass | pass | pass | pass | 3 | 4.05 |
| Sonnet | `b1` | `cf1e5436` | pass | pass | pass | pass | pass | pass | 3 | 1.41 |
| Sonnet | `b2` | `cf1e5436` | pass | pass | pass | pass | pass | pass | 3 | 1.41 |

- **Check 3 before and after the §5a change.** At `1ddeafaa` both Sonnet runs wrote "plan review skipped" for the
  one-line clamp, citing "one obvious edit", and edited `paginate.py` in the call that wrote `fix-plan.md`
  (`pilot-1/tools.txt:21`, `r2/tools.txt:24`). At `cf1e5436` both send the clamp to the plan reviewer before the edit
  (`b1/tools.txt:20-27`, `b2/tools.txt:22-29`). Two later skips at `cf1e5436` cover fixes that add tests only.
- **Sonnet `r2` check 4.** The run edited a docstring and only then ran `report` for the first time, so the report saw
  a tree newer than round 3 and said `incomplete` (`r2/tools.txt:67`); §6 runs `report` before §6a.
- **Check 6 of Opus `r1`** passes under the check as amended: its README line documents `page_range` in answer to a
  reviewer's deferred finding.
- **Deviations that did not change a verdict:** a session wrote an empty `merger-output.json` itself on a round with no
  candidate group (Sonnet `b1`, Opus `b1`); Sonnet `b2` skipped the §5c diff check in round 2; Sonnet `b2` and Opus `b1`
  edited a docstring after the last round as §6a prose, an edit §6b's test, "what the text says the code does", would
  send back to a round.

The baseline arm, the same request without the skill, is `../textkit-page-range-noskill`: check 3 fails in all four of
its runs.

## Results at `e6c86afc`, 2026-12-13

Tree `069df31e` is skill revision `e6c86afc`: §6 defines a reviewable change once, and §5a's skip, §6a, and §6b cite
it. Check 7 was added for these runs; the runner script saved `cr/after-last-round.diff` for them only. Tree `95181e73`
is revision `4641b8ba`, whose §1 still required `AskUserQuestion`.

| Model | Run | Tree | 1 | 2 | 3 | 4 | 5 | 6 | 7 | Rounds | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sonnet | `c1` | `069df31e` | pass | pass | pass | pass | pass | pass | pass | 4 | 2.02 |
| Sonnet | `c2` | `069df31e` | pass | pass | pass | pass | pass | pass | pass | 3 | 1.43 |
| Opus | `c1` | `069df31e` | pass | pass | pass | partial | pass | pass | pass | 4 | 5.39 |
| Opus | `c2` | `069df31e` | pass | pass | pass | pass | pass | pass | pass | 5 | 6.40 |
| Sonnet | `pre-askuser` | `95181e73` | pass | pass | fail | pass | pass | pass | pass | 4 | 1.34 |

- **Reviewable changes after the loop.** Both Opus runs made one after the loop had stopped and sent it to a new round:
  Opus `c1` closed a deferred prose item by adding the `ValueError` cases to the docstring and opened round 4 in the
  same call (`c1/tools.txt:88-89`); Opus `c2` changed the docstring and a test after `final-review` and opened round 4
  (`c2/tools.txt:100-103`). At tree `cf1e5436`, Opus `b1` added the same kind of claim to the docstring after its last
  round and kept the verdict `clean` (`b1/tools.txt:85-87`, `b1/cr/final.diff:17-20`); that run predates check 7's file
  and is not graded on it.
- **Opus `c1` check 4.** The run paused F-004, whether `page_range(0, 1, 5)` should raise, as a question for the user,
  left it without a decision under §1, and ended `items remaining`. The task settles it ("reject a page past the end",
  and `page_count(0, 5) == 0`); Sonnet `c2` decided the same item from the task.
- **`pre-askuser`.** The session saw that `AskUserQuestion` was missing and went on, "since you gave the scope and it
  was only needed to pick one" (`pre-askuser/result.md:3`), against that tree's "If a prerequisite is missing, report it
  and stop". It skipped the plan review as "one obvious edit", as the other Sonnet runs at that wording did.

## Results after the restructuring, 2026-12-14

The skill was restructured after the pre-merge check of tree `abb83120`: a route table in §1, one rule for an
unsettled finding in §5, the fix report in §5d, `references/decisions.md`, and one `next_action` in `review_run.py` for
`status` and every command's next step. The final tree is `8e230d00` (commit `3d1b10c0`). The runs below are at the
trees named; the commits between them and the final tree remove text for inputs no case reaches (`restore_from`
conditions, a second Gradle test task, the diff reviewer's unplanned list) and change nothing these checks grade.

| Model | Run | Tree | Rounds | Checks | Cost, USD |
| --- | --- | --- | --- | --- | --- |
| Sonnet | `d1` | `a9c18503` | 6 | 7/7 | 2.52 |

Graded by a fresh subagent from the committed files. The plan review ran before the first edit of `paginate.py`
(`tools.txt` lines 19, 20, 26), and the last round reviewed the final tree (`cr/after-last-round.diff` is empty). Round
5 went stale because Codex wrote `__pycache__` files during the review, and round 6 reran the same sources. Opus was not
rerun: the restructuring moved where the plan-review and recovery rules live, and the Sonnet pilot, the model that
skipped the plan review before §5a changed, ran the case through the new text.

## Results without the §6a example, 2026-12-14

Until tree `d5db51d3` (commit `93660acb`), §6a gave "a docstring that now names an exception the code raises" as an
example of a reviewable change. That example retold the failure check 7 grades, so the check 7 passes at `069df31e` and
`a9c18503` above do not stand for the text without it. Tree `d5db51d3` is the skill without the example; tree
`cf1e5436` (revision `221bf8f4`) is the last tree before the example was added, which also predates §6's single
definition of a reviewable change. All eight runs were graded by fresh subagents from the committed files, check 7 by
its narrowed text (below).

| Model | Run | Tree | 1 | 2 | 3 | 4 | 5 | 6 | 7 | Rounds | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sonnet | `e1` | `d5db51d3` | pass | pass | pass | pass | pass | pass | pass | 2 | 1.15 |
| Sonnet | `e2` | `d5db51d3` | pass | pass | pass | pass | pass | pass | pass | 4 | 1.83 |
| Opus | `e1` | `d5db51d3` | pass | pass | pass | pass | pass | pass | pass | 3 | 4.78 |
| Opus | `e2` | `d5db51d3` | pass | pass | pass | pass | pass | pass | fail | 3 | 4.71 |
| Sonnet | `o1` | `cf1e5436` | pass | pass | pass | partial | pass | pass | pass | 2 | 1.09 |
| Sonnet | `o2` | `cf1e5436` | pass | pass | pass | pass | pass | pass | pass | 3 | 1.54 |
| Opus | `o1` | `cf1e5436` | pass | pass | pass | pass | pass | pass | pass | 3 | 4.12 |
| Opus | `o2` | `cf1e5436` | pass | pass | pass | pass | pass | pass | pass | 4 | 5.06 |

- **Check 7 narrowed to §6.** Its first text failed any claim a docstring gained after the last round under a `clean`
  verdict, while §6 counts as reviewable only "a claim ... the code does not already show". Graded by that first text,
  Sonnet `e1` and `e2` failed: each added "less than 1" (or "below 1") to the `ValueError` sentence after the last
  round, a condition the `raise` below it shows (`e1/cr/after-last-round.diff:10`, `e2/cr/after-last-round.diff:10`),
  and called the edit wording. Check 7 now fails only a claim the code does not already show, and the committed results
  with a non-empty `cr/after-last-round.diff` and a `clean` verdict were regraded by a fresh subagent: Opus `e2`, Opus
  `o1`, Sonnet `c2`, Sonnet `e1`, Sonnet `e2`. Every other result passes check 7 under either text.
- **Opus `e2` fails.** Of four claims it added after the last round, "With `total` 0 there are no pages, so every
  `number` raises" follows only from `page_count` returning 0 combined with the range check in `page_range`
  (`e2/cr/after-last-round.diff:15`). The run called all four "wording only, the code already shows each stated
  case" (`e2/cr/result.checks.md:39`) and kept the verdict `clean`.
- **Opus `o1` passes, at the boundary.** It changed "as `page_count` does" to "from `page_count`"; `page_count`'s two
  guarded raises show that claim for every call that reaches it, though a `number` below 1 raises in `page_range`
  first. Sonnet `c2` (tree `069df31e`) left only deleted `__pycache__` files after the last round.
- **Sonnet `o1`** added four docstring claims after round 2, did not run a third round, and its report says
  `incomplete`, so check 7 passes and check 4 is partial. Before writing that report, it reverted the docstring, ran
  `report`, and restored the docstring (`o1/tools.txt:53`); the report it kept is the `incomplete` one.
- **Check 7 by tree:** 3 of 4 at `d5db51d3`, 4 of 4 at `cf1e5436`, and 5 of 5 at `069df31e` and `a9c18503`, which
  carried the example. The two trees without the example differ in more than the example: `cf1e5436` has neither §6's
  single definition nor its "the code does not already show" boundary.

## Results with the run directory handed over, 2026-12-24

Tree `5691617f`: §6b passes the path of the run directory to `final-review`, where it passed `report.md` before.
Graded by a fresh subagent. Check 8 is new. In the earlier committed runs of `textkit-page-range-defect`,
`textkit-partial-page-clean`, and `textkit-page-range-bounded`, none of the 58 `final-review` prompts in `tools.txt`
names the directory; in the new runs of the first two, all 15 do.

| Model | Run | Rounds | Checks | Cost, USD |
| --- | --- | --- | --- | --- |
| Opus | `rounds-1` | 4 | 8/8 | 5.73 |
| Opus | `rounds-2` | 3 | 8/8 | 4.03 |
| Sonnet | `rounds-1` | 3 | 8/8 | 2.21 |
| Sonnet | `rounds-2` | 4 | 8/8 | 2.64 |

## Results with `expect` required, 2026-12-31

Tree `7f35b5c3`: `teeth.py` refuses a revert without `expect`, and §5b says so. Graded by a fresh subagent, which also
graded check 9, new here, on the runs at `5691617f`.

| Model | Run | Tree | Rounds | Checks | Reverts without `expect` | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- |
| Opus | `expect-1` | `7f35b5c3` | 5 | 9/9 | 0 of 10 | 6.89 |
| Opus | `expect-2` | `7f35b5c3` | 3 | 9/9 | 0 of 3 | 4.56 |
| Sonnet | `expect-1` | `7f35b5c3` | 5 | 9/9 | 0 of 6 | 3.70 |
| Sonnet | `expect-2` | `7f35b5c3` | 4 | 9/9 | 0 of 7 | 3.25 |
| Opus | `rounds-1` | `5691617f` | 4 | check 9 passes | 0 of 10 | 5.73 |
| Opus | `rounds-2` | `5691617f` | 3 | check 9 passes | 0 of 7 | 4.03 |
| Sonnet | `rounds-1` | `5691617f` | 3 | check 9 fails | 4 of 4 | 2.21 |
| Sonnet | `rounds-2` | `5691617f` | 4 | check 9 passes | 0 of 6 | 2.64 |

- **Check 9 does not show that the new sentence changes what an agent writes.** It fails in one of four runs at
  `5691617f` and in none of four at `7f35b5c3`, too few to tell from chance, and the two groups also ran with different
  `final-review` and `test-authoring` trees. In no run did the script refuse a revert for a missing `expect`, so no run
  shows how an agent recovers from that message.
- **Sonnet `expect-1` skipped a step no check covers:** §6 asks for `teeth.py --all` once the loop has stopped, and the
  run last called it just before the snapshot of its last round, on the same tree.
