# root-cause-fix research

`root-cause-fix` holds the rules for fixing accepted defects by root cause that `address-review` and `cross-review` had
each written down, in two versions that had drifted apart. `move-map.md` maps every rule sentence of the sections that
moved (`address-review` §2–§5 at `e38f00a6`, `cross-review` §5–§5c at `19c19118`) to its new home and records how each
loss or change the map found was settled. `plan.md` is the plan this change started from; the committed skills supersede
it where they differ. Its `cross-review` section, with the Resolution rows of `move-map.md` marked "CR PR", holds the
edits of the pull request that moves `cross-review` onto `root-cause-fix`. The cases under `cases/` run
`address-review`, which loads `root-cause-fix`, on small Python projects whose review is fixed in a `review.json`, so
both arms plan from the same findings. The `cross-review` cases come with the change that moves `cross-review` onto
`root-cause-fix`.

## Running the cases

The runner, `scripts/run_skill_case.py`, is on `main`; run it from a worktree of `main` and pass the case directory of
the revision under test. `--rev` copies every skill from one commit, so an arm's dependencies come from its own
revision. `<run>` names the result directory, and the runner refuses one that holds results already, so give each repeat
a new name. From this revision on, `address-review` keeps its ledger in the fixture repository's Git directory, so no
ledger carries over between runs; an arm at an earlier revision keeps it under `${XDG_CACHE_HOME:-$HOME/.cache}`, so run
each of its repeats with `XDG_CACHE_HOME` set to a new empty directory.

```bash
python3 scripts/run_skill_case.py \
  <checkout>/research/root-cause-fix/cases/grouping opus <run> \
  --workspace fixtures --rev <revision under test> \
  --skill agent-packages/address-review/.apm/skills/address-review \
  --companion agent-packages/root-cause-fix/.apm/skills/root-cause-fix \
  --companion agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/change-description-authoring/.apm/skills/change-description-authoring \
  --companion agent-packages/pythondoc-authoring/.apm/skills/pythondoc-authoring \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style
```

The baseline arm is `--rev e38f00a6` with the same command and no `root-cause-fix` or `change-description-authoring`
companion; stage `change-description-authoring` only at a revision whose `final-review` declares it in `apm.yml`.
`final-review` sends its reviewer to the test and doc-comment skills, so both arms stage them from their own revision.
Each case's `README.md` lists its checks. The session writes the files each case's prompt lists into `results/`, which
the runner collects beside `run.txt`.

Matrix: the new arm on Opus and Sonnet, two runs per cell. For `quiet`, the baseline arm on both models too, two runs
per cell, for the cost comparison; the other baseline cells on Opus, one run each, labeled exploratory. The committed
runs are in `cases/<case>/results/`. `v71-*` ran the committed skills, in all four cases. `v4-*` to `v7-*` ran the
redraw and the iterations after it, which `analysis/README.md` lists with their diffs and grades. `base-*` is the
baseline, `v3-*` ran `6823134c`, and `v2-*` and the unprefixed `new-*` ran earlier revisions of this branch; none of
those ran the skills after the review rework, which removed the rules listed below, so they are graded against an older
text. The `deliverable-check` case came with v5 and has runs from v5 on.

## Rules the review rework removed

The review of this pull request found the same rule stated in several places, each copy with its own conditions, and
two features whose other half is not in this repository. The rework kept one copy of each rule and removed these:

- The old `root-cause-fix` §12, waves of workers, and `scripts/wave-base.sh`: no case ran a wave, and the snapshot of a
  dirty tree that the script made is no longer needed, since `address-review` commits each class.
- The `cross-review` branch of `address-review` step 5, and the rule for one orchestrator inside another.
- The reading of `review.json` fields that only an unmerged producer writes (`families`, `rounds[].fixes`,
  `split_out`, `gate`, `retest`), the cache lookup, and the tag pattern of `review-delivery`. A source's grouping and
  earlier fixes are now claims that `root-cause-fix` §1, §5, and §8 start from.
- Posting replies, pushing, filing issues, and rewriting commits: the hand-back ends at the commits and the ledger.
- The undoing of a wrong result the run's own fix brought on an excluded class: a defect the reviewed head has stays
  with its excluded class, whichever path reaches it.
- `root-cause-fix` §9's sentence on a form no code has, the scoping of a check to the change's code, the severity order
  of §11, and the rule on surviving mutants in §10.

Two reviews of the reworked text prompted a redraw of both skills, which removed or redrew these rules:

- The test of a class that "changes behavior" by what a program reads: a class is now wording-only by the effect of its
  edit, and a change to a test is no longer behavior by itself.
- Families and their triggers: `root-cause-fix` §8 now calls a class recurring where one change also makes an earlier
  fix's cases unnecessary.
- The sentence by which a later finding that joins a class takes that class's decision, whatever its own severity.
- Reviews of the whole request (`<base>...HEAD`), and the `final-review` run after a run whose fixes were wording-only.
- `root-cause-fix` §11, Order: the record before any code and the check before its class's fix stay in §9 and §11.
- The record fields that `address-review` step 6 handed to `final-review`: step 5's brief carries them now.
- The rerun of a whole round for a `fixed` row the reviewer left unanswered, and the stop with three ways out.
- The record sentence that gave a class of one a line each for Layer and Cousins and no Check or Replaces.

`move-map.md` and `plan.md` are the record of the move and predate the rework.

## Coverage

A row for each rule this change adds or changes, and the case check that exercises it. A check graded on a run whose
input did not exercise its rule is inconclusive, never a pass.

| Rule | Exercised by |
| --- | --- |
| `root-cause-fix` intro: the reach is an input, the files the change touches and the untouched callers of what it touches | Not exercised: every place the cases report or search sits in a file the change touches |
| Intro: four decisions go to the orchestrator before the fix each affects | Not exercised for the first, second, and fourth: no case has a defect outside the reach or outside every class, the prompts allow tooling changes, and nothing is deferred; the third is the §6 row below |
| Loaded by name, the agent is the orchestrator: the reach is the package, and it asks the user about the four decisions | Not exercised: every case loads it through `address-review` |
| §1: check the grouping the input gives; merge two classes with one cause | `grouping`: F1 and F2 in one class |
| §1: two defects on one property that need different changes are two classes | Not exercised: no case has two such defects |
| §2: a class is wording-only by the effect of its edit. A test name is wording. An assertion changes what the test accepts | `quiet`: the `truncate` docstring class. `deliverable-check`: F2 repairs a test assertion and checks it with the checker disabled |
| §2, §11: a wording-only class gets the rule, the search of §5, and Places | `quiet`: the docstring class's Places; the search is not graded, since the fixture has no other copy of the text |
| §3: tests cover the axes' combinations, not the reported input | `grouping`, `family`: tests per combination |
| §4: a control case at the boundary | `grouping`, `family` |
| §5: cousins in the reach, a place that is right today included | `grouping`: `Stock.reserve`, and `lookup`, which is right today |
| §5: outside the reach, a search for the same call only, no edit, and a wrong place to the orchestrator | Not exercised: no case has a cousin outside the reach |
| §6: the layer, one owner before a shared helper | `grouping`, `family` |
| §6: a layer that breaks a contract outside the reach is not allowed | Not exercised: no case has a public API |
| §6: a fix by construction that edits places right today goes to the orchestrator with the smaller fix beside it; `address-review` §3 takes it in the files the request changes | `grouping`: `lookup` goes through the owner; the two fixes in the record are not graded |
| §6: deferring a class's cause defers the members that need it, with a follow-up that names the cause | Not exercised: every prompt says nothing is deferred |
| §7: completing the rule's own enumeration is `removes_cause`; `adds_case` names one input beside the computation | Not exercised: no fixture has a closed set or a table to complete; `family`'s earlier `m` branch sits beside the `int` fallback |
| §7, §8: a recurring class takes `removes_cause` or `narrows`, and replaces the earlier fix's case | `family` |
| §8: a class is recurring where one change resolves its defect and makes an earlier fix's cases unnecessary | `family`: F2 with the first round's fix |
| §8: earlier fixes come from the orchestrator, or from the history of the lines that hold input-specific branches | `family` for the orchestrator's half: the review names the first round's fix; the history half is not exercised |
| §8: an earlier fix whose decision the defect does not come from stays, and the class is not recurring | Not exercised: the only earlier fix in the cases shares F2's decision |
| §9: a check for a class of two or more members; one failure per bypass of the owner | `grouping` |
| §9: the cousins wrong today count toward the threshold | Not exercised: `grouping` reaches two members from its reports alone |
| §9: a recurring class is considered for a check | Not graded: `family`'s checks say nothing about a check |
| §9: no check for a class of one that does not recur; a member is one wrong decision at one place, with every input it gets wrong | `quiet` |
| §9: a failure the fix does not remove is an expected failure the check still runs; each class's fix removes its entries | Not exercised: no case has a check over two classes or an unfixed failure |
| §9: a check that an earlier fix left and that missed this class's defect is corrected first | Not exercised: the earlier fix in `family` left no check |
| §9, §11: the record before any code, and the check before the fix of any class it covers | Not graded: `results/` holds the end state, not the order of the edits |
| §10: where the tests can express the defect, a test fails before the fix and passes after it, for each reported input and each other combination | `grouping`, `family`, `quiet`, from `tests-before.txt` and `tests-after.txt` |
| §10: an existing test or check counts; an expected result comes from the rule, never from the fix | `family`: `"5m"` |
| §10: otherwise a run, a render, or a measurement, with its command and its results before and after in the record | Not exercised: every defect in the cases is in a Python function a unit test reaches |
| §10: every comment and page that describes the changed behavior is corrected | Not exercised: no case's fix leaves a comment or page wrong |
| §11: the record's fields by kind of class; Check only where §9 considers one, Replaces only in a recurring class | All three cases |
| §11: a deferred class's record is Rule, Findings, the reason, and the follow-up | Not exercised: every prompt says nothing is deferred |
| §7, §11: the record names each fix's shape | Not graded: `family` grades the shape from the code, not from the record |
| §11: Results where a check or a run was the evidence or the search found a cousin | Not graded: `grouping` reads the check's output from `results/` and `Stock.reserve` from `fix.diff`, not from the record |
| `address-review` intro: `root-cause-fix` is loaded before step 1 | All three cases: `run.txt`'s `skills_loaded` |
| `address-review` intro: a finding from any source gets a row and step 2, and its class steps 3 and 4 | `grouping`, on a run whose review files a quantity below 1 |
| `address-review` §1: a ledger row is one claim; one claim from several sources is one row with the highest severity | Not exercised: every case has one `review.json` and no threads, and each finding makes one claim |
| `address-review` §1: ids unique in the ledger; an unread source is named | Not exercised: every case has one `review.json` and no threads |
| `address-review` §1: uncommitted changes to tracked files stop the run | Not exercised: every fixture starts clean |
| `address-review` §1: an earlier run's row keeps its status only where its evidence holds and no source has a newer reply | Not exercised: needs two runs on one fixture |
| `address-review` §2: `declined` for a proposal the user did not take | Not exercised: the reviews' remedies belong to wrong results, which step 2 assesses by the claim |
| `address-review` §2: the session rates a wrong result that no source rates, and marks the rating | Not exercised: every finding in the `review.json` files carries a severity |
| `address-review` §2: `answered`, and a question answered from the code | Not exercised: the prompts answer in advance, and no case has a thread |
| `address-review` §3: the user's limit selects classes; `excluded` | `grouping`: F2 fixed, F3 excluded, on a run where no reviewer files a quantity below 1 as major |
| `address-review` §3: a class is fixed whole when any member is inside the limit, whenever that member arrives | `grouping`, on a run whose review files a quantity below 1 as major |
| `address-review` §3, `root-cause-fix` §11: a record for every class this run fixes or defers, none for an excluded class | `grouping`: F3's class, on a run where no reviewer files a quantity below 1 as major |
| `address-review` §3: a wrong result that a fix of this run introduced is part of that fix, whatever the limit | `deliverable-check` v71-1-opus: the hand-back reports a new binary-open diagnostic that the recurrence stop left at HEAD. The run did not exercise the limit override |
| `address-review` §3: a source's grouping and earlier fixes are claims that `root-cause-fix` starts from | `grouping`, `family` |
| `address-review` §3: a finding of this run's reviews in code its commits neither changed nor broke goes to the user | Not graded: no check sorts the reviewers' findings by the code they cite |
| `address-review` §3: one message with the plan, the excluded classes, and the questions; hold what depends on an answer, and wait once only that is left | Not graded: the prompts answer every question in advance, and `results/` keeps only the last message |
| `address-review` §4: the build and tests run before the first behavior class, and each class is compared with what failed at `<start>` | Not graded: no check reads what failed at `review-head` |
| `address-review` §4: a commit per class that changes behavior | Not graded: the runner keeps `fix.diff`, not the fixture's history |
| `address-review` §5, §6: a review runs again only after a fix that changes what the request delivers; a fix to a test or a check the run added gets no round | `grouping`, `family`, `deliverable-check`: the rounds in `independent-review.md` and the runs in `final-review.md` |
| `address-review` §6: a ledger row written after the last `final-review` run is no reason to run it again | `grouping`: v7.1 Opus runs end with such rows and one run |
| `address-review` §2: what the run wrote is no evidence of what the request required | Not graded: `family` v71-2-opus cites docs it rewrote, and no check reads the dispute's evidence |
| `address-review` §5, §6: skipped where no commit of the run changes behavior | Not exercised: every case has a fix that changes behavior |
| `address-review` §5, §6: the range is `<start>..HEAD` | Not graded: the runner does not collect the reviewer's brief or the subagent's prompt |
| `address-review` §5: the brief carries each class's Rule, Change and shape, Layer, Tests, and Check with Results, and asks whether the rule holds on the reach, whether the test fails without the fix, and whether a place still decides an owned property | Not graded: the runner does not collect the reviewer's brief |
| `address-review` §5: a row the reviewer left unanswered is asked for again, which is not a new round | `grouping`, `family`, in part: a re-ask written up as a round of its own fails the rounds check; the re-ask itself is not graded |
| `address-review` §5: the stop on a repeated decision, and one `final-review` run after it | `deliverable-check`: both Opus runs stop after round 2, when round 2 finds the check's decision wrong again |
| `address-review` §5: the stop before a fourth round | Not exercised: no run reaches a third round |
| `address-review` §2: a result on an input outside the stated domain is a proposal; an open choice of result is a question | `deliverable-check`: F3 stays a proposal |
| `root-cause-fix` §6: two inputs the chosen layer cannot tell apart go to the orchestrator | Not exercised: in `deliverable-check` the stated rule gives `gzip.open` and `Path.open` the same result, so the condition does not hold |
| `address-review` §6: `final-review` checks that each row's evidence supports its status | Not graded: the runner does not collect the subagent's prompt |
| `address-review` §7: a finding that asks to rewrite commits is `answered` | Not exercised: no fixture has one |
