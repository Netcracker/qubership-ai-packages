# adr-authoring

An APM package that helps agents write Architecture Decision Records that an agent can
write code under and a person or an agent can check code against: one decision per record,
a defined vocabulary, numbered behavior or structural rules that name the code they
constrain and the check that confirms them, a `Proposed | Accepted | Rejected | Superseded`
status, ISO 8601 dates, and accepted records that a new record supersedes rather than an
edit, apart from their confirming checks and implementation notes. Only a
decision becomes a rule: a defect in the code goes to the user as a proposed
issue, a dependency's own guarantee is at most a fact in **Context**, and a
requirement that only retells the code, such as the buffer size a file copy uses,
gets no rule, and a bound that a data type of the system imposes, which no
record decides and no contract promises, goes into a schema or a page of
limits that a rule cites. Where a decision record sets the
guarantee, a new record cites that record's rule by its number and by what it
is about. Outside the record that defines a rule, each citation spells out the
whole address, `ADR-0091 R7`, with no ranges such as `R7 to R9`, so that a
search for the rule finds every place that cites it. A rule states what a
diagnostic lets its reader find, not how its text is rendered; a property of
every component of a kind lives once, not in each feature's record; and a rule
for an improbable misconfiguration is written only where the failure would
otherwise be silent or a security hole. A record
stays in the repository's existing directory, or in `docs/adr/` with a
`NNNN-kebab-slug.md` filename where there is none.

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
