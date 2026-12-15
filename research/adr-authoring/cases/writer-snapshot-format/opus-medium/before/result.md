**File: `docs/adr/0001-self-contained-edition-export.md`**

```markdown
# Export each edition of a trail map as a file that holds every tile needed to draw it

## Status

Proposed

### Owner

`<GitHub account>`

### Participants and approvers

- `<role>`, `<GitHub account>`: approves R1 and R2.

## Context

The field guide editor exports one edition of a trail map to a single file. It also imports such a file to show the
map. Rangers open saved editions offline, sometimes months after the map team has deleted the earlier editions. The
export and import code is in the archive module.

The first exporter wrote the number of a base edition and the tiles that had changed since that edition. In the field
trial, a tablet that held editions 6 and 16 showed edition 16 correctly. Another tablet received only edition 16. It
showed the new bridge and left the surrounding forest blank. The forest tile had last changed in edition 6, and that
edition was not on the tablet.

For the park used in the trial, an edition file that holds every tile is 38 MiB. Most of those bytes are tiles that
did not change from the previous edition. Field crews take a small set of maps on one supply trip, and the tablets have
room for that set.

## Decision

We will export each edition of a trail map to a file that holds every tile needed to draw that edition. A ranger can
then open the edition without any other edition.

### Terms

- **edition file**: the single file that the archive module's exporter writes for one edition of a trail map.
- **tile of an edition**: any tile that the editor draws when it shows that edition, whichever edition last changed it.

### Rules

#### Export and import

- **R1** (`archive`). The exporter writes every tile of the edition into the edition file, including each tile that
  last changed in an earlier edition.
- **R2** (`archive`). The importer draws an edition from its edition file alone, and reads no other edition file and
  no other source of tiles.

### Implementation notes

Adds no requirement. The exporter may store a tile once and refer to it from every position in the edition file that
shows it. One test can cover R1 and R2 together: it exports one edition, such as edition 16 of the trial park, and
imports that file where no other edition file exists.

### Justification

A ranger may carry only the requested edition, and the editions it was built from may already be deleted. The edition
file therefore has to hold every tile itself (R1). The tablet works offline, so the importer cannot depend on another
edition or on a network source to fill in tiles (R2).

### Alternatives considered

- **A1. Write the number of a base edition and only the tiles that changed since it.** Rejected by R1 and R2: a tablet
  without the base edition draws blank tiles, as the trial tablet that received only edition 16 did. The first exporter
  used this design.

## Consequences

Positive:

- Deleting an old edition does not break any later edition file.

Negative:

- Each edition file repeats every unchanged tile (R1). For the trial park, the file is 38 MiB, and most of that is
  unchanged tiles.
- When neighboring parks join the program, crews may need the edition files for the whole district on one trip. The
  tablets may not have room for all of them.

Follow-ups:

- Before neighboring parks join, measure the total size of the district's edition files and compare it with the free
  space on the tablets.
```

---

I wrote the record as `Proposed`, the first ADR under `docs/adr/`.

**Questions:**

1. **Owner and approvers:** Who owns this record, and who approves it? The Owner and Participants sections have placeholders until you tell me.
2. **Tablet space for the whole district:** I listed this as an accepted cost and a follow-up, not as a rule. Should the record also set a maximum size for an edition file, or for the set of files a crew takes on one trip? If yes, I need the value and who decides it, and I'll add a rule with an open point.
3. **Reading guide:** Do you want a reading guide in `docs/adr/README.md`? It maps the record's `archive` layer to paths. It also commits the team to ending every commit message and pull request description that changes the archive module with `Implements:` and `Defers:` lines naming the rules.

**What I left out and why:**

- **Row order of tiles:** The first exporter wrote tiles in row order to make debugging easier. That describes what the code happens to do, not a decision, so it has no rule. The exporter can choose any order.
- **Edition number confusion (6 and 16):** This was a bug in the first exporter, and it was fixed on April 5. A bug fix isn't a decision, so it has no rule. Once files hold every tile, they no longer refer to a base edition.
- **Sharing tiles within a file:** No rule requires or forbids it, so it's the implementer's choice. Implementation notes mention it as allowed.
