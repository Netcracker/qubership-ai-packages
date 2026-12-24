# adr-authoring

An APM package for writing Architecture Decision Records that coding agents can implement
and reviewers can verify: one decision per record, defined terms, numbered behavior or
structural rules with confirming checks, `Proposed | Accepted | Rejected | Superseded`
statuses (or the repository's existing status vocabulary), ISO 8601 dates, and immutable
accepted records (apart from the acceptance date, retired status, **Related ADRs**
backlinks, confirming checks, implementation notes, and editorial fixes). Records follow
the repository's existing directory and naming, or `docs/adr/NNNN-kebab-slug.md` where
none exist.

Key authoring rules:

- **Decisions only**: defects become proposed issues; code retellings, diagnostic
  wording, cross-cutting properties owned elsewhere, and harmless improbable cases get no
  rule.
- **External premises**: external or runtime behavior whose silent change would make a
  rule give a wrong result goes under **Premises** (`P1`, `P2`, …) in **Context** with a
  real-system check in **Confirmation**, getting an entry in **Open points** until backed
  by a specification, vendor documentation, or a versioned observation. Any other
  dependency guarantee that a rule or reason relies on stays in **Context** as a fact with
  its source.
- **Schemas and bounds**: machine-readable definitions the project owns (JSON Schema,
  OpenAPI, `.proto`) live in repository files cited by path; type-imposed bounds live in a
  schema or page of limits that a rule cites.
- **One home and searchable citations**: another record's rule is cited by its whole
  address (`ADR-0091 R7`, no ranges) and by subject without restating what it decides.
- **Signal-only prose**: sections outside **Rules** keep only facts, reasons, and costs a
  reader needs, and empty sections are omitted.

Where the sources explain what matters when comparing options, **Goals**
in **Context** gives each outcome a number (G1, G2, …). The record can
cite those goals to explain trade-offs. Only rules (R1, R2, …) bind a change.

When an implementation changes, the record explains why the team rejected
the old approach if the objection survives a bug fix. It distinguishes a
measured cost from an agreed limit and explains when to revisit the choice
where the evidence supports it.

## Contents

- `.apm/instructions/adr-authoring.instructions.md` — the trigger merged into
  `AGENTS.md` / `CLAUDE.md` by `apm compile`.
- `.apm/skills/adr-authoring/SKILL.md` — the on-demand how-to: local conventions,
  the ADR template, how to write terms and numbered rules, the trailers a change
  carries, the reading guide a repository keeps, and how to check a change, with
  the verdicts of a check.
- `.apm/skills/adr-authoring/references/structural-invariant.md` — a whole record
  with structural rules, as an example of the template.
- `.apm/skills/adr-reconstruction/SKILL.md` — a skill the user invokes by name to
  reconstruct the records of work that already exists, such as a pull request or a
  stack of them, from its review threads, commits, issues, and coding-agent sessions,
  and to ask the author what those sources leave open.
- `.apm/skills/adr-reconstruction/references/session-logs.md` — where Claude Code
  and Codex keep their sessions.

## Install

```sh
apm install Netcracker/qubership-ai-packages/agent-packages/adr-authoring
```

Or add it to your `apm.yml`:

```yaml
dependencies:
  apm:
    - Netcracker/qubership-ai-packages/agent-packages/adr-authoring#<ref>
```

Replace `<ref>` with the release tag, branch, or commit SHA you want to pin.

Then run `apm install` and `apm compile` to merge the trigger into your local
`AGENTS.md` / `CLAUDE.md`.

## Reconstruct the records of existing work

A pull request often carries decisions that the diff alone does not show: the goals the
author weighed the options by, the designs tried and dropped, and the costs accepted. To
have them written down, ask the author to install this package in the user scope (`apm
install -g`, so that their repository does not gain a dependency) and run
`adr-reconstruction` (`/adr-reconstruction` in Claude Code, `$adr-reconstruction` in
Codex) in the environment where they did the work, so that it can read their
coding-agent sessions. For example:

```text
Could you ask your coding agent to reconstruct the decisions behind this pull request
as one or more ADRs? Install the adr-authoring package in the user scope
(apm install -g Netcracker/qubership-ai-packages/agent-packages/adr-authoring, then apm compile -g)
and run its adr-reconstruction skill on the pull request. It reads the review
threads, the commits, and your agent sessions, and asks you what they leave open.
```
