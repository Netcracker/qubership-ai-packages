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
revision. Give every run an empty cache and temporary directory, so no `address-review` ledger carries over between
runs:

```bash
XDG_CACHE_HOME=$(mktemp -d) TMPDIR=$(mktemp -d) python3 scripts/run_skill_case.py \
  <checkout>/research/root-cause-fix/cases/grouping opus new-1 \
  --workspace fixtures --rev <revision under test> \
  --skill agent-packages/address-review/.apm/skills/address-review \
  --companion agent-packages/root-cause-fix/.apm/skills/root-cause-fix \
  --companion agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/pythondoc-authoring/.apm/skills/pythondoc-authoring \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style
```

The baseline arm is `--rev e38f00a6` with the same command and no `root-cause-fix` companion. `final-review` sends its
reviewer to the test and doc-comment skills, so both arms stage them from their own revision. Each case's `README.md`
lists its checks. The session writes the files each case's prompt lists into `results/`, which the runner collects
beside `run.txt`.

Matrix: the new arm on Opus and Sonnet, two runs per cell. For `quiet`, the baseline arm on both models too, two runs
per cell, for the cost comparison; the other baseline cells on Opus, one run each, labeled exploratory. No run is
committed yet: the matrix waits for the maintainer's approval of its cost.

## Coverage

A row for each rule this change adds or changes, and the case check that exercises it. A check graded on a run whose
input did not exercise its rule is inconclusive, never a pass.

| Rule | Exercised by |
| --- | --- |
| Loaded by name, the agent is the orchestrator | Not exercised: every case loads it through `address-review` |
| One orchestrator inside another: the outer one's consent rules apply | Not exercised: the cases do not stage `cross-review` |
| §1: check the grouping the input gives; merge two classes with one cause | `grouping`: F1 and F2 in one class |
| §2: a class that changes no behavior gets the rule, the cousin search, and its places | `quiet`: the docstring class's Places; the search is not graded, since the fixture has no other copy of the text |
| §3: tests cover the axes' combinations, not the reported input | `grouping`, `family`: tests per combination |
| §4: a control case at the boundary | `grouping`, `family` |
| §5: cousins, a place that is right today included | `grouping`: `Stock.reserve`, and `lookup`, which is right today |
| §5: a cousin in code the change does not reach is a deferral | Not exercised: no case has one |
| §6: the layer, one owner before a shared helper | `grouping`, `family` |
| §6: a layer that breaks a contract outside the change is not allowed | Not exercised: no case has a public API |
| §7, §8: a triggered family takes `removes_cause` or `narrows`, and replaces the earlier case | `family` |
| §8: the trigger by a defect after a fix of any shape; an exhaustive case analysis keeps its arms | Not exercised: no case has a recurrence after a `removes_cause` fix or a closed set |
| §8: a guard corrected only for a defect within its reach | Not exercised: no case reports a later member |
| §8: deferring a class's cause, with a follow-up that names it | Not exercised: every prompt says nothing is deferred |
| §8: a reason does not keep an earlier fix's case open | Not exercised: the earlier case in `family` gives no reason |
| §9: a check for a class of two or more members; one failure per bypass of the owner | `grouping` |
| §9: the cousins wrong today count toward the threshold | Not exercised: `grouping` reaches two members from its reports alone |
| §9: no check for a class of one; a member is one wrong decision at one place, with every input it gets wrong | `quiet` |
| §9: a tooling change waits for the user; the list of known exceptions; turning green class by class | Not exercised: the prompts answer the tooling question, and no case has a check over two classes |
| §9: a known exception inside the check's scope; per combination with its expected failure for a generated check | Not exercised: no case's check reaches F3's class |
| §10: tests fail before the fix; surviving mutants | `grouping`, `family`, `quiet` for the tests, from `tests-before.txt`; mutants not exercised |
| §10: an existing test that asserts the old result states the new one | Not graded: no check reads which tests changed |
| §10: a test fails before the fix only for an input the code still gets wrong; earlier fixes' tests are kept | `family`: `"5m"` |
| §10: the reported input stays a case beside generated tests | Not exercised: no case generates its tests |
| §10: a comment or page the fix makes wrong is fixed with it | Not exercised: no case's fix leaves a comment or page wrong |
| §10: an improvement goes to a follow-up with the orchestrator's consent | Not exercised: no case offers one |
| §11: the check and the class's fix come before any single member's fix | Not graded: `results/` holds the end state, not the order of the edits |
| §12: no workers below the threshold | `quiet`: `workers.txt` |
| §12: waves above the threshold, their snapshot, and the orchestrator's own comparison base | Not exercised: no case qualifies at a cost the matrix can carry; `scripts/wave-base.sh` gets a script test in `cross-review` |
| §13: the record's fields by kind of class | All three cases |
| §7, §13: the record names each fix's shape | Not graded: `family` grades the shape from the code, not from the record |
| §13: Results where a check ran or the search found a cousin | Not graded: `grouping` reads the check's output from `results/` and `Stock.reserve` from `fix.diff`, not from the record |
| §13: a record for every class the skill fixes, none for an excluded class | `grouping`: F3's class |
| §13: the run that shows a combination where no test can | Not exercised: every combination in the cases is testable |
| `address-review` §2: the user's limit applies to classes; `excluded` | `grouping`: F2 fixed, F3 excluded |
| `address-review` §1: `excluded` derived again from a later run's limit | Not exercised: needs two runs on one cache |
| `address-review` §3: a `review.json` family feeds §8 | `family` |
| `address-review` §3: an excluded class is listed by its findings alone | `grouping`: F3's class |
| `address-review` §3: when to wait for the user | Not exercised: the prompts approve the plan in advance |
| `address-review` §3: the order of a family's rounds shows a member after a fix | Not exercised: in `family`, the `recurring` flag and the `adds_case` shape trigger the family without the order |
| `address-review` §5: a later finding planned against the plan of step 3 | Not exercised: the independent reviewer's findings are live |
| `address-review` §2, §5: a later finding in an excluded class stays excluded, and the hand-back names it | `grouping`, on a run whose `independent-review.md` files a quantity below 1 |
| `address-review` §2: a wrong result the run's own fix brought is undone, not excluded | Not exercised: `grouping`'s SKU fix need not change what `Cart.add` does with a quantity below 1, and `fix.diff` shows only the end state |
| `address-review` §5: inside `cross-review`, an excluded finding is `rejected`, with a reason that says it stands | Not exercised: the cases do not stage `cross-review` |
| `address-review` §6: a final-review finding in an excluded class is not acted on | `grouping`, on a run whose `final-review.md` calls `Cart.add`'s docstring wrong |
| `address-review` §6: `final-review` gets each class's facts | Not graded: the runner does not collect the subagent's prompt |
| `address-review` intro: however small the fix, steps 3, 5, and 6 are not skipped where their conditions hold | All three cases: `run.txt`'s `skills_loaded`, `independent-review.md` |
| `address-review` §5: a round starts another only where its fixes changed behavior or a test; `root-cause-fix` §9: a source check is not extended to a form no code has | `grouping`, `family`: the rounds in `independent-review.md` |
| `address-review` §6: `final-review` reruns after a fix that changed behavior or a test | `grouping`, `family`: the runs in `final-review.md` |
| `address-review` §7: `gate: code_settled` only for findings the run fixes | Not exercised: no fixture has a gated finding |
