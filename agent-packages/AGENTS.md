# Editing the packages in this directory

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
- `python/pytest.md`
- `go/`: `testing.md`, `testify.md`
- `rust/libtest.md`
- `javascript/`: `jest.md`, `vitest.md`, `node-test.md`
- `mutation-tools.md`, one table for every ecosystem

The rules for editing the skill's text, and the script that checks the mechanical ones, are in
`test-authoring/AGENTS.md` and `test-authoring/scripts/check-skill.sh`. A rule that holds in every language belongs in
the shared body (`test-authoring/.apm/skills/test-authoring/SKILL.md`), not in one reference file. A file carries one
role: an engine file says nothing about which assertion prints the operands, and an assertion file says nothing about
how a case is named. A file covers one major version and assumes the latest minor; two majors get two files only where
a test is written differently under each. Every failure message a file quotes is measured and recorded in
`research/test-authoring/framework_output.md`.

## Testing a skill against its cases

A skill can have regression cases under `research/<package>/cases/<case>/`: the input in `prompt.md` (frozen notes, or
the task for a repository pinned at a tag), the output of each model and effort under `<model>-<effort>/` (`result.md`,
or `result.diff` for a change to a repository: the change is the skill's output, and the files it touches belong to the
repository, not to the case), and a `README.md` with the checks the output has to pass and the way to run the case. The
cases stay out of `agent-packages/<package>/`, because `apm install` copies the whole package directory into every
consumer's `apm_modules/`.

- **Run the skill as a consumer gets it.** Copy the skill at the revision under test to a directory outside the
  checkout, and start the session outside the checkout too. A session that reads the skill inside the checkout also
  loads the `CLAUDE.md` and `AGENTS.md` files on the way, and a drafting agent should not see instructions for editing
  the skill. Use `scripts/run_skill_case.py` for regression cases. It supports Read-only prompts, named output files,
  fixture workspaces, and Git workspaces for testing and review. For local and pinned runs, see
  [Git support for the shared runner](../scripts/AGENTS.md#git-support-for-the-shared-runner). To run a case without
  `--workspace` on a Codex model, add `--harness codex` and pass the Codex model name, such as `gpt-6.2-sol`;
  `result.run.txt` records cost and turns as `n/a`. See
  [The Codex harness](../scripts/AGENTS.md#the-codex-harness).
- **A change to a skill re-runs the cases whose `## Skill parts` it touches.** A change to a skill is a change under
  `agent-packages/<package>/.apm/skills/<skill>/`. The frontmatter and the text above the first numbered section count
  for every case; a checklist item, a table row, or a worked example counts as the section whose rule it restates. A
  case whose input never reaches the changed rule needs no run either, such as a case whose change adds no instruction
  when the rule governs the table of added instructions: write in its `README.md` the tree its results now stand for and
  why the change does not reach it. Commit the results with the change, and say in the pull request which cases ran and
  why the others did not. A change to a case's checks re-runs its snippet over the committed results; a change to its
  `prompt.md` re-runs the case.
- **A version bump alone re-runs nothing.** The cases are there to catch regressions, and the rule above already re-runs
  every case a change can reach. A model with no results yet runs every case.
- **Every case declares its `## Skill parts`:** the `SKILL.md` sections and reference files whose rules its checks
  test, with a line of its own for each other skill the case runs with. Find each rule in the skill text, not from the
  section number the check cites. Update the declarations in the same commit that adds a check, renumbers the
  sections, or finds a check testing a part the list omits.
- **Record the skill tree beside results generated from the skill under test.** For a pinned, non-baseline run, the
  shared runner writes `skill-tree` in the directory that holds the results: `<model>-<effort>/` for most cases and
  `results/<arm>-<model>-<effort>/` for a fixture case, each with the `--run-name` directory added. A review run writes
  one `<tree> <skill name>` line per staged skill; compare the line of the skill under test. A result whose marker
  matches `git rev-parse HEAD:<skill directory>`, or `scripts/skill-tree.sh <skill directory>` for the working copy,
  is current and needs no new run.
- **A case for a rule added after a bad output also checks an input where the rule's item is noise:** a word limit, or a
  check that the item is absent there, beside the check that it now appears. A case that checks presence alone passes a
  skill that writes the item into every output (the change-description-authoring cases checked that the audit was named
  and the new test marked, and the one word limit, in `pgjdbc-4370-verbose`, was left failing; the descriptions grew
  until maintainers called them too long). How to fix the rule: `apm-authoring` rule *Fix a bad output where the rule
  stops*.
- **Grade every check by reading the result, not by the snippet's count,** and say in the commit message which checks
  each result fails, which cases improved or got worse, and what you ran.
- **Commit results and draw conclusions from the target models, at least two runs per cell, at the effort the table
  below gives.** The runner requires `--effort` (or `$EFFORT`) and writes each run to `<model>-<effort>/`, so a result
  at another effort lands in another directory and is not compared with these. A `<model>/` or `results/<arm>-<model>/`
  directory holds Claude runs made before the runner required an effort. Where its `result.run.txt` has an `effort:`
  line, that line names the effort, and `default` there means the Claude CLI's default for that model at the time; any
  other legacy run does not record its effort. Add no runs to them. The iteration models are fine for iterating on
  wording against the checks a marker can catch; revert an edit that helps them and hurts a target model.

  | Model | Harness | `--model` | `--effort` | Use |
  | --- | --- | --- | --- | --- |
  | Opus | `claude` | `opus` | `medium` | Target |
  | Sonnet | `claude` | `sonnet` | `medium` | Target |
  | sol | `codex` | `gpt-6.2-sol` | `high` | Target |
  | terra | `codex` | `gpt-6.1-terra` | `high` | Target |
  | Haiku | `claude` | `haiku` | `medium` | Iteration |
  | luna | `codex` | `gpt-6-luna` | `high` | Iteration |

  The Codex names are the current models of each class; update the table when a class gets a new model.
- **Commit a case's results only under the `--model` and `--effort` pair of a Target row of the table above, and
  retire what they supersede.** A run at another effort, or of an Iteration model, stays out of the commit. A commit
  that adds a `<model>-<effort>/` directory to a case, or a `results/<arm>-<model>-<effort>/` one, deletes in the same
  place, and for the same arm, every other directory of that model class: the legacy `opus/`, `claude-opus-5-5/`, and
  an earlier version such as `claude-sonnet-5/` beside `sonnet-medium/`, and a run at an effort the table no longer
  names, such as `opus-high/` once the row says `medium`. It also updates every line in the case's `README.md` that
  cites a file in them; Git keeps the old results. Old directories thus disappear case by case as cases are re-run.
  `make check-case-results`, which CI runs on every pull request that touches `research/`, fails while a case holds
  both, or while the change adds a directory whose pair no Target row lists. A change to the table therefore fails
  nothing already committed.
- **Before publishing,** run `make check` and `make check-descriptions`, and run `final-review` in a fresh session
  over the change.
