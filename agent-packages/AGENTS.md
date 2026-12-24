# Editing the packages in this directory

Before writing, editing, fixing, or reviewing an instruction, such as a skill, a rule file, or this file, and above all
before changing a skill after a failed case or eval run, load `agent-instruction-authoring`. It and `final-review`,
which this file also names, come from the package every contributor installs globally,
[`qubership-user-essentials`](../README.md#qubership-user-essentials), from version 1.6.0 on. Update an earlier
installation with `apm update -g` and then `apm compile -g`: running the install command of that section again keeps the
version its lock file records. An installation pinned to a ref needs a ref of 1.6.0 or later.

A package that hands wording to another skill names the rule, not one language's skill: "wording, tense, sentence
length, and dialect belong to the developer-style skill of the language the text is written in
(`english-developer-style` for English)", not "wording belongs to `english-developer-style`". The same package
installs beside `russian-developer-style` and `french-developer-style`, and a hard-coded English skill sends a
Russian or French text to the wrong one.

Several packages here are the same skill written once per programming language or test framework. When you edit one
of them, make the matching edit in every sibling where it applies, in the same change, so the set does not drift.

Doc-comment packages, one per language (the section numbering is shared, so a rule that moves in one moves in all):

- `javadoc-authoring`
- `jsdoc-authoring`
- `godoc-authoring`
- `rustdoc-authoring`
- `pythondoc-authoring`

Test authoring, one reference file per role a library plays in a test (engine, assertions, doubles, property-based,
structural, mutation), grouped by ecosystem under `test-authoring/.apm/skills/test-authoring/references/`:

- `java/`: `junit5.md`, `junit5-assertions.md`, `junit4.md`, `junit4-assert.md`, `assertj.md`, `truth.md`,
  `hamcrest.md`, `mockito.md`, `jetcheck.md`, `archunit.md`
- `python/`: `pytest.md`, `unittest.md`
- `go/`: `testing.md`, `testify.md`
- `rust/libtest.md`
- `javascript/`: `jest.md`, `vitest.md`, `node-test.md`
- `mutation-tools.md`, one table for every ecosystem

The rules for editing the skill's text, and the script that checks the mechanical ones, are in
`test-authoring/AGENTS.md` and `test-authoring/scripts/check-skill.sh`. A rule that holds in every language belongs in
the shared body (`test-authoring/.apm/skills/test-authoring/SKILL.md`), not in one reference file. A file carries one
role: an engine file says nothing about which assertion prints the operands, and an assertion file says nothing about
how a case is named. A library that is both the engine and the assertions, such as pytest or `unittest`, has one file
for both roles. A file covers one major version and assumes the latest minor; two majors get two files only where a test
is written differently under each. Every failure message a file quotes is measured and recorded in
`research/test-authoring/framework_output.md`.

## Scripts a skill ships

A new script that a skill ships for the agent to run, where the script parses or computes, such as a check or a report,
is one `.mjs` file under the skill's `scripts/` directory, or several that import each other where one file would be too
large, and otherwise imports only Node's built-in modules, such as `node:fs`, `node:path`, and `node:process`, so that
`node <script>` runs it with no install step. Node is more often present on a machine that runs an agent, and at a
predictable version, than a given Python with the packages a script needs, and a shell script depends on the shell and
on whether the system tools are BSD or GNU. A few calls of a CLI the task already uses stay as commands in `SKILL.md`. A
job that needs a third-party parser says so and uses the runtime that has one.
The script and its `SKILL.md` promise Node 22 or later, the oldest Node CI runs the tests on. The script's tests use
`node:test` under `tests/<package>/` and run from `make test-node`, which `make test` calls.
A script that needs a built-in only a newer Node has promises that Node, and its suite runs from `make test`
instead of `make test-node`: the `allowance` skill needs `node:sqlite` and promises Node 24 or later.

## Testing a skill against its cases

A skill can have regression cases under `research/<package>/cases/<case>/`: the input in `prompt.md` (frozen notes, or
the task for a repository pinned at a tag or a commit), the output of each model and effort under `<model>-<effort>/`
(`result.md`, or `result.diff` for a change to a repository: the change is the skill's output, and the files it touches
belong to the repository, not to the case), and a `README.md` with the checks the output has to pass and the way to run
the case. The cases stay out of `agent-packages/<package>/`, because `apm install` copies the whole package directory
into every consumer's `apm_modules/`.

- **Run the skill as a consumer gets it.** Copy the skill at the revision under test to a directory outside the
  checkout, and start the session outside the checkout too. A session that reads the skill inside the checkout also
  loads the `CLAUDE.md` and `AGENTS.md` files on the way, and a drafting agent should not see instructions for editing
  the skill. Use `scripts/run_skill_case.py` for regression cases. It supports Read-only prompts, named output files,
  fixture workspaces, and Git workspaces for testing and review. For local and pinned runs, see
  [Git support for the shared runner](../scripts/AGENTS.md#git-support-for-the-shared-runner). The Codex harness refuses
  `--workspace repository`, `--artifact`, `--require-multiple-turns`, and `--language`. This file calls a case a Codex
  case where its documented command passes none of them and no `--workspace` other than `--workspace fixtures`. The
  harness also runs a review case, one with `--workspace review`, which is not a Codex case: its Codex rows are
  optional. To run a Codex case on a Codex model, take the case's command, add `--harness codex`, and replace its model
  with the Codex model name of the table below, such as `gpt-6.2-sol`. The results go to the directory of the model's
  class, `sol-high/` for `gpt-6.2-sol`, or `results/<out name>-sol-high/` for a fixture case, and `<out name>.run.txt`,
  or `run.txt` for a fixture or review case, records turns as `n/a` and a cost estimated at list price, or `n/a` for a
  model the runner does not price. See [The Codex harness](../scripts/AGENTS.md#the-codex-harness).
- **For budgeted evals**, use `budget --batch DIR` from the `allowance` skill on a comparable round
  when its directory contains one copy of each planned run's metrics. Include the grading runs and the retries that
  the case's `README.md` describes.
  Run `scripts/run_skill_case.py` directly. It reserves each case automatically, including parallel launches;
  `allowance run` is for other isolated CLI calls, which reserve nothing themselves.
  For a named task, pass `--session task:NAME` to the CLI and set `ALLOWANCE_SESSION=task:NAME` on the runner.
  Pass `--allowance-usd N` when the user gives an amount for one run, or when the runner refuses a launch because the
  case history, the sibling cases, and the budget's `--default-estimate` give no estimate; base N on the cost of a
  comparable run, and ask the user where none exists.
  Keep budgets out of eval prompts.
  Codex runs with `--workspace review` or `--workspace fixtures` record only the main session. The report marks their
  model as a lower bound, and they are not taken as history, so each needs `--allowance-usd` or `--default-estimate`.
  `budget --batch` gives no verdict on a round that holds such a run: plan it with `--estimate MODEL=USD`.
- **A change to a skill re-runs the cases whose `## Skill parts` it touches.** A change to a skill is a change under
  `agent-packages/<package>/.apm/skills/<skill>/`; a change to the package's trigger under `.apm/instructions/` re-runs
  the cases whose `## Skill parts` name the trigger. The frontmatter and the text above the first numbered section count
  for every case; a checklist item, a table row, or a worked example counts as the section whose rule it restates. A
  case whose input never reaches the changed rule needs no run either, such as a case whose change adds no instruction
  when the rule governs the table of added instructions: write in its `README.md` the tree its results now stand for and
  why the change does not reach it. For each instruction the change adds, or alters in what it asks or when it applies,
  find an input the runner can run and a check that fails on every run before the change and passes on every run after
  it in at least one target-model cell, at the run counts below. Commit the results with the change, and say in the pull
  request which cases ran and why the others did not. Where the runner cannot run any input on which an instruction
  applies, name the instruction in the pull request and say why, instead of supplying that check. A change to a case's
  checks re-runs its snippet over the committed results; a change to its `prompt.md` re-runs the case.
- **A version bump alone re-runs nothing.** The cases are there to catch regressions, and the rule above already
  re-runs every case a change can reach. A model with no results yet runs every case its harness runs: a `codex` model,
  every Codex case.
- **Every case declares its `## Skill parts`:** the `SKILL.md` sections and reference files whose rules its checks
  test, with a line of its own for each other skill the case runs with. Find each rule in the skill text, not from the
  section number the check cites. Update the declarations in the same commit that adds a check, renumbers the
  sections, or finds a check testing a part the list omits.
- **Record the skill tree beside results generated from the skill under test.** For a pinned, non-baseline run, the
  shared runner writes `skill-tree` in the directory that holds the results: `<model>-<effort>/` for most cases and
  `results/<arm>-<model>-<effort>/` for a fixture case, each with the `--run-name` directory added. A review run writes
  one `<tree> <skill name>` line per staged skill; compare the line of the skill under test. A result whose marker
  matches `git rev-parse HEAD:<skill directory>`, or `scripts/skill-tree.sh <skill directory>` for the working copy, is
  current. It needs no new run where its directory names a target model at the runner's default effort. For a Codex row
  the directory names the model's class, such as `sol-high/` for `gpt-6.2-sol`, and the `<out name>.run.txt` beside each
  result, or the `run.txt` of a fixture or review case, also has to name the row's model on its `model:` line. A case
  that runs the trigger also records the trigger's blob as a `<blob> trigger` line of `skill-tree`, and its result is
  current only where that blob also matches `git rev-parse HEAD:<trigger file>`.
- **A failed check goes through `agent-instruction-authoring` rule *Name the class before fixing a failed case* before
  the skill text changes,** and the change through its rules *Check a change where it should not fire* and *Review a
  change without the case* before it is committed.
- **Judge a finding against a skill by the runs the skill gets.** A skill runs on the inputs and in the environments its
  description and steps name, and otherwise in an ordinary developer environment: a usual repository and build,
  checked out directly or as a linked worktree, with git and the build tool at their default settings. Reject a review
  finding whose only failing input is one no such run feeds the skill, such as an unusual git option, a rare repository
  layout, two unlikely conditions at once, or an interruption inside one narrow window of the session, and give the
  reason in the pull request description. This holds for any review of skill text, such as a cross-review, a
  final-review, or an `agent-instruction-authoring` check. A review round whose findings are all of this kind ends that
  review loop; the steps under *Before publishing* still apply.
- **Grade every check by reading the result, not by the snippet's count,** and say in the commit message which checks
  each result fails, which cases improved or got worse, and what you ran.
- **Commit results and draw conclusions from the target models, at least two runs per cell, at the runner's default
  effort.** A case that is not a Codex case owes Opus and Sonnet results only; a review case may add Codex rows. The
  default is `DEFAULT_EFFORT` of the harness in `scripts/run_skill_case.py`; a run that passes `--effort` or `$EFFORT`
  lands in another directory when the effort differs, and is not compared with these. The iteration models are fine for
  iterating on wording against the checks a marker can catch; revert an edit that helps them and hurts a target model.

  | Model | Harness | Use |
  | --- | --- | --- |
  | `opus` | `claude` | Target |
  | `sonnet` | `claude` | Target |
  | `gpt-6.2-sol` | `codex` | Target |
  | `gpt-6.1-terra` | `codex` | Target |
  | `haiku` | `claude` | Iteration |
  | `gpt-6-luna` | `codex` | Iteration |

  Update a Codex row when a newer model replaces it. The newer model writes to the directory of the same class. Without
  `--workspace`, a run replaces only the results of the same output name and `--run-name` there. A fixture case refuses
  a run directory that holds anything: `results/<out name>-<class>-<effort>/`, with `local/` added without `--rev` and
  the `--run-name` directory added where one is given. A run without `--run-name` therefore writes to the directory that
  holds every named run's directory. Rerun under a new `--run-name`, then delete what the older model's run wrote: the
  directory of a named run, or, for a run without `--run-name`, everything in its directory except `local/` and each
  subdirectory that holds a `run.txt` of its own, which is a named run. Rerun every output the older model wrote, or
  delete the ones you do not rerun, so the `model:` lines in the directory all name the row's model.
- **A `<model>/` or `results/<arm>-<model>/` directory is legacy:** it holds Claude runs made before the runner
  named the effort, and no run is added to it. A commit that re-runs a case at the default effort may delete the
  legacy results the new runs replace, and then updates the lines of the case's `README.md` that cite them.
- **Before publishing,** run `make check` and `make check-descriptions`, the target that runs the package's suite for a
  package that ships a script (`make test-node`, or `make test` where *Scripts a skill ships* sends the suite there),
  and `final-review` in a fresh session over the change.
