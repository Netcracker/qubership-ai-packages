# Regression cases for the doc-comment skills

The five doc-comment skills (`javadoc-authoring`, `godoc-authoring`, `jsdoc-authoring`, `pythondoc-authoring`,
`rustdoc-authoring`) share their section numbering and most of their rules, so their cases share one shape and one
runner. Each skill has two common cases under `research/<skill>/cases/`:

| Case | Input | Rules |
| --- | --- | --- |
| `members` | a new public class with a getter, a private field, a small and a shifted constant, a sentinel, a failure | negative controls: no comment on the getter and the field, one form for `30`; presence: both forms for `1 << 20`, the sentinel, the failure channel |
| `tests` | a new test class: two ordinary tests, a regression test with a descriptive name, a guard test | negative controls: no comment on the ordinary tests, no defect history on the regression test; presence: the guard test names the edit that turns it green |

Java also has two cases for §4 on intermediate results. [Intermediate results](intermediate-results/README.md)
edits existing Javadoc for two helpers and a control. [Selection](selection/README.md) documents new helpers from
their bodies and caller.

The `members` case of each skill also checks a rule of its own language that 1.3.0 narrowed: `@since` in Java, an
`implements` line on an unexported type and the zero-value sentence in Go, the rejection sentence where a `.d.ts` hides
`async` and `@defaultValue` in TypeScript, generator notes in Python, and `# Examples` in Rust. Some of these never
fired, even on the baseline; each case README says which. The inputs are written for the cases, not copied from a real
repository. `agent-packages/AGENTS.md`, section "Testing a skill against its cases", says when a case is re-run and how
its results are committed.

## Running a case

From the repository root:

```bash
scripts/run_skill_case.py --rev HEAD --require-multiple-turns \
  --skill agent-packages/godoc-authoring/.apm/skills/godoc-authoring \
  research/godoc-authoring/cases/members opus result
```

`--rev HEAD` reads every skill from the current commit and writes `<model>-<effort>/<name>.md`,
`<model>-<effort>/<name>.run.txt`, and `<model>-<effort>/skill-tree`. To replay an older revision, pass it with `--rev`
and use a copy of the case directory to keep the existing results and marker together. Omit `--rev` to draft from the
working copy under `<model>-<effort>/local/` without a skill-tree marker.

In the example, replace `godoc-authoring` in the skill and case paths to run a different doc-comment skill.
The runner also loads the American english-developer-style skill. `--require-multiple-turns` rejects a
session that ends before a second turn. The committed baselines used `a51171b`, before version 1.3.0.

To read the results, print every comment beside the declaration it sits on:

```bash
python3 research/javadoc-authoring/cases/comments.py research/godoc-authoring/cases/members/*/result*.md
```

For a working-copy run, pass the draft's file path. The script only collects the comments;
grade each check by reading them against the case README.
