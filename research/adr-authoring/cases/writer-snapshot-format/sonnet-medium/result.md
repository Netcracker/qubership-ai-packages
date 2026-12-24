**`docs/adr/0001-store-every-required-tile-in-each-export.md`**

```markdown
# Store every tile needed to draw the map in each exported file

## Status

Proposed

## Context

The field guide editor exports a trail map edition to a single file. A ranger can open any saved edition offline, months
after the map team has deleted earlier editions. A tablet may receive only the edition that the ranger takes. A tile can
stay unchanged across many editions: in the field trial, a forest tile in edition 16 had last changed in edition 6.

The export of the trial park is 38 MiB, and most of those bytes are unchanged tiles. Field crews take a small set of
maps on one supply trip, and the tablets have room for that set. When neighboring parks join the program, crews may need
the whole district on one trip.

### Goals

- **G1**. A ranger can open a saved edition offline on a tablet that holds no other edition.

## Decision

We will make each exported file self-contained: it stores every tile needed to draw the map of the requested edition.

### Terms

- **required tile**: a tile needed to draw the map of the requested edition, whether it last changed in that edition or
  in an earlier one.

### Rules

#### Export and import

- **R1** (`archive`). An exported file stores the data of every required tile. Several references within one file may
  share a stored tile.
- **R2** (`archive`). Opening an exported file draws the map with tiles from that file only, without reading another
  edition or using the network.

### Implementation notes

Adds no requirement. To test an export, open it offline on a tablet or test environment that holds no other edition.
Include a tile that last changed in an earlier edition.

### Justification

The exported file is the only source of tiles that a ranger can count on (G1, R1, R2). A trial with other editions on
the tablet can hide a missing tile, because an importer could take the tile from one of them (R2).

### Alternatives considered

- **A1. Export a base edition number and only the changed tiles.** The first field trial opened the wrong map because the
  exporter confused editions 6 and 16. After that fix, the trial passed on a tablet that held both editions. A different
  tablet that received only edition 16 showed the new bridge but left the surrounding forest blank. The objection
  therefore remains with correct edition numbers. Rejected by R1.

## Consequences

Negative:

- Exported files repeat tiles that are unchanged between editions (R1). The trial park's file is 38 MiB, mostly such
  tiles. In return, each file opens on its own (G1). The tablets have room for the set of maps that crews take today. We
  propose revisiting this decision if a district-wide set does not fit on a tablet or a supply trip.

## Open points
```

**Message**

I wrote the ADR as `Proposed`. The notes say the team chose this design on April 9, but not that the record is signed off. The empty **Open points** heading should be removed, since there are none.

**Left out of the rules**
- **Row order:** the first exporter used it to simplify debugging, so I treated it as an implementation choice.
- **Edition 6/16 confusion:** this was a bug and has been fixed. It appears only as history under ADR-0001 A1.

**Added or inferred**
- **ADR-0001 R2:** the notes don't state this as a separate requirement. I inferred it from offline opening and the blank-forest trial, so please confirm it.
- **Review condition:** revisiting the decision when a district-wide set no longer fits is my proposal, not a recorded team agreement.
- **Confirmation:** I omitted this section because the notes name no automated test. A test that opens edition 16 alone, offline, would cover ADR-0001 R1 and ADR-0001 R2 for that case.

**Questions**
1. Has the team signed off? If so, on what date (including the year)? I would then set the status to `Accepted`.
2. Are any files with only changed tiles still on rangers' tablets? If so, should the editor reject them, convert them, or keep opening them? The ADR doesn't cover this yet.
