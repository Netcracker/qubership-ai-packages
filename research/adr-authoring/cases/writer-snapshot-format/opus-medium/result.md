**File: `docs/adr/0001-store-every-map-tile-in-the-exported-file.md`**

```markdown
# Store every tile an edition needs in its exported file

## Status

Proposed

## Context

The field guide editor exports a trail map to a single file, which rangers open on tablets. An edition of the map can
include tiles that last changed in a much earlier edition.

### Goals

- **G1**. A ranger can open any saved edition offline, months after the map team has deleted earlier editions.
- **G2**. A ranger can take just the requested edition.

## Decision

We will store in each exported file every tile needed to draw its edition of the map.

### Terms

- **map tile**: a tile needed to draw the exported edition, including a tile that last changed in an earlier edition.

### Rules

- **R1** (`archive`). Export writes the content of every map tile to the exported file.
- **R2** (`archive`). Given only an exported file, with no network connection and no other edition on the device, import
  loads every map tile of the exported edition.

### Implementation notes

Adds no requirement. Export can store a tile once and refer to it from several places within the same file. Test import
on a device that has no other edition, because an earlier edition on the device can hide a missing tile. A useful test
case is an edition with a tile that last changed several editions earlier.

### Alternatives considered

- **A1. Write a base edition number and only the changed tiles.** The first exporter did this, and this record reverses
  that choice. R1 rejects it because the file depends on another edition (G1, G2). In the field trial, the exporter
  first confused editions 6 and 16, and the wrong map opened. With the number fixed, the trial passed on a tablet that
  held both editions. A tablet that received only edition 16 showed the new bridge but left the surrounding forest
  blank, because the forest tile had last changed in edition 6. Correct edition numbers therefore do not remove the
  dependency.

## Consequences

Negative:

- Each file repeats tiles that did not change since earlier editions. The trial park produced a 38 MiB file, and most of
  those bytes are unchanged tiles. This size is a measurement, not an agreed limit. The cost buys files that open without
  any other edition, and tablets have room for the small set of maps that a crew takes on one supply trip. Proposed
  review condition: revisit the storage cost if neighboring parks join the program and crews need the whole district on
  one trip.
```

**Message to the user**

I drafted one ADR and numbered it 0001 because the editor has no existing records. It requires each exported file to contain every tile its edition needs (ADR-0001 R1), and import to work from that file alone (ADR-0001 R2).

- **Tile order:** I left out the row order. The notes describe it as a debugging convenience in the first exporter, so the order stays an implementation choice.
- **Review condition:** The notes say that crews may later need the whole district on one trip, but they don't record an agreement to revisit the decision then. The ADR labels that condition as a proposal. Please confirm it or remove it.
- **Checks:** The ADR has no Confirmation section because the notes name no automated test. You can add one when a test exists.

Questions:

1. Has the team signed off on this decision, and on what date? I kept the status `Proposed` because the notes say that the team chose this approach but don't mention approval of a record.
2. Are any files from the first exporter still in use? If so, should import reject them with an error, or should they be exported again while the editions they need still exist? The notes don't cover this, so the ADR has no rule for it. An answer that sets import behavior would need one before acceptance.
