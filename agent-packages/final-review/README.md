# final-review

An APM package that runs a **fixed checklist over a finished change in a fresh subagent**, before the commit is
final. The agent that wrote a change cannot see what it left out; a second agent with a clean context and a form that
demands an answer to every item can, and the form is short enough that the items are answered rather than skipped.

## What it checks

1. Comments consistent with the code and with each other: the doc comment above changed code that nobody edited,
   the first sentence of an added or changed comment, the list a comment carries, the sibling that delegates with a
   fixed argument, history narration; the doc-comment skill's checklist over every added comment, a sentence a reader
   has to parse twice, an inline comment that restates its callee, an added expression a reader would misread that
   carries no comment, and a term the change coins: one that neither the field, nor the code, nor a definition in the
   change gives a source.
2. Every case the task statement, the commit message, and the test class comments claim, covered by a named test (for
   the task statement, anywhere in the reviewed tree; for a commit message or a test class, in the change under review),
   including the test that separates the chosen design from its alternative, and every command the change adds or edits,
   or whose outcome depends on a configuration it creates, matched to a script or CI job that runs that exact form. In
   the other direction, every hunk that changes behavior, a version, or a dependency belongs to a sentence of the commit
   message, or of the pull request's title and description. Where the caller hands over the title or the description of
   the open pull request or merge request the change goes into, with the merge base its diff will start from once the
   change is pushed, each claim in a field handed over is checked against that diff, and a claim the diff does not make
   is a finding whose request corrects that claim alone. Only where both fields are handed over, a hunk that changes
   behavior, a version, or a dependency beyond what they claim is a finding too, even where a commit message claims it.
   The title and the description add no case that needs a test. Text that is also the task statement is read as the task
   statement, so a behavior it promises and the reviewed tree lacks is a case to implement, or, where the caller says
   the task has narrowed, a sentence to correct to the narrower task. Where the merge base is missing, or this
   repository does not have it, a field is read only for a change that the reviewed tree contradicts (`SKILL.md` §1 and
   item *Claimed cases covered*).
3. Boundaries, invalid partitions, the empty value, the negative control that stays green on the base commit, and, where
   the change reads or replaces state an earlier version left behind, a test or run that starts from it. Where the
   change sets or exposes a limit, the other limits on the same work, each read in the code that enforces it: none caps
   a documented setting, and the inner one fires first. Where the change decides when a stored result is reused, each
   reuse and invalidation partition within the scope its contract promises. Where an existing setting reaches a new
   consumer, what each value users already pass does there. Where the change replaces a mechanism, how long the old and
   the new take to fail on the common fault and, for a loop, on the fault where one attempt waits longest, and what each
   prints. For a bug fix, the rule the bug broke, tested along each of its axes rather than on the reported input alone.
   Then the level: each result at the smallest level that observes it, chosen before the neighbors' level, a test that
   runs in every job, beside the existing tests of the unit, that skips with a reason where the test policy treats a
   prerequisite as optional and fails where CI promises it, split into units the runner schedules apart where its budget
   calls for it, and with a timeout a correct run on a slower host cannot outlast.
4. Names and comments that refer by position or ordinal where a content name exists.
5. Assertions that hide the operands, messages that repeat the name, case ids that are indexes.
6. Whether the evidence that the tests can fail is stated.
7. The siblings of the change: other callers of the helper the fix touched, other builders of the same literal, found
   with `git grep` (or `sb callers` where that code-search command is installed), each judged for the same defect; every
   list and count of a set the change adds a member to; every parallel path a fix has to cover, and every path a remedy
   names brought back to the state the remedy promises; every text outside the diff that still states the old behavior
   as current. A sibling is fixed in the same change or named as an open defect; a text outside the diff is named so
   only where it cannot change in this change.
8. Cases added at one site: over the branch from the pull request's merge base where the caller hands one over, a
   member, or a rule of a skill, with three or more changes, counting its commits (`comment-drift.py --history` for the
   JVM languages, `git log` for other files), the uncommitted change, and each fix the previous report asked for there
   that neither carries yet. Where two changes that were made each handled one more input for one decision, the review
   states the property the cases stand in for and tries up to two inputs beside them whose answer a source gives; one
   that fails is a request for the fix of a recurring class as `root-cause-fix` defines it, not for one more case.

A change with no code (a skill, an `AGENTS.md` or `CLAUDE.md`, a docs page, a configuration) is checked through the same
items read as analogues. For a skill or an instruction file the report adds a table of the instructions the change adds
or widens, one row per rule however many sentences it takes: an input inside the instruction's own condition where its
item is noise or drops something, what an agent writes there, and the condition that would end the instruction. An
instruction the artifact already ends for that input gets no row, only its line number below the table, and an ambiguity
or a conflict with another rule goes to the comments item instead; with no row left, one line replaces the table. The
analogues also ask whether a worked example teaches what the sentence after it forbids, whether a sentence could appear
in any tutorial, and whether the cases for an instruction added after a bad output also check that the output did not
grow.

Every finding is labelled substantive or taste, and only the first is a request. A suggestion whose version has the
property it objects to, or that changes wording with no fact behind it and no misreading it removes, is dropped
before it becomes a finding.

## Contents

- `.apm/instructions/final-review.instructions.md`: the trigger merged into `AGENTS.md` / `CLAUDE.md` by
  `apm compile`: run the skill in a fresh subagent when a coding task is written and before the commit is final.
- `.apm/skills/final-review/SKILL.md`: the form.
- `.apm/skills/final-review/scripts/comment-drift.py`: lists, per changed member, whether its code or its doc comment
  moved, so that the comments nobody edited above changed code are on the reviewer's list. With `--history`, it lists
  instead every member outside the test sources with three or more changes on the branch, the uncommitted change
  counting as one where no head commit is given. Java, Kotlin, Groovy,
  and Scala; line-based and approximate.

## Pairs with

- [`test-authoring`](../test-authoring/) owns what a test establishes, how its failure reads, and how tests share
  setup; items 2, 3, 5, and 8 cite it.
- [`change-description-authoring`](../change-description-authoring/) owns what a commit message and a pull request's
  title and description carry; item 2 cites it for the slot that a claim of an unclaimed hunk goes in.
- [`root-cause-fix`](../root-cause-fix/) owns how a recurring class of defects is fixed; item 8 cites it for its
  request.
- The doc-comment skill of the change's programming language owns what a comment says, and item 1 cites it:
  [`javadoc-authoring`](../javadoc-authoring/), [`godoc-authoring`](../godoc-authoring/),
  [`rustdoc-authoring`](../rustdoc-authoring/), [`pythondoc-authoring`](../pythondoc-authoring/), or
  [`jsdoc-authoring`](../jsdoc-authoring/).
- The developer-style skill of the language the comments are written in owns wording (`english-developer-style` for
  English); the review labels wording findings taste unless a sentence can be read wrongly, has to be parsed twice, or
  uses a coined term.

## Install

The package depends on `test-authoring`, `change-description-authoring`, and `root-cause-fix` through relative paths,
which APM resolves from 0.20.0 on; an older APM does not install them.

```sh
apm install Netcracker/qubership-ai-packages/agent-packages/final-review
```

Or add it to your `apm.yml` by hand:

```yaml
dependencies:
  apm:
    - Netcracker/qubership-ai-packages/agent-packages/final-review@<ref>
```

Replace `<ref>` with the release tag, branch, or commit SHA you want to pin, for example `v1.3.0`.

Then run `apm install` and `apm compile`.
