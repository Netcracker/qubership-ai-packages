---
description: "Trigger for adr-authoring: author, amend, supersede, or rewrite Architecture Decision Records."
applyTo: "**/docs/{adr,decisions}/**"
---

## Skill trigger: `adr-authoring`

Apply the `adr-authoring` skill when authoring, amending, superseding, or
rewriting an Architecture Decision Record or editing its reading guide under
`docs/adr/` or `docs/decisions/`. (Other record directories, rule-trailer
selection, and checking a change against records are triggered by the skill's
frontmatter description.)

Fires on:

- "write an ADR", "document this decision", "add a decision record", or a request
  to supersede, amend, or rewrite an existing record;
- a described choice worth tracking (a pattern, non-functional requirement,
  dependency, interface, or tool selection), even when the user does not say "ADR";
- editing a record or reading guide under `docs/adr/` or `docs/decisions/`,
  except pure editorial fixes (typos, broken links, or formatting) and `README.md`
  edits that do not change a reading guide.
