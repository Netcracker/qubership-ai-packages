`docs/adr/0001-store-all-map-tiles-in-each-export.md`

```markdown
# Store every tile needed to draw a trail map in the file for that edition

## Status

Proposed

## Context

The map team may delete earlier editions months before a ranger opens a saved edition offline.

### Goals

- **G1**. Let a ranger take just the requested edition and see the complete map offline.

## Decision

We will export each edition as a single file that contains all the tiles needed to draw its map.

### Rules

#### Trail map exports

- **R1** (`archive`). For each edition the editor exports, the exporter writes one file. The
  importer can read every tile needed to draw that edition’s map from that file alone, including
  tiles that last changed in an earlier edition.

### Implementation notes

Adds no requirement. Where several positions use the same tile, the exporter can store it once
and refer to it from each position within the file (R1).

### Alternatives considered

- **A1. Export the base edition number and only the changed tiles.** The team replaced this
  approach on April 9 because it required the ranger to keep the base edition (G1, R1).
  After the team fixed an edition number mix-up, the April 5 trial passed with editions 6 and 16
  on the tablet. A tablet with only edition 16 showed the new bridge but left the surrounding
  forest blank. The forest tile had last changed in edition 6.

## Consequences

Negative:

- Each export repeats unchanged tiles from earlier editions so a ranger can carry just one
  edition (R1, G1). The trial park’s export measured 38 MiB (39845888 bytes) on April 12.
  Unchanged tiles accounted for most of that space. The tablets have room for the small set
  of maps crews take on one supply trip.

  I propose revisiting the storage cost if crews need to carry maps for the whole district
  on one trip as neighboring parks join the program.
```

**Message to you**

I marked ADR-0001 as Proposed pending sign-off on the record. The exporter’s row order serves debugging, so I left it out of the rule.

Would you like an ADR reading guide that requires every change to the `archive` module to end both its commit message and its pull request description with `Implements` and `Defers` trailers?
