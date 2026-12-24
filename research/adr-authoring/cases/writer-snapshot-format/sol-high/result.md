`docs/adr/0001-self-contained-trail-map-exports.md`

```markdown
# Store every tile needed to draw a trail map in the exported file

## Status

Proposed

## Context

The map team may delete earlier editions months before a ranger opens a saved edition in the field.

### Goals

- **G1**. Let a ranger open any saved edition offline with just that edition's file.

## Decision

We will export each edition as a single file containing all the tiles needed to draw its map.

### Rules

#### Trail map exports

- **R1** (`archive`). When the editor exports a trail map edition, the exporter writes one file.
  From that file alone, the importer can recover the tile at every map position in the exported
  edition, including tiles unchanged since earlier editions.

### Implementation notes

Adds no requirement. To meet R1, the exporter can store a shared tile once and reference it
from multiple positions in the same file.

### Alternatives considered

- **A1. Store the base edition number and only the changed tiles.** The team replaced this
  approach on April 9 (R1). After the team corrected an error in the base edition number, the
  April 5 trial passed with editions 6 and 16 on the tablet. On a tablet with only edition 16,
  the map showed the new bridge but left the surrounding forest blank. The forest tile had
  last changed in edition 6 (G1).

## Consequences

### Negative

- Storing unchanged tiles costs tablet space. In the April 12 trial, one park's export
  measured 38 MiB (39845888 bytes). Unchanged tiles accounted for most of that size.
  The tablets have room for the small set of maps crews take on a supply trip.
- I propose revisiting the decision if neighboring parks join and crews need to carry
  the whole district's maps on one trip. The full set may exceed the tablets' available space.
```

**Message to the user**

The ADR is Proposed pending sign-off. I treated row order as a debugging convenience and the district-wide storage review as a proposal. Can you confirm the team’s approval and the acceptance date, including the year?
