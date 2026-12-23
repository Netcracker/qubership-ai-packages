**File: `docs/adr/0001-self-contained-edition-export.md`**

```markdown
# Export each trail map edition as a file that holds every tile needed to draw it

## Status

Proposed

### Owner

`<GitHub account>`

### Participants and approvers

- `<role>`, `<GitHub account>`: approves R1.

## Context

The field guide editor exports a trail map edition to a single file, and the archive module holds the export and import
code. A ranger opens a saved edition on a tablet offline, sometimes months after the map team has deleted earlier
editions.

The first exporter wrote a base edition number and the tiles that changed since that base. On April 3, a field trial
opened the wrong map because the exporter confused editions 6 and 16. After that fix, the trial passed on a tablet that
held both editions. On April 5, a tablet that received only edition 16 showed the new bridge and left the surrounding
forest blank. The forest tile had last changed in edition 6, so it was not in the edition 16 file.

On April 12, the export of the trial park's edition measured 38 MiB, and most of those bytes are unchanged tiles. Field
crews take a small set of maps on one supply trip, and the tablets have room for that set.

### Goals

- **G1**. A ranger can open any saved edition offline after the map team has deleted earlier editions.
- **G2**. A ranger can take only the edition they need.

## Decision

We will export each edition as a file that holds every tile needed to draw that edition, so that the file can be
opened without any other edition.

### Terms

- **edition file**: the single file that the archive module's export writes for one edition.
- **tile needed to draw an edition**: every tile that the edition's map shows, whichever edition last changed it,
  including a tile that has not changed since the first edition.

### Rules

#### Contents of an edition file

- **R1** (`archive`). An edition file holds every tile needed to draw its edition. The archive module's import draws
  the edition from that file alone, with no other edition file present and no network access.

### Implementation notes

Adds no requirement. The file may store a tile once and refer to it from every place in the map that uses it. A test for
R1 can repeat the April 5 setup: build editions 6 and 16 where a tile last changed in edition 6, export edition 16,
remove edition 6, and import edition 16 offline. The test passes when every tile of edition 16 is drawn.

### Justification

A file that holds every tile needed to draw its edition does not depend on earlier editions, which may already be
deleted when the ranger opens it (G1, R1). Because a ranger copies one file per edition, they can take only the edition
they need (G2, R1).

### Alternatives considered

- **A1. Write a base edition number and only the tiles that changed since that base.** Rejected by R1. The April 5
  trial showed that this design fails even after the edition-number fix: a tablet with only edition 16 left the forest
  blank, because the forest tile was in edition 6. Earlier editions can be deleted before a ranger opens the file, so
  the ranger has no way to fetch the missing tiles (G1).

## Consequences

Negative:

- An edition file carries the unchanged tiles as well as the changed ones. For the trial park, the file measured
  38 MiB, and most of it is unchanged tiles. The tablets have room for the set of maps a crew takes on one supply
  trip, so the team accepted this size. When neighboring parks join the program, crews may need the whole district on
  one trip. I propose that the team revisit this decision if the district's edition files do not fit on a tablet; the
  team has not agreed on this condition.
```

---

I wrote one record, `docs/adr/0001-self-contained-edition-export.md`. The status is `Proposed` and there are no open points.

**Questions for you:**

1. **Owner and approvers:** who owns this record, and who approves it? I left `<GitHub account>` and `<role>` placeholders for you to fill in.
2. **When to revisit:** the notes say crews may need the whole district on one trip. I wrote "revisit if the district's edition files don't fit on a tablet" as my own proposal. Has the team agreed to that condition, or should it be something else, like a size limit?

**What I left out on purpose:**

- **The edition-number mix-up (6 vs. 16):** this was a bug in the first exporter, not a choice, so it has no rule. It appears in Context only as history. If the import still reads an edition number from the file and that number can be wrong, it may be worth an issue (type Bug), such as "Import opens the wrong edition when the stored edition number is misread." I can't tell whether the fix already covers this.
- **Writing tiles in row order:** this only made debugging easier and nobody chose it as part of the decision. With no rule, the order stays up to the implementer.
- **Sharing tiles within the file:** the notes allow it, so I listed it under Implementation notes as an option, not a rule.
- **Confirmation section:** no test for R1 exists yet, so I left this section out. Implementation notes suggest a test based on the April 5 setup. Once that test exists, you can add it under Confirmation.
