# Axis: agent instructions and decision records

Will an agent that follows the text the change adds act as the change intends, on inputs its writer never saw, and do
the rules agree with each other and with the code they govern? The files are those the code map, `<work>/shards/map.md`,
lists under Instructions and under Decision records, and the entries of its Deleted list of those kinds, which you read
at the merge base, `git merge-base <base> <head>`, where the diff starts. An agent reads an instruction file as orders;
a decision record sets rules that later code, and the agents that write it, have to follow.

For an instruction file, load `agent-instruction-authoring`; for a decision record, load `adr-authoring`. Wording,
tense, sentence length, and dialect belong to the developer-style skill of the language the text is written in
(`english-developer-style` for English); load it too.

## Check

- A file the map lists as renamed from another path is read whole where the rename changes its kind or the files that
  load it, such as a move into another skill directory or out from under an `AGENTS.md`: every line of it may now be an
  order, or stop being one. A file moved with the skill or the directory that loads it is read as its diff.
- For each sentence the change adds to or changes in an instruction file, name the class of situations it addresses and
  two different inputs within the file's scope that it applies to, as `agent-instruction-authoring` reviews a change. A
  sentence that fits only the input it was written for, restates a rule the agent already loads, or gives a rule a third
  exception is a finding; name the rule it patches or repeats.
- Read each rule the change adds against the rules an agent loads beside it: the rest of the file, the files that load
  it or that it names (a `SKILL.md` and its references, the agent rules that `input.md` lists, and the `AGENTS.md` or
  `CLAUDE.md` at the root and on the paths it governs). Read all of them at head, where the change may have edited them
  too: the base copies that `input.md` points to are the rules this review follows, not the text to compare with. Two
  rules that order different actions on one input are a finding; quote both.
- Every file, section, script, command, flag, and placeholder that the added text names as part of this repository, or
  of the package it installs, exists at head under that name and does what the text says. A file of the repository the
  instruction will run in, or one a step creates, does not have to exist here. For each name, rule, or file the change
  renames or removes, search the other instruction files and records for the places that still cite it.
- For a decision record, apply *Decision records* in `<skill dir>/references/finding-rules.md` first, then the rules of
  `adr-authoring`. Check each rule the record adds or edits against the code the same change adds, against the code it
  governs at head, and against the other records in force; a record it replaces or amends says so. Code at head that the
  record sets out to change does not contradict it.

## Not a finding

Text in a file the change does not touch, unless the change renames or removes what that text names. A sentence an
agent would follow the same way in plainer words; that is wording, and a `nit` at most.

## Severity

`major`: a rule that sends an agent to a wrong or irreversible action on an input the file serves; two rules an agent
loads together that order different actions; a step that names a file, script, or section that has to exist at head and
does not; a record rule that contradicts code the change adds or a record in force that it does not supersede. `minor`:
a rule without the condition under which it does not apply; a rule restated in a second place; an identifier of one
case, ticket, or repository in text that serves many.
