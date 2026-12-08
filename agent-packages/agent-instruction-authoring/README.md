# agent-instruction-authoring

An APM package that helps agents write and change text written to direct another agent: a `SKILL.md`, an `AGENTS.md` or
`CLAUDE.md`, a rules file, an agent persona, a review checklist, a reusable brief for a subagent, or the rules of a
decision record that code is checked against. Source code, doc comments, documentation pages, and commit messages are
out of its scope. Its rules keep each instruction true for a class of situations and give it the condition under which
it does not apply. Its main use is the moment a skill is changed after a failed case or eval run: the skill has the
agent name the class of the failure and fix the rule that already governs it, keep the case's names out of the text,
check the change on an input from another domain and on one where it must stay quiet, and have a reviewer who has not
seen the case name the class each new sentence addresses. The rules hold in any harness (Claude Code, Codex, Cursor,
Copilot), with or without APM.

Package layout, frontmatter, and installation are [`apm-authoring`](../apm-authoring/); for a decision record,
[`adr-authoring`](../adr-authoring/) takes precedence where it is installed, as it is with this skill in
`qubership-user-essentials`; wording is the developer-style skill of the language the text is written in.

## Contents

- `.apm/instructions/agent-instruction-authoring.instructions.md`: the trigger, which `apm install` and `apm compile`
  deploy to the file the [Install](#install) section names for your APM version and target.
- `.apm/skills/agent-instruction-authoring/SKILL.md`: the nine rules, each with its reason and its boundary.

## Install

```sh
apm install Netcracker/qubership-ai-packages/agent-packages/agent-instruction-authoring
```

Or add it to your `apm.yml`:

```yaml
dependencies:
  apm:
    - Netcracker/qubership-ai-packages/agent-packages/agent-instruction-authoring#<ref>
```

Then run `apm install` and `apm compile` to deploy the trigger. Where it lands depends on the APM version and the
target: the local `AGENTS.md`, which `CLAUDE.md` imports, or the target's own rules directory, such as `.claude/rules/`
for Claude Code, `.cursor/rules/` for Cursor, or `.github/instructions/` for Copilot.
