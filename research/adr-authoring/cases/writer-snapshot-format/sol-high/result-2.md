`docs/adr/0001-self-contained-map-exports.md`

```markdown
# Store each exported map edition in a self-contained file

## Status

Proposed

## Context

Rangers work offline and may open saved map editions months after the map team
has deleted earlier editions.

### Goals

- **G1**. Let rangers open any saved edition independently of earlier editions.
- **G2**. Fit the maps needed for one supply trip on a tablet.

## Decision

We will export each map edition as a self-contained file.

### Terms

- A **required tile** is any tile needed to draw a given edition, regardless
  of when the tile last changed.

### Rules

- **R1** (`archive`). Each exported file contains the data for every required
  tile of its edition. All references to required tile data resolve within
  that file.
- **R2** (`archive`). When opening an export that meets R1, the importer
  reconstructs every required tile from that file alone, including offline.

### Implementation notes

Adds no requirement. Tiles within a file can share stored data. The first
exporter following this decision wrote tiles in row order to simplify debugging.

### Justification

A tile may remain part of a map long after the edition in which it last changed
has been deleted. Including its data in each export (R1) allows independent
offline import (R2, G1).

### Alternatives considered

- **A1. Export a base edition number and changed tiles.** The April 3 trial
  opened the wrong map because the exporter confused editions 6 and 16.
  After the correction on April 5, the trial passed with both editions present.
  A tablet with edition 16 alone displayed the new bridge but left the forest
  blank. The forest tile had last changed in edition 6. The dependency on
  earlier editions violates R1 and prevents G1 even after the correction.

## Consequences

Negative:

- Storing unchanged tiles across editions increases storage use. On April 12,
  the trial park produced a 38 MiB (39845888 bytes) export, mostly consisting
  of unchanged tiles. Tablets have enough space for the small set of maps
  crews take on one trip.
- Crews may need the whole district's maps as neighboring parks join.
  Proposed review condition — revisit the decision if the maps needed for
  one supply trip exceed available tablet storage (G2).
```

**Message to the user**

- Did the team formally approve the decision on April 9? If so, in which year?
- Would you like to adopt an ADR reading guide that requires applicable `Implements` and `Defers` trailers in commit messages and pull request descriptions for changes to governed code?
