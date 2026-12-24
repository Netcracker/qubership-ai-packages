`docs/adr/0001-export-each-trail-map-edition-as-a-self-contained-file.md`

```markdown
# Export each trail map edition as a self-contained file

## Status

Proposed

## Context

The map team can delete earlier editions months before a ranger opens a saved edition.

### Goals

- **G1**. Let a ranger open the complete map offline with just the requested edition.

## Decision

We will store all the tiles needed to draw an edition in its export file.

### Rules

#### Tile storage

- **R1** (`archive`). When the editor exports a trail map edition, the exporter writes one file
  from which the importer can recover every tile needed to draw that edition using only that file.

### Implementation notes

Adds no requirement. For R1, the exporter can store identical tile data once and reuse it
at multiple positions in the same file.

### Alternatives considered

- **A1. Store the base edition number and only the changed tiles.** R1 rules out the first
  exporter's approach. After the team corrected a mix-up between editions 6 and 16, the
  field trial passed on a tablet with both editions. A tablet with only edition 16 showed
  the new bridge but left the surrounding forest blank. The forest tile had last changed
  in edition 6, so the ranger still needed that edition to see the complete map (G1).

## Consequences

Negative:

- Each export uses storage for unchanged tiles so the ranger can open it offline (G1).
  The trial park's export measured 38 MiB (39845888 bytes). Unchanged tiles accounted
  for most of that space. The tablets have room for the small set of maps crews take
  on a supply trip. If neighboring parks join, crews may need the whole district on
  one trip. I propose reviewing the decision if that set exceeds the available storage.
```

**Message to you**

Did the team formally accept the decision on April 9? If so, which year should the acceptance date use?
