**File: `docs/adr/0001-export-each-edition-as-a-self-contained-file.md`**

```markdown
# Export each trail map edition as a file that holds every tile needed to draw it

## Status

Proposed

## Context

The field guide editor exports a trail map to a single file, and the archive module holds the export and import code.
A ranger opens a saved edition offline, sometimes months after export. By then the map team may have deleted the
earlier editions of that map.

The first exporter wrote a base edition number and the tiles that changed since that edition. Two field trials tested
it:

- On April 3, the trial opened the wrong map, because the exporter confused editions 6 and 16.
- On April 5, after the edition number was fixed, the trial passed on a tablet that held both editions. A second
  tablet received only edition 16. It drew the new bridge from edition 16 and left the surrounding forest blank. The
  forest tile had last changed in edition 6.

On April 12, the exported file for the trial park was 38 MiB, and most of those bytes were unchanged tiles. A field crew
takes a small set of maps on one supply trip, and the tablets have room for that set.

### Goals

- **G1**. A ranger can open any saved edition offline, with no other edition on the device.
- **G2**. The maps a field crew takes on one supply trip fit on a tablet.

## Decision

We will export each edition as one file that holds every tile needed to draw that edition, so that opening it needs no
other edition.

### Terms

- **edition**: one saved version of a trail map, identified by its edition number.
- **exported file**: the single file that the archive module writes when it exports one edition.
- **tile of an edition**: a tile that is drawn when the editor displays the edition, whichever edition last changed
  that tile.

### Rules

#### Export

- **R1** (`archive`). The exported file of an edition contains every tile of that edition.

#### Import

- **R2** (`archive`). When the archive module imports an exported file, it reads every tile of the edition from that
  file and reads no other edition or file, also where other editions of the same map are on the device.

### Implementation notes

Adds no requirement. The exporter may store a tile once and refer to it from several places in the same exported file.
The order of tiles in the file is the implementer's choice. A test that reproduces the April 5 case exports an edition
with a tile that last changed in an earlier edition. It then imports the file on a device that holds no other edition
and checks that the tile is drawn.

### Justification

A file that holds every tile of its edition can be opened after the map team deletes earlier editions (R1, G1). The
April 5 trial passed while both editions were on the tablet and failed when only edition 16 was present. An importer
that reads tiles from another edition on the device hides a missing tile until a ranger meets it in the field (R2).

### Alternatives considered

- **A1. Export a base edition number and only the tiles changed since that edition.** Rejected by R1. The April 3
  failure came from an implementation error: the exporter confused editions 6 and 16. The April 5 trial ran with that
  error fixed, and the objection still held. The setup was a map whose forest tile last changed in edition 6 and whose
  bridge was added in edition 16, on a tablet that held only the file for edition 16. The editor drew the bridge and
  left the forest blank (observed). A ranger cannot open the file after the base edition is deleted (G1).

## Consequences

Positive:

- The result of a field trial no longer depends on which other editions are on the tablet (R2).

Negative:

- An exported file repeats every unchanged tile of its edition (R1). For the trial park the file was 38 MiB, and most
  of those bytes were unchanged tiles (measured). The tablets hold the set of maps a crew takes on one supply trip
  (G2). In return, any edition opens without another one (G1).
- Proposed review condition, not yet agreed by the team: revisit this decision when neighboring parks join the program
  and crews need to carry the whole district on one trip, since the tablets may not have room for those files (G2).
```

---

I wrote the ADR as `docs/adr/0001-export-each-edition-as-a-self-contained-file.md`, with status `Proposed`. There were no existing records, so it follows the default layout and has no Owner or Approvers fields.

**What I left out of the rules, and why:**
- **Tile row order:** the notes say the first exporter used it to make debugging easier. That describes how the code works today, not a decision. Implementation notes says the order is the implementer's choice.
- **Sharing tiles within a file:** the notes allow it but don't require it, so it isn't a rule either. Implementation notes mentions it as an option.
- **The April 3 edition-number bug:** it's already fixed, so I didn't propose an issue for it. The ADR uses it only as evidence: the April 5 trial ran with the bug fixed, and the "base edition plus changed tiles" design still failed.
- **Checks:** the ADR has no Confirmation section because no test exists yet. Implementation notes describes a test that would reproduce the April 5 case. Once that test is written, it can be added to Confirmation.

**Questions:**
1. The review condition is my own suggestion: revisit the decision when neighboring parks join and crews need the whole district on one trip. Does the team agree with it, or would you rather set a size limit per supply trip?
2. Is "the tablets have room for one supply trip's set" something the team measured, or an agreed assumption? The ADR currently states it as a fact.
3. Should a repository guide be added so that code changes cite these rules in `Implements:` / `Defers:` trailers? That commits every change to the archive module to adding those trailers, so I haven't added one.
