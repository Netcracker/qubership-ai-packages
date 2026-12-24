`docs/adr/0001-store-every-tile-in-the-exported-map-file.md`

```markdown
# Store every tile needed to draw a map edition in its exported file

## Status

Proposed

## Context

The field guide editor exports a trail map to a single file. Rangers open saved editions on tablets in the field. A tile
in an edition may have last changed several editions earlier, and the map team deletes earlier editions over time.

### Goals

- **G1**. A ranger can open any saved edition offline, months after the map team has deleted earlier editions.

## Decision

We will store every tile needed to draw an edition in that edition's exported file, so that a ranger can take only the
requested edition.

### Terms

- **needed tile**: a tile that is part of the map in the exported edition, whichever edition last changed it.

### Rules

- **R1** (`archive`). The export of an edition writes every needed tile to that edition's file, including each tile that
  has not changed since an earlier edition.
- **R2** (`archive`). The import of an edition reads tiles only from that edition's file. It reads none from another
  edition on the tablet or over the network.

### Implementation notes

Adds no requirement. The export can store a tile once and refer to it from every place in the same file that uses it.

### Alternatives considered

- **A1. Write a base edition number and only the changed tiles.** Rejected by R1. This was the first exporter's format,
  and it leaves most of the unchanged tiles out of the file. In the field trial, the exporter confused editions 6 and 16
  and opened the wrong map. After that error was fixed, the trial passed on a tablet that held both editions. A tablet
  that held only edition 16 showed the new bridge but left the surrounding forest blank, because the forest tile had
  last changed in edition 6. The format therefore needs the earlier edition even when the edition numbers are correct,
  which fails G1.

## Consequences

Negative:

- Each file repeats tiles that have not changed since earlier editions (R1). The file for the trial park was 38 MiB,
  and most of those bytes were unchanged tiles. This is a measurement, not a size limit. The cost is acceptable for the
  small set of maps that a crew takes on one supply trip, because the tablets have room for that set. When neighboring
  parks join the program, crews may need the whole district on one trip. We propose reviewing this decision if the
  district's files do not fit on a tablet.
```

**Message to the user**

I wrote one record, numbered 0001 and placed in `docs/adr/` because the editor has no existing ADRs.

- **Row order:** I left it out of the record. The notes describe it as a debugging aid in the first exporter, so the implementer can choose the tile order.
- **Review condition:** The notes mention that crews may need the whole district, but they record no agreement on when to revisit the decision. The condition under Negative is my proposal, so edit or remove it if the team disagrees.
- **Confirmation:** The notes name no automated checks, so the record has no Confirmation section. A useful first test for ADR-0001 R1 and ADR-0001 R2 would export edition 16, then open it offline on a tablet with no other edition. The forest tile from edition 6 should appear.

Questions:

1. Has the team signed off on this decision? The notes say the team chose it on April 9, but not whether that was formal acceptance. If it was, set the status to `Accepted` and add the date. Which year was it?
2. Do any files in the first exporter's format still need to open? If so, how should the import handle them? They lack unchanged tiles, so a ranger could see blank areas. The record does not cover those files.
