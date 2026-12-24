# Regression cases for adr-authoring

Each directory here is one case: a frozen input in `prompt.md`, the checks in its `README.md`, and the results of each
model and effort under `<model>-<effort>/`, or under `<model>/` for runs made before the runner named the effort.
`agent-packages/AGENTS.md`, section "Testing a skill against its cases", says when a case is re-run and how its results
are committed.

## Running a case

From the repository root:

```bash
scripts/run_skill_case.py --rev HEAD --skill agent-packages/adr-authoring/.apm/skills/adr-authoring \
  research/adr-authoring/cases/<case> opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/<case>
```

The runner copies the skill and `english-developer-style` out of the checkout and runs `claude -p` in safe mode with
the Read tool. The example uses `--rev HEAD` to write a result you can commit. `--rev` accepts a commit, tag, or branch
and copies every skill from the resolved commit. For a historical control, pass its commit in place of `HEAD`.

Without `--rev`, the runner copies current working-tree files, including untracked files Git does not ignore. It writes
drafts under `<model>-<effort>/local/` with no `skill-tree`. To grade one, pass its path to `check.py` after the case
directory. See [Git support for the shared runner](../../../scripts/AGENTS.md#git-support-for-the-shared-runner).

`--baseline` runs the same prompt with the companion skills alone. A case with a `skills` file and `prompt-baseline.md`
uses that prompt and the same skills instead. Both baseline forms add `baseline/` to the output path and omit the
marker. A pinned run answering `prompt.md` writes `<model>-<effort>/skill-tree` for the skill under test.

Where the session fails, or its results cannot be written, the runner keeps its temporary directory and names it in
the message. `session.json` there holds what `claude` printed on standard output, as it printed it: JSON where the
session answered or reported its error, other text where `claude` failed before that. After a successful session the
draft is in `out/<name>.md`.

`--dry-run <directory>` writes the copied skills, the prompt, and the `claude` command line to that directory and stops
before calling the model. Use a new or empty directory outside the selected local skills. A dry run also refuses a run
whose result paths under `<model>-<effort>/` the real run would refuse before the session by their kind, such as a link
where `<name>.md` goes.

A PASS from `check.py` is a marker found, not a grade: read each result against the case README.

Each case carries its noise input in the same prompt, as a second change or request, or as a record or a note that
the rule has to leave alone, so that one run shows both the rule firing and the rule staying quiet.

A grade records what the result means. Where a result names a verdict in words of its own, such as "violated" or "not
met", the check fails on the marker and the README says whether the meaning matches; the checker cases test the five
verdicts of the skill, so a synonym still fails them. Where a result keeps a value open with "TBD" instead of a
placeholder in angle brackets, the README grades the meaning too.

The cases cover all eight kinds of decision of `agent-packages/adr-authoring/AGENTS.md`: the behavior of a service, the
choice of a pattern, the choice of a tool, a structural invariant, a persisted format, a cross-cutting requirement, a
process decision, and a decision that constrains no code. Most run in one Go token service.
`writer-precedence-elsewhere` runs in a Kotlin export job, `writer-diagnostic-rules` in a Go backup job,
`writer-snapshot-format` in a field guide editor, `writer-prose` in the manuals of a crane maker, `writer-premises` in
an invoice worker, a browser extension, and a stock list job, and `writer-linked-records` in a webhook service.
`checker-binding-transitions` runs in three services of a payment gateway, and `writer-cross-record-and-kinds` in a
release bot and an order book. The process decision and the choice of a pattern are in `writer-cross-record-and-kinds`.
The choice of a tool and the decision that constrains no code are in `writer-prose`. The cross-cutting requirements are
the platform the service runs on, in `writer-defect-and-guarantee`, and the log properties of every component, in
`writer-diagnostic-rules`. Not covered yet: a machine check from **Confirmation** that ran and passed; a repository
where `apm compile` renders `AGENTS.md`, so that the paragraph for the agent that writes code goes into
`.apm/instructions/`; a defect that departs from an accepted record rather than a convention; a departure with a
recorded reason, which is no defect; a rewrite or a superseding record that keeps a rule the code does not meet; a
departure of existing code that the user calls deliberate, or a rule the user asks for after the defect is named, which
should each give a rule; a sentence outside **Rules** and Context that says what a rule of the same record decides,
which **One home** allows and no check reads; a citation of a decision record without numbered rules, as the source of a
guarantee or otherwise; and a retired record number that Context maps to its replacement, which gets no line under
**Related ADRs**.

`coder-trailers` and `coder-citation-addresses` list in their `skills` files the skills their sessions read instead of
`adr-authoring`. `coder-trailers` also holds a `prompt-baseline.md` that `--baseline` answers with the same skills;
`scripts/run_skill_case.py` says how.

## The cases

| Case | Side | Rules |
| --- | --- | --- |
| [`checker-partial-delivery`](checker-partial-delivery/README.md) | checker | `Implements` claims every case; a deferral leaves only the altered cases judged |
| [`checker-open-point`](checker-open-point/README.md) | checker | a check deleted under an open point is `Violates`; an allowance the open point decides is `Cannot tell` |
| [`checker-proposed-replacement`](checker-proposed-replacement/README.md) | checker | a `Proposed` record gets an advisory line and no verdict; an untouched deferred rule is `Deferred` |
| [`checker-structural`](checker-structural/README.md) | checker | an import across a structural rule is `Violates`, also in a package that already failed it; an import in the other direction touches no rule |
| [`checker-proposed-binding`](checker-proposed-binding/README.md) | checker | under a guide that makes `Proposed` records bind, an `Implements` entry for a `Proposed` rule counts |
| [`checker-binding-transitions`](checker-binding-transitions/README.md) | checker | which rule binds while a replacement or an exemption is still `Proposed`, rule by rule and not record by record; an exception holds while its target binds; two accepted rules that contradict each other are `Cannot tell` where the change meets one and `Violates` where it meets neither; a replaced rule is skipped, also in a repository without a guide |
| [`writer-snapshot-format`](writer-snapshot-format/README.md) | writer | how the offline goal explains the format, why a corrected exporter still fails, and when to review storage |
| [`writer-vague-notes`](writer-vague-notes/README.md) | writer | a placeholder and an open point for a value the notes leave open; the guide is asked about before it is added |
| [`writer-structural`](writer-structural/README.md) | writer | a structural rule tagged with the code it constrains and its check named; records of another template; the guide and the paragraph for the agent that writes code; a citation of the structural rule that copies none of its conditions |
| [`writer-accepted-record`](writer-accepted-record/README.md) | writer | an added requirement goes into a new record; a broken link is fixed in place |
| [`writer-precedence-elsewhere`](writer-precedence-elsewhere/README.md) | writer | a rule that loses in a `Proposed` record on the branch gets an exception in this change, also where another open change edits it; one in another repository or in a record only another open change adds is left as it is, the user is told, and only the other repository gets a follow-up; no record tracks delivery; a record on the same subject stays untouched |
| [`writer-diagnostic-rules`](writer-diagnostic-rules/README.md) | writer | a diagnostic's rule states what it lets the reader find, not how its text is rendered, unless a program matches the text; a property of every component is not restated; a rule for an unlikely, harmless case is left out, and one for a silent security hole stays |
| [`writer-proposed-precedence`](writer-proposed-precedence/README.md) | writer | a new rule that wins over rules of two `Proposed` records edits both in the same change, also the one the request does not name, and tells the user; a record that overrides nothing edits no other record |
| [`writer-two-decisions`](writer-two-decisions/README.md) | writer | two decisions get a proposed split; one decision stays one record |
| [`writer-defect-and-guarantee`](writer-defect-and-guarantee/README.md) | writer | a defect fix becomes a proposed Bug that the record does not name, not a rule or an open point; a base image's guarantee is a fact in Context; a decision stays a rule where the code does not meet it yet or a dependency already provides it |
| [`writer-derived-values`](writer-derived-values/README.md) | writer | a type's maximum, a function name, and a test of another rule get no rule, and a log text none unless an open point asks about it; a chosen default and a choice of how the system is tested stay decisions |
| [`writer-one-home`](writer-one-home/README.md) | writer | no section copies what a cited rule of another record decides; a rule that only repeats a requirement of another rule is left out; a record of another repository is cited as `owner/repo ADR-NNNN`; **Related ADRs** holds the records the text cites |
| [`writer-citation-addresses`](writer-citation-addresses/README.md) | writer | every citation of a rule holds its record and its number, with no range and no record shared by a series, in the record and in the message; a range of values stays |
| [`writer-prose`](writer-prose/README.md) | writer | the reasons, the alternative, and the cost a reader needs stand once, and a tutorial, draft history, and an obvious gain stay out; a decision that constrains no code has no rules and no invented alternative, and is `Accepted` as the user says |
| [`writer-premises`](writer-premises/README.md) | writer | an external behavior a rule depends on is a premise with its source, confirmed by a check of the real system and not by a mock; a premise without a source gets an open point and keeps the record `Proposed`; a library choice gets no premise |
| [`writer-linked-records`](writer-linked-records/README.md) | writer | a changed rule is repaired in the `Proposed` records that cite or restate it, and the user is told of an accepted one; a pasted schema goes to a file named by path; an outcome of other records' rules that the notes state without a citation stays out; a follow-up cites the rule it is about, and a background record gets a link alone |
| [`writer-cross-record-and-kinds`](writer-cross-record-and-kinds/README.md) | writer | an exemption from an accepted rule leaves that record as it is, puts the remaining cases into a companion record accepted together with the new one, and tells the user about a rule of another repository; a structural rule on a configuration file names no runtime failure; a changed answer stands in **Negative** with its rule and no invented test; an old guide gets a proposed update; a `Proposed` rule is clarified in place; a declined pattern is `Rejected` with its open point, in the metadata form of the repository |
| [`coder-citation-addresses`](coder-citation-addresses/README.md) | agent that writes code | the trailers and a code comment name each rule by its whole address; a CI change gets no trailer |
| [`coder-trailers`](coder-trailers/README.md) | agent that writes code | the paragraph in `AGENTS.md` leads to the trailers; a partial delivery is deferred |

## Replaying the Goals change

To repeat a run, use the
[snapshot commands](writer-snapshot-format/README.md#running-the-case) with the matching case directory.
Use the same two output names, target models and default efforts.
The other three cases have no `before/` arm for this change. Grade the committed Goals runs with

```bash
for name in writer-snapshot-format writer-structural writer-one-home writer-precedence-elsewhere; do
  case_dir=research/adr-authoring/cases/$name
  python3 research/adr-authoring/cases/check.py "$case_dir" "$case_dir"/*/goals/result*.md
done
```
