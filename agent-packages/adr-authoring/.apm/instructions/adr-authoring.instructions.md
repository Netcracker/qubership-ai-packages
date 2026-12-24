---
description: Trigger for the adr-authoring skill: author, amend, rewrite, or check against Architecture Decision Records.
applyTo: "**/docs/{adr,decisions}/**"
---

## Skill trigger: `adr-authoring`

Apply the `adr-authoring` skill when the user wants to capture, amend, supersede,
or rewrite an Architecture Decision Record in the repository's records directory
(such as `docs/adr/` or `docs/decisions/`), name the rules a change implements or
defers, or check a change against the repository's records.

Fires on:

- "write an ADR", "document this decision", "add a decision record", or a request
  to supersede, amend, or rewrite an existing record;
- a described choice worth tracking (a pattern, non-functional requirement,
  dependency, interface, or tool selection), even when the user does not say "ADR";
- naming the ADR rules a change implements or defers, or checking a change against
  the repository's records;
- editing a record or reading guide in the repository's records directory, except
  pure editorial fixes (typos, broken links, or formatting) and `README.md` edits
  that do not change a reading guide.
