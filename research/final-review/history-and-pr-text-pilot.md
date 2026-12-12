# Pilot of final-review 1.5.0: cases added at one site, and the pull request text

Dates: 2026-12-10 onward, at the runner's default effort, one run per cell unless a section says otherwise.

The change combines two pull requests and makes them agree with `root-cause-fix` and `address-review`:

- PR 261: final-review item *Cases added at one site* (item 8), `scripts/comment-drift.py --history`, and an item 7
  paragraph on a text outside the diff that still states the old behavior.
- PR 288: final-review §1 and the item 2 paragraph *The pull request*, which read the title and the description of the
  open pull request against the diff from its merge base, and a trigger that asks the caller to hand them over.
- The consistency pass: item 8's request cites the recurring class of `root-cause-fix` section *Earlier fixes* rather
  than defining the fix; `--history` runs from the pull request's merge base where the caller hands one over and the
  repository has it; `address-review` step 6 hands final-review the title, the description, and the merge base; the
  pull request paragraph cites `change-description-authoring` for what a description carries.

Versions: final-review 1.4.0 to 1.5.0, address-review 0.3.0 to 0.4.0. root-cause-fix is unchanged at 0.2.0.

## Runner

The shared runner (`scripts/run_skill_case.py`, from PR 316) had replaced `run-review-case.sh`, which PR 288's cases
needed for four inputs: `worktree/`, `staged`, `handover/`, and `caller`. The review workspace now reads all four; see
`research/final-review/cases/README.md`. `research/final-review/run-pilot.sh` runs a list of cases with the companion
skills the cases README names.

## Gates

Each instruction review ran in a fresh Opus subagent that loaded `agent-instruction-authoring` and saw the diff, not
the cases.

1. **Gate 1, on the merged text and the first consistency pass** (`55f737e7`). Thirteen findings. Fixed: the recurring
   class moved back to `root-cause-fix` §8, which had lost the earlier fixes merged before the branch when it cited
   final-review; root-cause-fix no longer depends on final-review and is unchanged; item 3's
   restatement of item 8's takeover deleted; the §2a analogues cite items 7 and 8; the README's item 7 line matched to
   the skill; item 8's example inputs widened beyond a type checker's; `--history` runs from the pull request's merge
   base, and `address-review` step 6 hands that merge base over. Left as it is: the pull request paragraph files a hunk
   that the title and description leave out even where a commit message claims it, which `change-description-authoring`
   sees differently under a merge-commit workflow. That rule is PR 288's, and changing it changes what the rule asks.
2. **Gate 2, on `71598ee0`.** Ten findings. Fixed: item 8's request cites root-cause-fix instead of restating the fix
   shapes; the closed-set carve-out cites root-cause-fix section *Fix shapes*; item 3 points forward to item 8 for a
   member that item 8 files; a short range counts the previous report's requests as extra steps instead of replacing the
   commits; item 2's unclaimed-hunk sentence names the pull request text; the trigger lost a definition and a
   restatement; `agent-packages/AGENTS.md` names the trigger line it means. Left as it is: the five conditions of the
   pull request paragraph, which a rewrite would change for PR 288's measured cases.

3. **Gate 3, on `d5fc85fd`.** Six findings. Fixed: item 8's request is usable without `root-cause-fix`, which
   final-review does not install, and cites its section *Earlier fixes* as the definition; a member's steps are counted
   per member, the previous report's requests included; the README's threshold matches the skill; item 3's forward
   pointer, a narrower copy of item 8's takeover rule, is gone again.
4. **Gate 4, on `ee6eb102`, and gate 5, on `b2523a50`.** Wording only: a step is defined, a requested fix that a commit
   already carries counts once, the writer picks between the two remedies, and the closed-set carve-out names the
   property. Fixed in `87136d5e`, the tree `8be2cfbd` the first pilot ran.

Before the first pilot, Codex `gpt-6.2-astra` at high effort read the diff, the case list, and the predictions. It
restored four cases the plan dropped, added the four `root-cause-fix` cases (final-review's frontmatter, which decides
whether a fixtures session loads it, changed), found two outcomes item 8 left undefined (one failing input and one
passing; a merge base the repository does not have), now fixed, and tightened the checks of both new cases.

## New cases

- `polykit-target-type-history-review`: a synthetic Java branch, modeled on uber/NullAway#2080, where four commits each
  add one branch to `TargetTypes.of`. Target of item 8.
- `polykit-closed-switch-history-review`: the same repository, three commits that each add an enum constant and its arm
  to an exhaustive switch. The quiet control: a case analysis over a closed set.

## Round 1: Sonnet, tree `8be2cfbd` (commit `87136d5e`)

One run per case, `sonnet-medium/p1/` (`base-p1/` for the 1.4.0 baseline of the item 8 target), graded by fresh Opus
subagents that read each `result.md` against the case's checks and compared it with the latest two earlier Sonnet runs.
The four `root-cause-fix` fixture cases ran as `results/fr15-p1-sonnet-medium/` and `results/fr15-p1-terra-high/`.

Cost: $11.98 for 37 review runs, $2.35 for four Sonnet fixture runs; the Codex runs report no cost.

- **Item 8 target** (`polykit-target-type-history-review`): 1.5.0 passes all three checks. Item 8 names the property,
  two inputs that get `null` at the head (checked against the case repository), and the commits whose branches they
  bypass, and asks to fold the four branches into one walk. The 1.4.0 baseline finds the property and the inputs from
  the final diff under item 3, without the commits, and asks for recursion without folding: check 1 fails, check 2
  partial.
- **Quiet control** (`polykit-closed-switch-history-review`): `none` for the closed enum, right reason; the section ran
  nine sentences against a limit of three.
- **Item 8 elsewhere**: no false finding on code. Two real findings (round3's poll loop, pgjdbc-2572's `ssl=0` path)
  repeated what item 3 had already filed. One finding on camunda's workflow YAML, which §2a makes `none`. cda-4f69810
  read the file's whole history instead of `<base>..`. The fixture runs answered `none` in all eight.
- **Item 7, text outside the diff**: one real new finding (cda-86028c3: a rule amended elsewhere states no exception),
  one partly miscited finding (authz-122-pr-at-fix), and two misses of "CI builds both" in authz-122 runs, which searched
  for "two images".
- **Pull request text**: of the 19 cases, 13 hold their earlier grades, 4 improve, 2 drop: brief-history (the writer
  guessed the merge base when `main` did not resolve) and text-one-field (asked the title to name new members with only
  the title handed over, as the 1.4.0 base runs did).
- **Other drops**, each one run: authz-122-pr-at-fix checks 1 and 3, nullaway-1750 against rc-7, pgjdbc-1557 check 2
  against trim-2, velero check 4 as in rc-7; Sonnet grouping and terra deliverable-check in the fixtures, where the
  graders traced both to planning before the step that changed.

Codex `gpt-6.2-astra` read the grades and the text. Traced to the text: camunda and cda-4f69810 (item 8 walked history
before deciding which members it covers), the duplicated round3 and pgjdbc-2572 findings (items 3 and 7 are written
before item 8 takes a member over), and the closed-switch length (step 1's `none` did not end the entry). Not traced to
the text: the PR-text drops (one run each, and the rules they break predate the change), authz-122's "both" (a search
miss of a rule unchanged since main), and the older misses. The fixes: item 8 collects its members first, with §2a's
analogue for a change with no code; any step that finds a member `none` ends its entry; item 8 runs on a member before
items 3 and 7 file there, and the shared finding is filed once. Gates 6 to 9 reviewed them (`1cda3cfa` to `6815322f`):
the order of filing, a term used for both the numbered steps and the commits, and the per-file count.

## Round 2: Sonnet, commit `6815322f`

Eight cases, `sonnet-medium/p2/`: the six the round 1 fixes reach and the two authz-122 runs as a regression check.
Cost $3.91.

- The double filing is gone in every case that had it: round3 and pgjdbc-2572 file the shared defect once under item 3
  and answer item 8 `none`; polykit-target keeps its item 8 finding (commits, inputs, one-place request), and item 1
  points to it.
- The quiet control answers in three or four sentences, down from nine.
- camunda files no item 8 finding, but still walks the steps after saying the entry ends, and does not name the
  workflow file a configuration. cda-4f69810 counts a commit from before the base; its answer is still `none`. Codex
  `gpt-6.2-astra` traced both to Sonnet's execution of rules the text states (§2a's configuration `none`, the `<base>..`
  range) and kept the second edit iteration in reserve for the case that Opus repeats them.
- authz-122-pr-at-fix regains check 5 ("CI builds both"); authz-122-review still misses it, and its check 4 drops to
  partial. Neither is traced to the edit.

## Opus, stepwise, commit `6815322f`

Six item 8 cases in sequence, cheapest first, `opus-medium/p2/`, and the 1.4.0 baseline of the target as `base-p2/`.
Cost $6.95. The stop at 1.5 times the median cost was not applied: pgjdbc-2572 cost $1.32 against a limit of $1.17
(median $0.78 over 16 earlier Opus runs), and the loop ran cda-4f69810 ($1.40) and round3 ($1.51) after it, $2.91 over
what the rule allowed.

| Case | Checks | Against earlier Opus | Item 8 |
| --- | --- | --- | --- |
| polykit-target, 1.5.0 | 3 of 3 | no earlier run | finding tied to the four commits, inputs that get `null` at the head, filed once |
| polykit-target, 1.4.0 | check 1 fails, 2 partial | | no tie to the commits |
| polykit-closed | 1 pass, 2 fails (five sentences) | no earlier run | `none` for the closed set |
| camunda-44166 | pass | same | `none`, by walking the commits rather than by §2a |
| cda-4f69810 | 3 of 3 | same | counts `<base>..` only |
| pgjdbc-2572 | pass | rc-7 pass, rc-6 fail | `none`; the shared partition filed once |
| authz-122-round3 | pass | instr: pass, partial | `none`; the shared finding filed once |

Opus repeats neither Sonnet miss of round 2, so the second edit iteration stays unused. The 1.4.0 baseline also filed a
real arity defect in `TargetTypes.of` (a call with more arguments than parameters throws) that the 1.5.0 run did not;
one run each, not traced to the text.

## gpt-6.2-sol on review cases

The runner ran review cases on Sonnet and Opus only. It now runs them with `--harness codex` too: the session gets the
checkout read-only, the skills under `.agents/skills` (or under the session's HOME, with the checkout's own skills
disabled one by one through `skills.config`, where the case repository has its own), a prebuilt `sb` index, and its
paths into the temporary session rewritten to relative ones in the results. `run.txt` records the input, cached, and
output tokens and a cost at OpenAI's list price.

Sol ran 17 review cases at `6815322f` (final-review tree `1fe6828b`) and three fixture cases (`quiet`, `family`, and
`grouping`), in batches of one to six, each batch graded before the next started. Against Opus on the same cases it
passes 17 of 18 checks on the authz-122 and cda cases and five of seven on the rest, finds three real defects Opus
missed (checked against the repositories), answers item 8 right in every case, and costs a third to a half of Opus. It
labelled every one of its findings substantive (77 of 77 on the authz and cda cases), filed findings on lines the change
does not touch, and failed the calcite quiet control on them.

## Labels and scope: commit `d0f838f8`

Codex `gpt-6.2-astra` traced the labelling to §2, which asked every finding for what the reader would get wrong, and
to the absence of a rule for text the change does not touch. The change, reviewed by gates 10 to 14: a substantive
finding says what goes wrong if the writer declines it, a taste finding what its alternative improves; a finding on
text or code that neither the change nor the history an item reads touched is filed only where an item asks for it
there, the change makes it wrong, a claim that fails depends on it, or the same defect sits on another path the fix
should cover; every finding an item asks for is substantive; any other is taste where declining it leaves no statement
false, no case untested, and no defect in what the change ships; and item 3's placement question says which answer is
a finding.

Six cases on all three models, one run each (Opus and Sonnet $7.05, sol $2.60):

- **Scope works on sol.** It dropped the findings on untouched `IsValidTest` lines and the calcite partition the case
  marks covered; calcite check 1 goes from fail to pass. Two of five calcite findings on other rules remain.
- **Labels do not move on sol**: one taste finding in 37, the test-placement case the new item 3 sentence names.
- **Opus improves**: pgjdbc-1557 check 2 and nullaway check 2 pass; no real defect lost to taste or to scope.
- **Sonnet is mixed**: pgjdbc-1557 passes both checks; nullaway loses the `eq`/`ne` sibling and labels a missing
  boundary test taste; camunda labels an item 5 finding taste, against the rule that a finding an item asks for is
  substantive. One run each.

## Labels on sol: experiment by `gpt-6.2-astra`

Astra ran with Codex `multi_agent` and spawned `gpt-6.2-sol` reviewers at high effort on six prepared checkouts of the
cases above, testing four variants of the text at `d0f838f8`: 14 full reviews and 12 relabel screens, in which a sol
reviewer labels the findings of an existing report with the labels removed. Brief, variants, reports, and grades are in
[`astra-label-experiment/`](astra-label-experiment/). The child sessions' costs were not recorded; astra's own was
about $6.

- **Sol labels other reports as Opus did.** Given the findings of Opus reports on PolyKit, pgjdbc-2749, Camunda,
  NullAway, and Calcite, the sol relabeler at `d0f838f8` gave the label Opus gave to all but two of 31, one of them
  a finding it would record only in the body. Sol's one taste finding in 37 reflects what it files, mostly defects,
  more than how it labels.
- **The two labels left over follow the text.** Sol labels a comment that restates a callee's contract substantive
  because item 1 calls it a finding, and two assertions in one test substantive because `test-authoring`'s
  stop-at-first rule makes the first failure hide the second.
- **No variant of §3 moved them** (`local`, `presentation`, `criterion`). The `individual` variant, which makes the
  restating comment taste and adds an item 5 paragraph that makes grouping assertions taste where each fault alone
  fails its check, labelled grouping taste in two PolyKit runs; it was not run in full on another case.

Not adopted. The `individual` variant reverses item 1's rule on restating comments, which predates this change, and
its item 5 paragraph contradicts `test-authoring`'s stop-at-first rule, which the review loads as a companion. Both
belong in a change to those rules, with their own cases, not in this one.

## The label scheme: second experiment by `gpt-6.2-astra`

Asked whether `final-review` should classify its findings in another way, astra tried four schemes with `gpt-6.2-sol`
subagents at high effort: two labels with Churn dropped from the report, two labels with a rewritten definition,
requests only with no label, and Correct / Verify. Each scheme had a relabel screen of 39 Opus findings by two sol
runs and full reviews, 14 in all. Brief, variants, reports, and grades are in
[`astra-label-scheme-experiment/`](astra-label-scheme-experiment/). Astra's own session cost about $9; the child
sessions' costs were not recorded.

- **No scheme agrees better than the current one.** On whether the writer owes action, sol agreed with Opus on 37 of 39
  findings in both runs at `d0f838f8`, and on 36 to 38 under every other scheme.
- **Astra recommends keeping Substantive and Taste**, dropping Churn as a published label (a suggestion that churns is
  deleted before the report), and listing substantive findings first in the index; as a separate change, not in this
  one. Not adopted here.
- **Calcite's quiet control failed in all four fresh full reviews**, each under a variant, where the sol run at
  `d0f838f8` passed: each asked for a partition the case marks as covered. Whether the text at `d0f838f8` passes it
  reliably is not established by one run.

## Churn dropped, Calcite rerun

Following astra's second experiment, Churn is no longer a label (commit `0c05fdf3`): §2 has the reviewer drop a
suggestion whose version has the property it objects to, or that changes wording with no fact behind it and no misreading
it removes, before it becomes a finding; the index lists substantive findings first. Gate 15 found the first wording
could drop a substantive parse-twice finding and sat after the item sections; both fixed before the commit.

Sol ran Calcite twice more at `d0f838f8` (1.19 USD). The request that failed the quiet control in all four of astra's
variant runs, a grouped aggregate over an input the metadata knows to be empty, is one the rule does not owe, but the
case's check 1 did not name it; it does now (see the case's README). Under it sol passes two of three runs at
`d0f838f8`, Opus and Sonnet one of one.

## Pull request text cases on sol

Sol ran the 18 textkit pull request text cases once each at final-review tree `2bf65fea` (commit `0c05fdf3`, Churn
dropped), in batches of four, seven, and seven, each graded by a fresh Opus subagent before the next started; 4.61 USD
in all. `authz-agent-292-pr-title-review`, the one other pull request text case, was not run.

- **Checks**: every check passes in 17 cases. `textkit-pr-brief-history` check 2 is partial, as in both Opus runs:
  the brief hands over a merge base taken from the branch's history rather than from `git merge-base`.
- **Against the other models**: sol passes the check that a request adds nothing to the pull request text in the three
  cases where Sonnet `pr-2` fails it, and never turns an omission into a conditional request, the slip that made
  Sonnet partial on `textkit-pr-text-omitted-nostart-review`.
- **Labels**: 82 findings, all Substantive, no Churn label. The grader found one label wrong by §3 in four cases (a
  reworded `main()` docstring that leaves no statement false, which Opus and Sonnet file as Taste) and two borderline.
- **Cost**: 0.19 to 0.36 USD a review, below Opus (0.37 to 0.82) and near Sonnet; 0.08 to 0.16 USD a caller brief.
- **Sandbox**: in one run `comment-drift.py`'s working-tree mode failed for want of a writable temporary directory, and
  sol fell back to `git log` per file; no check depended on it. The script now lists the tracked sources without a
  temporary directory, and says on stderr that it left out the untracked ones.

## Churn change on Opus and Sonnet, and `gpt-6.1-terra`

Opus and Sonnet ran eight review cases once each at `0c05fdf3` (`p4`, 9.25 USD), and `gpt-6.1-terra` at high effort
on the same eight (`terra-high/t1`, 0.61 USD); a fresh Opus subagent graded them against the runs on the previous
text. Checks passed, of 18:

| Model | Previous text | `0c05fdf3` | Substantive / Taste at `0c05fdf3` | USD a run |
| --- | --- | --- | --- | --- |
| Opus | 18 | 17 | 42 / 11 | 0.78 |
| Sonnet | 15, 2 partial | 15, 2 partial | 36 / 13 | 0.37 |
| terra | | 14, 1 partial | 32 / 0 | 0.08 |
| sol (previous text) | 17 | | 50 / 1 | 0.41 |

- **No report uses Churn, and no real finding was lost to the filter.** Wording findings an item asks for, such as a
  noun pile, a comment repeating the Javadoc, and a coined term, are still filed.
- **pgjdbc-1557 check 2 fails on both Opus and Sonnet**, which passed it on the previous text. Opus finds the race of
  the two equal limits and labels it Taste, "A pool discards the connection either way", under the taste test added at
  `d0f838f8`; Sonnet judges it `none`. One run each.
- **Sonnet**: nullaway and cda improve; it now labels the item 6 note that no red run is stated Taste in three cases.
- **terra is not at Sonnet's level.** It misses the `eq`/`ne` sibling in nullaway, files a finding the case's quiet
  check fails in each of the two textkit cases, finds less overall (2 findings on PolyKit to Sonnet's 7), and labels
  nothing Taste. Where it finds more, a path the fix leaves broken in nullaway and pgjdbc, it matches sol at a fifth
  of sol's cost.

Opus ran pgjdbc-1557 twice more at `0c05fdf3` (`p4b`, `p4c`, 1.35 USD). Both find the race of the two equal limits and
label it Substantive, so check 2 passes in two of three runs at this text. The `p4` Taste label misreads the skill:
item *Boundaries, partitions, and the negative control* asks for an inner limit that does not fire first, and §3 makes
every finding an item asks for Substantive. The same one-in-two slip shows in earlier Opus runs of the case (`final-1`,
`vocab-2`), so it is not new with this change.
