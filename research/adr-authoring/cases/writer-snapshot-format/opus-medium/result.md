**Path:** `docs/adr/0001-store-every-tile-in-the-exported-map-file.md`

```markdown
# Store every tile a map edition needs in its exported file

## Status

Proposed

## Context

The field guide editor exports one edition of a trail map to a single file, and rangers open that file on tablets in
the field. The map team deletes earlier editions, sometimes months before a ranger opens a later one.

An edition changes only some tiles. In the field trial, edition 16 added a bridge, while the tile for the surrounding
forest had last changed in edition 6.

### Goals

- **G1**. Let a ranger open any saved edition offline, even after the map team has deleted earlier editions.

## Decision

We will store every tile needed to draw an edition in the file exported for that edition, so a ranger needs only that
file.

### Rules

#### Exported file

- **R1** (`archive`). The file exported for an edition contains every tile needed to draw the whole map of that edition,
  including tiles that have not changed since an earlier edition.

#### Import

- **R2** (`archive`). Importing an exported file and drawing any part of its map takes tiles only from that file, not
  from another edition or the network.

### Implementation notes

Adds no requirement. Where the same tile appears in several places on the map, the exporter can store it once and refer
to it from each place.

To test R1 and R2 together, export an edition with a tile that last changed in an earlier edition. Import the file
offline on a device that holds no other edition, and check that the whole map is drawn.

### Alternatives considered

- **A1. Store a base edition number and only the tiles that changed since that edition.** Rejected by R1. The first
  exporter worked this way. It initially opened the wrong map because it confused editions 6 and 16, but fixing that
  error did not make the format sufficient. After the fix, the trial passed on a tablet that held both editions. A
  tablet that held only edition 16 showed the new bridge and left the surrounding forest blank. A ranger would have to
  carry the base edition too, and the map team may already have deleted it (G1).

## Consequences

Negative:

- Each file repeats tiles that have not changed since earlier editions (R1). The park used for the trial produced a
  38 MiB file, and most of those bytes are unchanged tiles. This is a measurement, not a size limit. The cost buys files
  that open without any other edition. It is affordable while field crews take a small set of maps on each supply trip,
  because the tablets have room for that set.
- Crews may need the whole district on one trip when neighboring parks join the program, and that set may not fit on the
  tablets. Proposed review condition: revisit this decision before crews start carrying whole-district sets.
```

**Message to the user**

I drafted ADR-0001 as `Proposed`. Your notes say the team chose this approach on April 9, but not that anyone has approved the record. On acceptance, change the status and add the full acceptance date.

Please check these points:

- **Import rule:** ADR-0001 R2 is my reading of "a ranger can take just the requested edition." It also stops the importer from hiding an incomplete file by taking a missing tile from another edition on the tablet.
- **Review condition:** your notes mention the possible district-wide trips but no agreement to revisit the decision, so the record labels the condition as a proposal.
- **Row order:** I left it out because it was a debugging convenience in the first exporter. The tile order remains the implementer's choice.

Questions:

1. Does the team accept the ADR, including the proposed review condition?
2. Does anyone still need to open files written by the first exporter? They may lack unchanged tiles, and the ADR does not say how to handle them. If they matter, the simplest fix is to export those editions again while the map team still has the tiles.
