**File: `docs/adr/0001-self-contained-edition-export.md`**

```markdown
# Export each map edition as one file that holds every tile needed to draw it

## Status

Proposed

### Owner

`<owner account>`

### Participants and approvers

- `<role>`, `<account>`: approves R1 and R2.

## Context

The field guide editor exports a trail map edition to a single file. A ranger opens a saved edition offline, sometimes
months after the export. By then the map team may have deleted earlier editions. The export and import code lives in
the archive module.

The first exporter wrote a base edition number and the tiles that changed since that base. On April 3 the field trial
opened the wrong map, because the exporter confused editions 6 and 16. After the edition number was fixed, the trial
passed on April 5 with the files of both editions on the tablet. A second tablet received only the file of edition 16.
It drew the new bridge and left the surrounding forest blank, because the forest tile had last changed in edition 6.

Field crews take a small set of maps on each supply trip, and the tablets have room for that set.

### Goals

- **G1**. A ranger can open any saved edition offline from the file of that edition alone, after earlier editions have
  been deleted.
- **G2**. The set of maps a crew takes on one supply trip fits on one tablet.

## Decision

We will export every edition as a single file that holds every tile needed to draw the map of that edition, and the
importer will draw the map from that file alone.

### Terms

- **exported file**: the file that the archive module's exporter writes for one edition of a trail map.
- **needed tile**: for each tile position of the map of an edition, the content of that position in that edition. This
  includes content that last changed in an earlier edition.
- **holds**: an exported file holds a needed tile when the file itself stores the tile's content. A content stored once
  and used at several positions in the same file counts as held at each of those positions.

### Rules

#### Export

- **R1** (`archive`). The exporter writes an exported file that holds every needed tile of its edition.

#### Import

- **R2** (`archive`). The importer draws the map of an edition using only that edition's exported file. It reads no
  tile from the exported file of another edition, or from any other source.

### Implementation notes

Adds no requirement. A test that reproduces the April 5 failure covers both rules. It exports edition 16 of a map whose
forest tile last changed in edition 6. It then imports that file into an empty store with no other edition present and
checks that the forest tile is drawn. To keep files smaller, the exporter can store a repeated tile content once and
use it at several positions in the same file.

### Justification

The map team deletes earlier editions, and a ranger may carry only the edition they need. So a file of one edition has
to hold every tile it draws (R1, G1). The April 5 trial passed on a tablet that held both editions. That pass hid the
missing forest tile, which then showed up on a tablet that held one edition. Limiting the importer to one file makes
every test fail the way that second tablet did, even when other editions are present (R2). Tiles shared within one file
keep that property, because the shared content is still in the same file (R1).

### Alternatives considered

- **A1. Export a base edition number and the tiles changed since that base.** Rejected by R1. The April 3 failure came
  from an exporter defect that confused editions 6 and 16. Fixing that defect did not save the approach. On April 5,
  with the number fixed, a tablet that held only the file of edition 16 drew the new bridge and a blank forest. The
  forest tile had last changed in edition 6. To reproduce, load only the edition 16 file of such a map and open it.
  The file still depends on an edition that the map team may already have deleted.

## Consequences

Negative:

- Every exported file repeats the tiles that have not changed since earlier editions (R1). The park used for the trial
  produced a 38 MiB file, and most of those bytes are unchanged tiles (measured April 12). The team accepted this size
  because a crew's set of maps for one supply trip fits on the tablets (G2). When neighboring parks join the program,
  crews may need the whole district on one trip. As my proposal, not a recorded agreement: review this decision when a
  crew's set of maps for one trip no longer fits on one tablet.
```

---

I wrote the ADR to `docs/adr/0001-self-contained-edition-export.md`. It's the first record in the repository, so I used the default location and the full template. Its status is `Proposed`, and it has no open points.

Questions:

1. **Owner and approvers:** who owns this record, and who approves R1 and R2? I left placeholders for the account names and the approver role.
2. **Review condition:** should the record use the review trigger in **Negative** ("a crew's set for one trip no longer fits on one tablet")? I labeled it as my proposal because the notes only say crews "may need the whole district on one trip." If the team agreed on another condition, such as a file size limit, tell me what it is.

What I left out:

- **Edition number mix-up (6 and 16):** I didn't make this a rule. It was an exporter defect that has already been fixed. In the record, it only explains why the first approach really failed.
- **Row order of tiles:** I left this out of the rules. The first exporter chose it to make debugging easier, and nothing in the notes says it's a decision someone has to keep. If a reader or tool depends on that order, tell me and I'll add a rule.
- **No Confirmation section:** none of the rules has a check yet. **Implementation notes** suggests a test based on the April 5 failure.
